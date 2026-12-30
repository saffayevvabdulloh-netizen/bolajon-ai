from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsStudent, IsTeacher
from users.throttles import JoinRateThrottle

from .models import Classroom, Enrollment
from .serializers import (
    ClassroomSerializer,
    EnrollmentSerializer,
    JoinSerializer,
    StudentClassroomSerializer,
)


def teacher_classes(user):
    return (
        Classroom.objects.filter(teacher=user)
        .annotate(students_count=Count("enrollments"))
        .order_by("-created_at", "-id")  # aggregate queries drop Meta.ordering
    )


@extend_schema(tags=["Classes"])
class ClassroomListCreateView(generics.ListCreateAPIView):
    serializer_class = ClassroomSerializer
    permission_classes = [IsTeacher]

    def get_queryset(self):
        return teacher_classes(self.request.user)

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


@extend_schema(tags=["Classes"])
class ClassroomDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ClassroomSerializer
    permission_classes = [IsTeacher]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return teacher_classes(self.request.user)


@extend_schema(tags=["Classes"], request=None, responses=ClassroomSerializer)
class RegenerateCodeView(APIView):
    permission_classes = [IsTeacher]

    def post(self, request, pk):
        classroom = get_object_or_404(Classroom, pk=pk, teacher=request.user)
        classroom.regenerate_code()
        return Response(ClassroomSerializer(teacher_classes(request.user).get(pk=pk)).data)


@extend_schema(tags=["Classes"])
class ClassStudentsView(generics.ListAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsTeacher]

    def get_queryset(self):
        get_object_or_404(Classroom, pk=self.kwargs["pk"], teacher=self.request.user)
        return Enrollment.objects.filter(classroom_id=self.kwargs["pk"]).select_related("student")


@extend_schema(tags=["Classes"], responses={204: None})
class ClassStudentRemoveView(APIView):
    permission_classes = [IsTeacher]

    def delete(self, request, pk, student_id):
        get_object_or_404(Classroom, pk=pk, teacher=request.user)
        deleted, _ = Enrollment.objects.filter(classroom_id=pk, student_id=student_id).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Student classes"], request=JoinSerializer, responses=StudentClassroomSerializer)
class JoinClassView(generics.GenericAPIView):
    serializer_class = JoinSerializer
    permission_classes = [IsStudent]
    throttle_classes = [JoinRateThrottle]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        classroom = Classroom.objects.filter(join_code=serializer.validated_data["code"]).select_related("teacher").first()
        if classroom is None:
            return Response({"code": ["Класс с таким кодом не найден."]}, status=status.HTTP_404_NOT_FOUND)
        try:
            _, created = Enrollment.objects.get_or_create(classroom=classroom, student=request.user)
        except IntegrityError:  # double click race: already enrolled
            created = False
        return Response(
            StudentClassroomSerializer(classroom).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


@extend_schema(tags=["Student classes"])
class MyClassesView(generics.ListAPIView):
    serializer_class = StudentClassroomSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Classroom.objects.filter(enrollments__student=self.request.user).select_related("teacher")


@extend_schema(tags=["Student classes"], responses={204: None})
class LeaveClassView(APIView):
    permission_classes = [IsStudent]

    def delete(self, request, pk):
        deleted, _ = Enrollment.objects.filter(classroom_id=pk, student=request.user).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
