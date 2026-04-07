"""
Serializers for the ERP application.
"""

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers

from .models import (
    AdminProfile,
    StaffProfile,
    StudentProfile,
    FeeRecord,
    AttendanceRecord,
    LeaveApplication,
    Feedback,
)

User = get_user_model()


# ─────────────────────────────────────────────────────────────────────────────
# Auth / User
# ─────────────────────────────────────────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    """Read-only representation of a user."""

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name',
            'user_type', 'phone', 'is_active', 'date_joined',
        ]
        read_only_fields = ['id', 'date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    """Create a new user account."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            'email', 'password', 'first_name', 'last_name',
            'user_type', 'phone',
        ]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    """Change the current user's password."""

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('Current password is incorrect.')
        return value


# ─────────────────────────────────────────────────────────────────────────────
# Profiles
# ─────────────────────────────────────────────────────────────────────────────

class AdminProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = AdminProfile
        fields = ['id', 'user', 'department']


class StaffProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = StaffProfile
        fields = ['id', 'user', 'department', 'designation', 'employee_id']


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'user', 'admission_number', 'roll_number',
            'branch', 'section', 'year_of_study', 'admission_year',
        ]


class StudentProfileWriteSerializer(serializers.ModelSerializer):
    """Writable serializer for admin to create / update student profiles."""

    class Meta:
        model = StudentProfile
        fields = [
            'user', 'admission_number', 'roll_number',
            'branch', 'section', 'year_of_study', 'admission_year',
        ]


# ─────────────────────────────────────────────────────────────────────────────
# Fee
# ─────────────────────────────────────────────────────────────────────────────

class FeeRecordSerializer(serializers.ModelSerializer):
    balance = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True,
    )

    class Meta:
        model = FeeRecord
        fields = [
            'id', 'student', 'academic_year', 'semester',
            'total_amount', 'paid_amount', 'balance',
            'status', 'payment_date', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# ─────────────────────────────────────────────────────────────────────────────
# Attendance
# ─────────────────────────────────────────────────────────────────────────────

class AttendanceRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'student', 'date', 'status',
            'marked_by', 'remarks', 'created_at',
        ]
        read_only_fields = ['id', 'marked_by', 'created_at']


class BulkAttendanceItemSerializer(serializers.Serializer):
    """Single item inside a bulk attendance request."""

    student = serializers.PrimaryKeyRelatedField(
        queryset=StudentProfile.objects.all(),
    )
    status = serializers.ChoiceField(
        choices=AttendanceRecord.Status.choices,
        default=AttendanceRecord.Status.PRESENT,
    )
    remarks = serializers.CharField(required=False, allow_blank=True, default='')


class BulkAttendanceSerializer(serializers.Serializer):
    """Mark attendance for multiple students at once."""

    date = serializers.DateField()
    records = BulkAttendanceItemSerializer(many=True)


# ─────────────────────────────────────────────────────────────────────────────
# Leave
# ─────────────────────────────────────────────────────────────────────────────

class LeaveApplicationSerializer(serializers.ModelSerializer):
    duration_days = serializers.IntegerField(read_only=True)

    class Meta:
        model = LeaveApplication
        fields = [
            'id', 'student', 'start_date', 'end_date', 'reason',
            'status', 'reviewed_by', 'review_remarks',
            'applied_on', 'reviewed_on', 'duration_days',
        ]
        read_only_fields = [
            'id', 'student', 'status', 'reviewed_by',
            'review_remarks', 'applied_on', 'reviewed_on',
        ]


class LeaveReviewSerializer(serializers.Serializer):
    """Staff/admin review of a leave application."""

    status = serializers.ChoiceField(
        choices=[('approved', 'Approved'), ('rejected', 'Rejected')],
    )
    review_remarks = serializers.CharField(required=False, allow_blank=True, default='')


# ─────────────────────────────────────────────────────────────────────────────
# Feedback
# ─────────────────────────────────────────────────────────────────────────────

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = [
            'id', 'student', 'category', 'subject',
            'message', 'is_resolved', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'student', 'created_at', 'updated_at']


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────────────────────────────────────

class DashboardSummarySerializer(serializers.Serializer):
    """Read-only summary counts for dashboards."""

    total_students = serializers.IntegerField()
    total_staff    = serializers.IntegerField()
    total_fee_pending = serializers.IntegerField()
    total_leaves_pending = serializers.IntegerField()
    total_feedback_unresolved = serializers.IntegerField()
    attendance_today_present = serializers.IntegerField()
    attendance_today_absent  = serializers.IntegerField()
