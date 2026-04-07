"""
Views for the ERP application.

Endpoint groups (from spec §7):
  auth, students, staff, attendance, fees, leave, feedback, dashboard
"""

from datetime import date

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import generics, status, views
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import (
    AdminProfile,
    StaffProfile,
    StudentProfile,
    FeeRecord,
    AttendanceRecord,
    LeaveApplication,
    Feedback,
)
from .permissions import IsAdmin, IsAdminOrStaff, IsStudent, IsOwnerStudent
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    ChangePasswordSerializer,
    AdminProfileSerializer,
    StaffProfileSerializer,
    StudentProfileSerializer,
    StudentProfileWriteSerializer,
    FeeRecordSerializer,
    AttendanceRecordSerializer,
    BulkAttendanceSerializer,
    LeaveApplicationSerializer,
    LeaveReviewSerializer,
    FeedbackSerializer,
    DashboardSummarySerializer,
)

User = get_user_model()


# ─────────────────────────────────────────────────────────────────────────────
# Auth
# ─────────────────────────────────────────────────────────────────────────────

class RegisterView(generics.CreateAPIView):
    """Register a new user (admin-only)."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [IsAdmin]


class ProfileView(generics.RetrieveUpdateAPIView):
    """Get or update the current user's basic info."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class ChangePasswordView(views.APIView):
    """Change current user's password."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({'detail': 'Password updated successfully.'})


# ─────────────────────────────────────────────────────────────────────────────
# Students
# ─────────────────────────────────────────────────────────────────────────────

class StudentListView(generics.ListAPIView):
    """List all students (admin & staff)."""
    queryset = StudentProfile.objects.select_related('user').all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdminOrStaff]


class StudentDetailView(generics.RetrieveAPIView):
    """Retrieve a single student profile."""
    queryset = StudentProfile.objects.select_related('user').all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdminOrStaff]


class StudentCreateView(generics.CreateAPIView):
    """Create a student profile (admin-only)."""
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileWriteSerializer
    permission_classes = [IsAdmin]


class StudentUpdateView(generics.UpdateAPIView):
    """Update a student profile (admin-only)."""
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileWriteSerializer
    permission_classes = [IsAdmin]


class StudentDeleteView(generics.DestroyAPIView):
    """Delete a student profile (admin-only)."""
    queryset = StudentProfile.objects.all()
    permission_classes = [IsAdmin]


class MyStudentProfileView(generics.RetrieveAPIView):
    """Student views their own profile."""
    serializer_class = StudentProfileSerializer
    permission_classes = [IsStudent]

    def get_object(self):
        return self.request.user.student_profile


# ─────────────────────────────────────────────────────────────────────────────
# Staff
# ─────────────────────────────────────────────────────────────────────────────

class StaffListView(generics.ListAPIView):
    """List all staff (admin-only)."""
    queryset = StaffProfile.objects.select_related('user').all()
    serializer_class = StaffProfileSerializer
    permission_classes = [IsAdmin]


class StaffDetailView(generics.RetrieveAPIView):
    """Retrieve a single staff profile."""
    queryset = StaffProfile.objects.select_related('user').all()
    serializer_class = StaffProfileSerializer
    permission_classes = [IsAdmin]


# ─────────────────────────────────────────────────────────────────────────────
# Attendance
# ─────────────────────────────────────────────────────────────────────────────

class AttendanceListView(generics.ListAPIView):
    """List attendance records. Staff/admin see all; students see own."""
    serializer_class = AttendanceRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = AttendanceRecord.objects.select_related('student', 'marked_by')
        user = self.request.user
        if user.user_type == 'student':
            qs = qs.filter(student=user.student_profile)
        # Optional filters via query params
        date_param = self.request.query_params.get('date')
        if date_param:
            qs = qs.filter(date=date_param)
        student_id = self.request.query_params.get('student')
        if student_id and user.user_type in ('admin', 'staff'):
            qs = qs.filter(student_id=student_id)
        return qs


class AttendanceMarkView(views.APIView):
    """Mark attendance for one or more students (staff/admin)."""
    permission_classes = [IsAdminOrStaff]

    def post(self, request):
        serializer = BulkAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        created = []
        for item in data['records']:
            record, _ = AttendanceRecord.objects.update_or_create(
                student=item['student'],
                date=data['date'],
                defaults={
                    'status': item['status'],
                    'remarks': item.get('remarks', ''),
                    'marked_by': request.user,
                },
            )
            created.append(record)

        out = AttendanceRecordSerializer(created, many=True)
        return Response(out.data, status=status.HTTP_201_CREATED)


# ─────────────────────────────────────────────────────────────────────────────
# Fees
# ─────────────────────────────────────────────────────────────────────────────

class FeeListView(generics.ListAPIView):
    """List fee records. Admin sees all; students see own."""
    serializer_class = FeeRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = FeeRecord.objects.select_related('student')
        user = self.request.user
        if user.user_type == 'student':
            qs = qs.filter(student=user.student_profile)
        student_id = self.request.query_params.get('student')
        if student_id and user.user_type == 'admin':
            qs = qs.filter(student_id=student_id)
        return qs


class FeeCreateView(generics.CreateAPIView):
    """Create a fee record (admin-only)."""
    queryset = FeeRecord.objects.all()
    serializer_class = FeeRecordSerializer
    permission_classes = [IsAdmin]


class FeeUpdateView(generics.UpdateAPIView):
    """Update a fee record (admin-only)."""
    queryset = FeeRecord.objects.all()
    serializer_class = FeeRecordSerializer
    permission_classes = [IsAdmin]


# ─────────────────────────────────────────────────────────────────────────────
# Leave
# ─────────────────────────────────────────────────────────────────────────────

class LeaveListView(generics.ListAPIView):
    """List leave applications. Staff/admin see all; students see own."""
    serializer_class = LeaveApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = LeaveApplication.objects.select_related('student', 'reviewed_by')
        user = self.request.user
        if user.user_type == 'student':
            qs = qs.filter(student=user.student_profile)
        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param)
        return qs


class LeaveApplyView(generics.CreateAPIView):
    """Student submits a leave application."""
    serializer_class = LeaveApplicationSerializer
    permission_classes = [IsStudent]

    def perform_create(self, serializer):
        serializer.save(student=self.request.user.student_profile)


class LeaveReviewView(views.APIView):
    """Staff/admin approves or rejects a leave application."""
    permission_classes = [IsAdminOrStaff]

    def patch(self, request, pk):
        try:
            leave = LeaveApplication.objects.get(pk=pk)
        except LeaveApplication.DoesNotExist:
            return Response(
                {'detail': 'Leave application not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = LeaveReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        leave.status = serializer.validated_data['status']
        leave.review_remarks = serializer.validated_data.get('review_remarks', '')
        leave.reviewed_by = request.user
        leave.reviewed_on = timezone.now()
        leave.save()

        out = LeaveApplicationSerializer(leave)
        return Response(out.data)


# ─────────────────────────────────────────────────────────────────────────────
# Feedback
# ─────────────────────────────────────────────────────────────────────────────

class FeedbackListView(generics.ListAPIView):
    """List feedback. Admin sees all; students see own."""
    serializer_class = FeedbackSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Feedback.objects.select_related('student')
        user = self.request.user
        if user.user_type == 'student':
            qs = qs.filter(student=user.student_profile)
        return qs


class FeedbackCreateView(generics.CreateAPIView):
    """Student submits feedback."""
    serializer_class = FeedbackSerializer
    permission_classes = [IsStudent]

    def perform_create(self, serializer):
        serializer.save(student=self.request.user.student_profile)


class FeedbackUpdateView(generics.UpdateAPIView):
    """Admin resolves / updates feedback."""
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    permission_classes = [IsAdmin]


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────────────────────────────────────

class DashboardSummaryView(views.APIView):
    """Aggregated summary for admin/staff dashboards."""
    permission_classes = [IsAdminOrStaff]

    def get(self, request):
        today = date.today()
        data = {
            'total_students': StudentProfile.objects.count(),
            'total_staff': StaffProfile.objects.count(),
            'total_fee_pending': FeeRecord.objects.filter(status='pending').count(),
            'total_leaves_pending': LeaveApplication.objects.filter(status='pending').count(),
            'total_feedback_unresolved': Feedback.objects.filter(is_resolved=False).count(),
            'attendance_today_present': AttendanceRecord.objects.filter(
                date=today, status='present',
            ).count(),
            'attendance_today_absent': AttendanceRecord.objects.filter(
                date=today, status='absent',
            ).count(),
        }
        serializer = DashboardSummarySerializer(data)
        return Response(serializer.data)


class StudentDashboardView(views.APIView):
    """Lightweight dashboard data for a logged-in student."""
    permission_classes = [IsStudent]

    def get(self, request):
        profile = request.user.student_profile
        today = date.today()
        data = {
            'profile': StudentProfileSerializer(profile).data,
            'fee_pending': FeeRecord.objects.filter(
                student=profile, status='pending',
            ).count(),
            'leaves_pending': LeaveApplication.objects.filter(
                student=profile, status='pending',
            ).count(),
            'attendance_today': AttendanceRecord.objects.filter(
                student=profile, date=today,
            ).values_list('status', flat=True).first(),
        }
        return Response(data)
