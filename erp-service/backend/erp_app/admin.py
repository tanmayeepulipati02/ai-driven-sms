"""
Django admin configuration for all ERP models.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    CustomUser,
    AdminProfile,
    StaffProfile,
    StudentProfile,
    FeeRecord,
    AttendanceRecord,
    LeaveApplication,
    Feedback,
)


# ─────────────────────────────────────────────────────────────────────────────
# CustomUser
# ─────────────────────────────────────────────────────────────────────────────

@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Admin view for the custom email-based user model."""

    model = CustomUser
    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_active', 'date_joined')
    list_filter = ('user_type', 'is_active', 'is_staff')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone')}),
        ('Role', {'fields': ('user_type',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'user_type', 'password1', 'password2'),
        }),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Profiles
# ─────────────────────────────────────────────────────────────────────────────

@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'employee_id', 'department', 'designation')
    list_filter = ('department',)
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'employee_id')


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('roll_number', 'admission_number', 'user', 'branch', 'section', 'year_of_study')
    list_filter = ('branch', 'year_of_study', 'section')
    search_fields = ('roll_number', 'admission_number', 'user__email', 'user__first_name', 'user__last_name')


# ─────────────────────────────────────────────────────────────────────────────
# Records
# ─────────────────────────────────────────────────────────────────────────────

@admin.register(FeeRecord)
class FeeRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'academic_year', 'semester', 'total_amount', 'paid_amount', 'status')
    list_filter = ('status', 'academic_year', 'semester')
    search_fields = ('student__roll_number', 'student__admission_number')


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'status', 'marked_by')
    list_filter = ('status', 'date')
    search_fields = ('student__roll_number',)
    date_hierarchy = 'date'


@admin.register(LeaveApplication)
class LeaveApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'start_date', 'end_date', 'status', 'reviewed_by')
    list_filter = ('status',)
    search_fields = ('student__roll_number', 'reason')


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('subject', 'student', 'category', 'is_resolved', 'created_at')
    list_filter = ('category', 'is_resolved')
    search_fields = ('subject', 'message', 'student__roll_number')
