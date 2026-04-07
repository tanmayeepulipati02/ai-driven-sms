"""
ERP Application Models.

Models defined per ERP_MASTER_SPEC.md:
  1. CustomUser         — email-based auth with role (admin/staff/student)
  2. AdminProfile       — one-to-one extension for admin users
  3. StaffProfile       — one-to-one extension for staff users
  4. StudentProfile     — one-to-one extension for student users
  5. FeeRecord          — fee payment tracking per student
  6. AttendanceRecord   — daily attendance per student
  7. LeaveApplication   — student leave requests
  8. Feedback           — feedback submitted by students
"""

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from .managers import CustomUserManager
from .helpers import get_branch_choices


# ──────────────────────────────────────────────────────────────────────────────
# 1. CustomUser
# ──────────────────────────────────────────────────────────────────────────────

class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model using email as the login identifier.
    Each user has a user_type that maps to one of the three ERP roles.
    """

    class UserType(models.TextChoices):
        ADMIN   = 'admin',   'Admin'
        STAFF   = 'staff',   'Staff'
        STUDENT = 'student', 'Student'

    email      = models.EmailField(unique=True)
    first_name = models.CharField(max_length=50)
    last_name  = models.CharField(max_length=50)
    user_type  = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.STUDENT,
    )
    phone      = models.CharField(max_length=15, blank=True)
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


# ──────────────────────────────────────────────────────────────────────────────
# 2. AdminProfile
# ──────────────────────────────────────────────────────────────────────────────

class AdminProfile(models.Model):
    """Profile extension for Admin users — full access role."""

    user       = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='admin_profile',
    )
    department = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = 'Admin Profile'
        verbose_name_plural = 'Admin Profiles'

    def __str__(self):
        return f"Admin: {self.user.full_name}"


# ──────────────────────────────────────────────────────────────────────────────
# 3. StaffProfile
# ──────────────────────────────────────────────────────────────────────────────

class StaffProfile(models.Model):
    """Profile extension for Staff users — view students, mark attendance, review leaves."""

    user       = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='staff_profile',
    )
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100, blank=True)
    employee_id = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = 'Staff Profile'
        verbose_name_plural = 'Staff Profiles'

    def __str__(self):
        return f"Staff: {self.user.full_name} ({self.employee_id})"


# ──────────────────────────────────────────────────────────────────────────────
# 4. StudentProfile
# ──────────────────────────────────────────────────────────────────────────────

class StudentProfile(models.Model):
    """
    Profile extension for Student users.

    Identity rules (from spec §4):
      - roll_number is the daily visible identifier
      - admission_number must be unique (format: YYBCSNN)
      - roll_number must be unique
    """

    YEAR_CHOICES = [
        (1, '1st Year'),
        (2, '2nd Year'),
        (3, '3rd Year'),
        (4, '4th Year'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    admission_number = models.CharField(max_length=10, unique=True)
    roll_number      = models.CharField(max_length=20, unique=True)
    branch           = models.CharField(max_length=5, choices=get_branch_choices())
    section          = models.PositiveSmallIntegerField(default=1)
    year_of_study    = models.PositiveSmallIntegerField(choices=YEAR_CHOICES, default=1)
    admission_year   = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Student Profile'
        verbose_name_plural = 'Student Profiles'
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.roll_number} — {self.user.full_name}"


# ──────────────────────────────────────────────────────────────────────────────
# 5. FeeRecord
# ──────────────────────────────────────────────────────────────────────────────

class FeeRecord(models.Model):
    """Tracks fee payments for a student."""

    class PaymentStatus(models.TextChoices):
        PENDING  = 'pending',  'Pending'
        PARTIAL  = 'partial',  'Partial'
        PAID     = 'paid',     'Paid'

    student      = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='fee_records',
    )
    academic_year = models.CharField(max_length=9, help_text='e.g. 2025-2026')
    semester      = models.PositiveSmallIntegerField()
    total_amount  = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status        = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )
    payment_date  = models.DateField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Fee Record'
        verbose_name_plural = 'Fee Records'
        ordering = ['-created_at']
        unique_together = ['student', 'academic_year', 'semester']

    def __str__(self):
        return f"Fee: {self.student.roll_number} | {self.academic_year} Sem-{self.semester} | {self.status}"

    @property
    def balance(self):
        return self.total_amount - self.paid_amount


# ──────────────────────────────────────────────────────────────────────────────
# 6. AttendanceRecord
# ──────────────────────────────────────────────────────────────────────────────

class AttendanceRecord(models.Model):
    """Daily attendance record per student, marked by staff."""

    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT  = 'absent',  'Absent'
        LATE    = 'late',    'Late'

    student    = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    date       = models.DateField()
    status     = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PRESENT,
    )
    marked_by  = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_attendances',
    )
    remarks    = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        ordering = ['-date']
        unique_together = ['student', 'date']

    def __str__(self):
        return f"{self.student.roll_number} | {self.date} | {self.status}"


# ──────────────────────────────────────────────────────────────────────────────
# 7. LeaveApplication
# ──────────────────────────────────────────────────────────────────────────────

class LeaveApplication(models.Model):
    """Leave request submitted by a student, reviewed by staff."""

    class LeaveStatus(models.TextChoices):
        PENDING  = 'pending',  'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    student    = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='leave_applications',
    )
    start_date = models.DateField()
    end_date   = models.DateField()
    reason     = models.TextField()
    status     = models.CharField(
        max_length=10,
        choices=LeaveStatus.choices,
        default=LeaveStatus.PENDING,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_leaves',
    )
    review_remarks = models.TextField(blank=True)
    applied_on     = models.DateTimeField(auto_now_add=True)
    reviewed_on    = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Leave Application'
        verbose_name_plural = 'Leave Applications'
        ordering = ['-applied_on']

    def __str__(self):
        return f"Leave: {self.student.roll_number} | {self.start_date} to {self.end_date} | {self.status}"

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1


# ──────────────────────────────────────────────────────────────────────────────
# 8. Feedback
# ──────────────────────────────────────────────────────────────────────────────

class Feedback(models.Model):
    """Feedback submitted by students."""

    class Category(models.TextChoices):
        ACADEMIC      = 'academic',      'Academic'
        INFRASTRUCTURE = 'infrastructure', 'Infrastructure'
        FACULTY       = 'faculty',       'Faculty'
        GENERAL       = 'general',       'General'

    student    = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='feedbacks',
    )
    category   = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL,
    )
    subject    = models.CharField(max_length=200)
    message    = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedbacks'
        ordering = ['-created_at']

    def __str__(self):
        return f"Feedback: {self.subject} by {self.student.roll_number}"
