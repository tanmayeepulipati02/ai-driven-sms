# ERP Master Spec

## 1. Goal
Build a lean ERP module for the AI-Driven Cost-Effective Student Management System.

## 2. Tech Stack
### Backend
- Python 3.11
- Django 4.2
- Django REST Framework
- SQLite for now
- JWT authentication
- CORS

### Frontend
- React 18
- Material UI v5
- Axios
- React Router v6
- Context API

## 3. Models
1. CustomUser
2. AdminProfile
3. StaffProfile
4. StudentProfile
5. FeeRecord
6. AttendanceRecord
7. LeaveApplication
8. Feedback

## 4. Student Identity Rules
- roll_number is the daily visible identifier
- admission_number must be unique
- roll_number must be unique
- admission_number format: YYBCSNN

## 5. Branch Codes
- Civil = 01
- Mech = 02
- ECE = 04
- CSE = 05
- EEE = 06
- IT = 07
- Chem = 08
- Biotech = 09
- CSM = 12
- CIE = 13
- AI&DS = 14
- AIM = 15

## 6. Roles
- Admin: full access
- Staff: view students, mark attendance, review leaves
- Student: own data only

## 7. Backend APIs
- auth
- students
- staff
- attendance
- fees
- leave
- feedback
- dashboard

## 8. Frontend Pages
- login
- admin dashboard
- staff dashboard
- student dashboard
- student list
- attendance
- fees
- leave
- feedback
- profile

## 9. Exclusions
- notifications
- timetable
- duplicate Moodle academic features
- unnecessary extra modules

## 10. Output Structure
erp-service/
  backend/
  frontend/