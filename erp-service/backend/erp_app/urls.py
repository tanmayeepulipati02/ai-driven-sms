"""
URL routing for the erp_app API.

Endpoint groups (from spec §7):
  api/auth/       — register, profile, change-password, JWT token
  api/students/   — CRUD for student profiles
  api/staff/      — list / detail for staff profiles
  api/attendance/ — list, mark (bulk)
  api/fees/       — list, create, update
  api/leave/      — list, apply, review
  api/feedback/   — list, create, update
  api/dashboard/  — admin/staff summary, student summary
"""

from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from . import views

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────────────────
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/profile/', views.ProfileView.as_view(), name='profile'),
    path('auth/change-password/', views.ChangePasswordView.as_view(), name='change_password'),

    # ── Students ──────────────────────────────────────────────────────────
    path('students/', views.StudentListView.as_view(), name='student_list'),
    path('students/me/', views.MyStudentProfileView.as_view(), name='student_me'),
    path('students/create/', views.StudentCreateView.as_view(), name='student_create'),
    path('students/<int:pk>/', views.StudentDetailView.as_view(), name='student_detail'),
    path('students/<int:pk>/update/', views.StudentUpdateView.as_view(), name='student_update'),
    path('students/<int:pk>/delete/', views.StudentDeleteView.as_view(), name='student_delete'),

    # ── Staff ─────────────────────────────────────────────────────────────
    path('staff/', views.StaffListView.as_view(), name='staff_list'),
    path('staff/<int:pk>/', views.StaffDetailView.as_view(), name='staff_detail'),

    # ── Attendance ────────────────────────────────────────────────────────
    path('attendance/', views.AttendanceListView.as_view(), name='attendance_list'),
    path('attendance/mark/', views.AttendanceMarkView.as_view(), name='attendance_mark'),

    # ── Fees ──────────────────────────────────────────────────────────────
    path('fees/', views.FeeListView.as_view(), name='fee_list'),
    path('fees/create/', views.FeeCreateView.as_view(), name='fee_create'),
    path('fees/<int:pk>/update/', views.FeeUpdateView.as_view(), name='fee_update'),

    # ── Leave ─────────────────────────────────────────────────────────────
    path('leave/', views.LeaveListView.as_view(), name='leave_list'),
    path('leave/apply/', views.LeaveApplyView.as_view(), name='leave_apply'),
    path('leave/<int:pk>/review/', views.LeaveReviewView.as_view(), name='leave_review'),

    # ── Feedback ──────────────────────────────────────────────────────────
    path('feedback/', views.FeedbackListView.as_view(), name='feedback_list'),
    path('feedback/create/', views.FeedbackCreateView.as_view(), name='feedback_create'),
    path('feedback/<int:pk>/update/', views.FeedbackUpdateView.as_view(), name='feedback_update'),

    # ── Dashboard ─────────────────────────────────────────────────────────
    path('dashboard/', views.DashboardSummaryView.as_view(), name='dashboard_summary'),
    path('dashboard/student/', views.StudentDashboardView.as_view(), name='dashboard_student'),
]
