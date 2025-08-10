# myapp/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('login', views.login_view, name='login'),
        path('registration_teacher/', views.registration_teacher, name='registration_teacher'),
            path('registration_student/', views.registration_student, name='registration_student'),
        path('registration_accountant/', views.registration_accountant, name='registration_accountant'),
path('', views.index, name='index'),
path('dashboard_admin',views.dashboard_admin,name='dashboard_admin'),
path('dashboard_teacher',views.dashboard_teacher,name='dashboard_teacher'),
path('dashboard_student',views.dashboard_student,name='dashboard_student'),


path('dashboard_accountant',views.dashboard_accountant,name='dashboard_accountant'),
path('accountants/', views.all_accountants, name='all_accountants'),
path('accountant/edit/<int:accountant_id>/', views.edit_accountant, name='edit_accountant'),
path('accountant/delete/<int:accountant_id>/', views.delete_accountant, name='delete_accountant'),
path('departments/', views.manage_departments, name='manage_departments'),

path('assign_student_teacher/', views.assign_student_teacher, name='assign_student_teacher'),
path('ajax/get_teachers_students/', views.get_teachers_students, name='get_teachers_students'),
path('teacher/attendance/', views.teacher_attendance, name='teacher_attendance'),

path('admin_view_attendance/', views.admin_view_attendance, name='admin_view_attendance'),
path('accountant/students/', views.accountant_view_students, name='accountant_view_students'),
path('fees-fines/', views.manage_fees_fines, name='manage_fees_fines'),



path('student/payments/', views.student_payments, name='student_payments'),
path('view_all_payments_admin', views.view_all_payments_admin, name='view_all_payments_admin'),
path('teacher/payments/', views.teacher_view_payments, name='teacher_view_payments'),
path('view_all_payments_acc', views.view_all_payments_acc, name='view_all_payments_acc'),


path('reset-password_acc/', views.reset_password_acc, name='reset_password_acc'),
path('reset-password_student/', views.reset_password_student, name='reset_password_student'),
path('reset-password_teacher/', views.reset_password_teacher, name='reset_password_teacher'),

path('student/alert/', views.send_student_alert, name='send_student_alert'),


path('teachers/', views.all_teachers, name='all_teachers'),
path('students/', views.all_students, name='all_students'),


path('students/edit/<int:student_id>/', views.edit_student, name='edit_student'),
path('students/delete/<int:student_id>/', views.delete_student, name='delete_student'),

path('teachers/edit/<int:teacher_id>/', views.edit_teacher, name='edit_teacher'),
path('teachers/delete/<int:teacher_id>/', views.delete_teacher, name='delete_teacher'),

path('teachers/approve/<int:teacher_id>/', views.approve_teacher, name='approve_teacher'),
path('teachers/reject/<int:teacher_id>/', views.reject_teacher, name='reject_teacher'),



path('students/approve/<int:student_id>/', views.approve_student, name='approve_student'),
path('students/reject/<int:student_id>/', views.reject_student, name='reject_student'),


path('accountant/approve/<int:accountant_id>/', views.approve_accountant, name='approve_accountant'),
path('accountant/reject/<int:accountant_id>/', views.reject_accountant, name='reject_accountant'),

path('all_teachers_approval', views.all_teachers_approval, name='all_teachers_approval'),
path('all_student_approval', views.all_student_approval, name='all_student_approval'),

path('all_accountant_approval', views.all_accountant_approval, name='all_accountant_approval'),

path('check-username/', views.check_username, name='check_username'),

path('check-username_teacher/', views.check_username_teacher, name='check_username_teacher'),

path('check-username_student/', views.check_username_student, name='check_username_student'),


path('teacher/view-student-details/', views.teacher_view_student_details, name='teacher_view_student_details'),
]
