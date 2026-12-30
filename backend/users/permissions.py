from rest_framework.permissions import BasePermission


class IsTeacher(BasePermission):
    message = "Только для учителей."

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.role == "teacher")


class IsStudent(BasePermission):
    message = "Только для учеников."

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.role == "student")
