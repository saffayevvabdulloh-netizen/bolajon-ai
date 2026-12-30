from django.contrib.auth.models import update_last_login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from . import services
from .models import User, VerificationCode
from .serializer import (
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    MeSerializer,
    PasswordResetConfirmSerializer,
    RegisterSerializer,
    TelegramLinkSerializer,
    UserBriefSerializer,
    VerifyCodeSerializer,
)
from .throttles import AuthRateThrottle

BAD_CODE = "Неверный или просроченный код."
BAD_CREDENTIALS = "Неверный username или password"


def _user_payload(user):
    return UserBriefSerializer(user).data


def _check_password_or_none(username, password):
    user = User.objects.filter(username=username).first()
    if user is not None and user.check_password(password):
        return user
    return None


class PublicAuthView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [AuthRateThrottle]


@extend_schema(tags=["Auth"])
class RegisterView(PublicAuthView):
    serializer_class = RegisterSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "message": "Регистрация успешна",
                "user": {"username": user.username, "role": user.role},
                "needs_telegram_verification": not user.is_active,
                "telegram_link": services.telegram_link_for(user),
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=["Auth"])
class LoginView(PublicAuthView):
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = _check_password_or_none(
            serializer.validated_data["username"], serializer.validated_data["password"]
        )
        if user is None:
            return Response({"error": BAD_CREDENTIALS}, status=status.HTTP_400_BAD_REQUEST)
        if not user.is_active:
            return Response(
                {
                    "error": "Подтвердите Telegram",
                    "code": "telegram_not_verified",
                    "telegram_link": services.telegram_link_for(user),
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        update_last_login(None, user)
        refresh = RefreshToken.for_user(user)
        return Response(
            {"access": str(refresh.access_token), "refresh": str(refresh), "user": _user_payload(user)}
        )


@extend_schema(tags=["Auth"])
class TokenRefreshThrottledView(TokenRefreshView):
    throttle_classes = [AuthRateThrottle]


@extend_schema(tags=["Auth"], responses={205: OpenApiResponse(description="Refresh token revoked")})
class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data["refresh"])
            if token.get("user_id") != str(request.user.pk) and token.get("user_id") != request.user.pk:
                return Response({"error": "Токен принадлежит другому пользователю"}, status=400)
            token.blacklist()
        except TokenError:
            return Response({"error": "Недействительный токен"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_205_RESET_CONTENT)


@extend_schema(tags=["Auth"])
class VerifyCodeView(PublicAuthView):
    serializer_class = VerifyCodeSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        user = User.objects.filter(username=d["username"]).first()
        if user is None or not services.check_code(user, VerificationCode.CodeType.REGISTER, d["code"]):
            return Response({"code": [BAD_CODE]}, status=status.HTTP_400_BAD_REQUEST)
        user.is_active = True
        # the one-time link must not be reusable after success
        import uuid
        user.telegram_token = uuid.uuid4()
        user.save(update_fields=["is_active", "telegram_token"])
        return Response({"message": "Код успешно подтверждён"}, status=status.HTTP_200_OK)


@extend_schema(
    tags=["Auth"],
    responses=inline_serializer(
        "TelegramLinkResponse",
        {"telegram_link": serializers.CharField(), "verified": serializers.BooleanField()},
    ),
)
class TelegramLinkView(PublicAuthView):
    """Re-fetch the Telegram deep link (needs the account password)."""

    serializer_class = TelegramLinkSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        user = _check_password_or_none(d["username"], d["password"])
        if user is None:
            return Response({"error": BAD_CREDENTIALS}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"telegram_link": services.telegram_link_for(user), "verified": user.is_active})


@extend_schema(tags=["Auth"])
class PasswordResetConfirmView(PublicAuthView):
    """Step 2 of reset. Step 1: send /reset to the bot from the linked Telegram."""

    serializer_class = PasswordResetConfirmSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        user = User.objects.filter(username=d["username"], is_active=True).first()
        if user is None or not services.check_code(user, VerificationCode.CodeType.RESET_PASSWORD, d["code"]):
            return Response({"code": [BAD_CODE]}, status=status.HTTP_400_BAD_REQUEST)
        try:
            validate_password(d["new_password"], user=user)
        except DjangoValidationError as exc:
            # code is already consumed; user asks the bot for a new one
            return Response({"new_password": list(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(d["new_password"])
        user.save(update_fields=["password"])
        _revoke_all_refresh_tokens(user)
        return Response({"message": "Пароль изменён"})


def _revoke_all_refresh_tokens(user):
    for t in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=t)


@extend_schema(tags=["Profile"])
class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = MeSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user


@extend_schema(tags=["Profile"], responses={200: OpenApiResponse(description="Password changed")})
class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    throttle_classes = [AuthRateThrottle]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        if not request.user.check_password(d["current_password"]):
            return Response({"current_password": ["Неверный текущий пароль."]}, status=400)
        try:
            validate_password(d["new_password"], user=request.user)
        except DjangoValidationError as exc:
            return Response({"new_password": list(exc.messages)}, status=400)
        request.user.set_password(d["new_password"])
        request.user.save(update_fields=["password"])
        _revoke_all_refresh_tokens(request.user)
        return Response({"message": "Пароль изменён. Войдите заново."})
