"""
Management command to seed the database with sample data.

Usage:
    python manage.py seed_data
"""
from erp_app.helpers import generate_admission_number, BRANCH_CODES
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from erp_app.models import (
    CustomUser,
    AdminProfile,
    StaffProfile,
    StudentProfile,
    FeeRecord,
    AttendanceRecord,
    LeaveApplication,
    Feedback,
)
from erp_app.helpers import generate_admission_number


class Command(BaseCommand):
    help = 'Seed the database with sample ERP data.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database …')

        # ── 1. Admin user ─────────────────────────────────────────────────
        admin_user, created = CustomUser.objects.get_or_create(
            email='admin@erp.local',
            defaults={
                'first_name': 'Super',
                'last_name': 'Admin',
                'user_type': 'admin',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            AdminProfile.objects.create(user=admin_user, department='Administration')
            self.stdout.write(self.style.SUCCESS('  ✓ Admin user created'))
        else:
            self.stdout.write('  • Admin user already exists')

        # ── 2. Staff users ────────────────────────────────────────────────
        staff_data = [
            {
                'email': 'staff1@erp.local',
                'first_name': 'Rajesh',
                'last_name': 'Kumar',
                'department': 'CSE',
                'designation': 'Associate Professor',
                'employee_id': 'EMP001',
            },
            {
                'email': 'staff2@erp.local',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'department': 'ECE',
                'designation': 'Assistant Professor',
                'employee_id': 'EMP002',
            },
        ]

        for sd in staff_data:
            user, created = CustomUser.objects.get_or_create(
                email=sd['email'],
                defaults={
                    'first_name': sd['first_name'],
                    'last_name': sd['last_name'],
                    'user_type': 'staff',
                },
            )
            if created:
                user.set_password('staff123')
                user.save()
                StaffProfile.objects.create(
                    user=user,
                    department=sd['department'],
                    designation=sd['designation'],
                    employee_id=sd['employee_id'],
                )
                self.stdout.write(self.style.SUCCESS(f'  ✓ Staff {sd["email"]} created'))
            else:
                self.stdout.write(f'  • Staff {sd["email"]} already exists')

        # ── 3. Student users ──────────────────────────────────────────────
        student_data = [
            {
                'email': 'student1@erp.local',
                'first_name': 'Aarav',
                'last_name': 'Patel',
                'branch': 'CSE',
                'section': 1,
                'serial': 1,
                'roll_number': '22CS101',
                'year_of_study': 3,
                'admission_year': 2022,
            },
            {
                'email': 'student2@erp.local',
                'first_name': 'Diya',
                'last_name': 'Reddy',
                'branch': 'CSE',
                'section': 1,
                'serial': 2,
                'roll_number': '22CS102',
                'year_of_study': 3,
                'admission_year': 2022,
            },
            {
                'email': 'student3@erp.local',
                'first_name': 'Vihaan',
                'last_name': 'Singh',
                'branch': 'ECE',
                'section': 1,
                'serial': 1,
                'roll_number': '23EC101',
                'year_of_study': 2,
                'admission_year': 2023,
            },
        ]

        profiles = []
        for sd in student_data:
            user, created = CustomUser.objects.get_or_create(
                email=sd['email'],
                defaults={
                    'first_name': sd['first_name'],
                    'last_name': sd['last_name'],
                    'user_type': 'student',
                },
            )
            if created:
                user.set_password('student123')
                user.save()
                admission_number = generate_admission_number(
                    branch=sd['branch'],
                    section=sd['section'],
                    serial=sd['serial'],
                    year=sd['admission_year'],
                )
                profile = StudentProfile.objects.create(
    user=user,
    admission_number=admission_number,
    roll_number=sd['roll_number'],
    branch=BRANCH_CODES[sd['branch']],
    section=sd['section'],
    year_of_study=sd['year_of_study'],
    admission_year=sd['admission_year'],
)
                profiles.append(profile)
                self.stdout.write(self.style.SUCCESS(
                    f'  ✓ Student {sd["email"]} created (adm: {admission_number})'
                ))
            else:
                try:
                    profiles.append(user.student_profile)
                except StudentProfile.DoesNotExist:
                    pass
                self.stdout.write(f'  • Student {sd["email"]} already exists')

        # ── 4. Fee records ────────────────────────────────────────────────
        if profiles:
            for profile in profiles:
                FeeRecord.objects.get_or_create(
                    student=profile,
                    academic_year='2025-2026',
                    semester=1,
                    defaults={
                        'total_amount': 75000.00,
                        'paid_amount': 75000.00,
                        'status': 'paid',
                        'payment_date': date(2025, 7, 15),
                    },
                )
                FeeRecord.objects.get_or_create(
                    student=profile,
                    academic_year='2025-2026',
                    semester=2,
                    defaults={
                        'total_amount': 75000.00,
                        'paid_amount': 0,
                        'status': 'pending',
                    },
                )
            self.stdout.write(self.style.SUCCESS('  ✓ Fee records created'))

        # ── 5. Attendance records (last 3 days) ──────────────────────────
        if profiles:
            staff_user = CustomUser.objects.filter(user_type='staff').first()
            today = date.today()
            for i in range(3):
                d = today - timedelta(days=i)
                for profile in profiles:
                    AttendanceRecord.objects.get_or_create(
                        student=profile,
                        date=d,
                        defaults={
                            'status': 'present' if i % 2 == 0 else 'absent',
                            'marked_by': staff_user,
                        },
                    )
            self.stdout.write(self.style.SUCCESS('  ✓ Attendance records created'))

        # ── 6. Leave application ──────────────────────────────────────────
        if profiles:
            LeaveApplication.objects.get_or_create(
                student=profiles[0],
                start_date=date.today() + timedelta(days=2),
                end_date=date.today() + timedelta(days=4),
                defaults={
                    'reason': 'Family function',
                    'status': 'pending',
                },
            )
            self.stdout.write(self.style.SUCCESS('  ✓ Leave application created'))

        # ── 7. Feedback ───────────────────────────────────────────────────
        if profiles:
            Feedback.objects.get_or_create(
                student=profiles[0],
                subject='Lab equipment issue',
                defaults={
                    'category': 'infrastructure',
                    'message': 'Some computers in Lab 3 are not working properly.',
                    'is_resolved': False,
                },
            )
            self.stdout.write(self.style.SUCCESS('  ✓ Feedback created'))

        self.stdout.write(self.style.SUCCESS('\nSeeding complete! ✓'))
        self.stdout.write('\nSample credentials:')
        self.stdout.write('  Admin:   admin@erp.local    / admin123')
        self.stdout.write('  Staff:   staff1@erp.local   / staff123')
        self.stdout.write('  Student: student1@erp.local / student123')
