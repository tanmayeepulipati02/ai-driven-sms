"""
Role-based permissions for the ERP application.

Roles (from spec §6):
  - Admin:   full access
  - Staff:   view students, mark attendance, review leaves
  - Student: own data only
"""

from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.user_type == 'admin'
        )


class IsStaff(BasePermission):
    """Allow access only to staff users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.user_type == 'staff'
        )


class IsStudent(BasePermission):
    """Allow access only to student users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.user_type == 'student'
        )


class IsAdminOrStaff(BasePermission):
    """Allow access to admin or staff users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.user_type in ('admin', 'staff')
        )


class IsOwnerStudent(BasePermission):
    """
    Object-level permission: student can only access their own records.
    The object must have a `student` attribute pointing to a StudentProfile
    whose `user` matches the requesting user.
    """

    def has_object_permission(self, request, view, obj):
        if request.user.user_type in ('admin', 'staff'):
            return True
        # obj.student is a StudentProfile → compare its user
        return hasattr(obj, 'student') and obj.student.user == request.user
