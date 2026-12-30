from django.urls import path

from . import views

urlpatterns = [
    path("classes/", views.ClassroomListCreateView.as_view(), name="class-list"),
    path("classes/join/", views.JoinClassView.as_view(), name="class-join"),
    path("classes/<int:pk>/", views.ClassroomDetailView.as_view(), name="class-detail"),
    path("classes/<int:pk>/regenerate-code/", views.RegenerateCodeView.as_view(), name="class-regenerate"),
    path("classes/<int:pk>/students/", views.ClassStudentsView.as_view(), name="class-students"),
    path("classes/<int:pk>/students/<int:student_id>/", views.ClassStudentRemoveView.as_view(), name="class-student-remove"),
    path("me/classes/", views.MyClassesView.as_view(), name="my-classes"),
    path("me/classes/<int:pk>/", views.LeaveClassView.as_view(), name="my-class-leave"),
]
