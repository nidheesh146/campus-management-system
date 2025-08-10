from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password
# Create your views here.


from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard_admin')

        from .models import Accountant, Teacher, Student
        
        # Accountant Login Check
        try:
            accountant = Accountant.objects.get(username=username, password=password)
            if not accountant.is_approved:
                return render(request, 'login.html', {'error': 'Your account is pending approval.'})
            if accountant.is_rejected:
                return render(request, 'login.html', {'error': 'Your registration was rejected.'})
            request.session['accountant_id'] = accountant.id
            return redirect('dashboard_accountant')
        except Accountant.DoesNotExist:
            pass

        # Teacher Login Check (already correct)
        try:
            teacher = Teacher.objects.get(username=username, password=password)
            if not teacher.is_approved:
                return render(request, 'login.html', {'error': 'Your account is pending approval.'})
            if teacher.is_rejected:
                return render(request, 'login.html', {'error': 'Your registration was rejected.'})
            request.session['teacher_id'] = teacher.id
            return redirect('dashboard_teacher')
        except Teacher.DoesNotExist:
            pass

        # Student Login Check
        try:
            student = Student.objects.get(username=username, password=password)
            if not student.is_approved:
                return render(request, 'login.html', {'error': 'Your account is pending approval.'})
            if student.is_rejected:
                return render(request, 'login.html', {'error': 'Your registration was rejected.'})
            request.session['student_id'] = student.id
            return redirect('dashboard_student')
        except Student.DoesNotExist:
            pass

        return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')

def index(request):
    return render(request, 'index.html')

def all_teachers_approval(request):
    from .models import Teacher
    teachers = Teacher.objects.filter(is_approved=False, is_rejected=False)
    return render(request, 'all_teachers_approval.html', {'teachers': teachers})
    
    
    

def all_student_approval(request):
    from .models import Student
    students = Student.objects.filter(is_approved=False, is_rejected=False)
    return render(request, 'all_students_approval.html', {'students': students})
    
    
    
def all_accountant_approval(request):
    from .models import Accountant
    accountant = Accountant.objects.filter(is_approved=False, is_rejected=False)
    return render(request, 'all_accountants_approval.html', {'accountant': accountant})
    



from .models import StudentAlert

def dashboard_admin(request):
    alerts = StudentAlert.objects.all().order_by('-created_at')
    return render(request, 'dashboard_admin.html', {
        'alerts': alerts,
    })

def dashboard_student(request):
    student= None
    if 'student_id' in request.session:
        from .models import Student
        student = Student.objects.get(id=request.session['student_id'])
        return render(request,'dashboard_student.html',{'student':student})
        
    return render(request, 'dashboard_student.html')

from .models import StudentAlert

def dashboard_teacher(request):
    teacher = None
    notifications = []
    students = []
    alerts = []
    if 'teacher_id' in request.session:
        from .models import Teacher, TeacherNotification, Student
        teacher = Teacher.objects.get(id=request.session['teacher_id'])
        notifications = TeacherNotification.objects.filter(teacher=teacher).order_by('-created_at')  # Show all
        students = Student.objects.filter(assigned_teacher=teacher)
        alerts = StudentAlert.objects.filter(student__in=students).order_by('-created_at')
        # Remove the line below so notifications are not marked as read automatically
        # TeacherNotification.objects.filter(teacher=teacher, is_read=False).update(is_read=True)
    return render(request, 'dashboard_teacher.html', {
        'teacher': teacher,
        'notifications': notifications,
        'students': students,
        'alerts': alerts,
    })

def dashboard_accountant(request):
    accountant= None
    if 'accountant_id' in request.session:
        from .models import Accountant
        accountant = Accountant.objects.get(id=request.session['accountant_id'])
        return render(request,'dashboard_accountant.html',{'accountant':accountant})
        
    return render(request, 'dashboard_accountant.html')

def registration_student(request):
    return render(request, 'registration_student.html')



import random
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Accountant,Teacher,StudentAlert

def generate_password():
    return str(random.randint(100000, 999999))  

from .models import Teacher, Department

def registration_accountant(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')

        if not all([first_name, last_name, username, email, phone_number]):
            messages.error(request, "All fields are required.")
            return render(request, 'registration_accountant.html')

        if len(phone_number) != 10 or not phone_number.isdigit():
            messages.error(request, "Phone number must be 10 digits.")
            return render(request, 'registration_accountant.html')

        if Accountant.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'registration_accountant.html')
        if Accountant.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'registration_accountant.html')

        password = generate_password()

        Accountant.objects.create(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            phone_number=phone_number,
            password=password,
            
            is_approved=False,
            is_rejected=False
        )

        """send_mail(
            subject='Registration Pending Approval',
            message=f'Hello {first_name},\n\nYour registration is pending admin approval. You will receive an email once your account is approved or rejected.',
            from_email='campusmanager@gmail.com',
            recipient_list=[email],
            fail_silently=False,
        )"""

        messages.success(request, "Registered successfully. Await admin approval mail.")
        return redirect('login')

    return render(request, 'registration_accountant.html', {'departments': departments})


from .models import Teacher, Department

def registration_teacher(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        department_id = request.POST.get('department')

        if not all([first_name, last_name, username, email, phone_number, department_id]):
            messages.error(request, "All fields are required.")
            return render(request, 'registration_teacher.html', {'departments': departments})

        if len(phone_number) != 10 or not phone_number.isdigit():
            messages.error(request, "Phone number must be 10 digits.")
            return render(request, 'registration_teacher.html', {'departments': departments})

        if Teacher.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'registration_teacher.html', {'departments': departments})
        if Teacher.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'registration_teacher.html', {'departments': departments})

        password = generate_password()
        department = Department.objects.get(id=department_id)

        Teacher.objects.create(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            phone_number=phone_number,
            password=password,
            department=department,
            is_approved=False,
            is_rejected=False
        )

        """send_mail(
            subject='Registration Pending Approval',
            message=f'Hello {first_name},\n\nYour registration is pending admin approval. You will receive an email once your account is approved or rejected.',
            from_email='campusmanager@gmail.com',
            recipient_list=[email],
            fail_silently=False,
        )"""

        messages.success(request, "Registered successfully. Await admin approval mail.")
        return redirect('login')

    return render(request, 'registration_teacher.html', {'departments': departments})


from .models import Teacher, Department,Student
from .models import Teacher, Department

def registration_student(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        department_id = request.POST.get('department')

        if not all([first_name, last_name, username, email, phone_number, department_id]):
            messages.error(request, "All fields are required.")
            return render(request, 'registration_student.html', {'departments': departments})

        if len(phone_number) != 10 or not phone_number.isdigit():
            messages.error(request, "Phone number must be 10 digits.")
            return render(request, 'registration_student.html', {'departments': departments})

        if Student.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'registration_student.html', {'departments': departments})
        if Student.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'registration_student.html', {'departments': departments})

        password = generate_password()
        department = Department.objects.get(id=department_id)

        Student.objects.create(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            phone_number=phone_number,
            password=password,
            department=department,
            is_approved=False,
            is_rejected=False
        )

        """send_mail(
            subject='Registration Pending Approval',
            message=f'Hello {first_name},\n\nYour registration is pending admin approval. You will receive an email once your account is approved or rejected.',
            from_email='campusmanager@gmail.com',
            recipient_list=[email],
            fail_silently=False,
        )"""

        messages.success(request, "Registered successfully. Await admin approval mail.")
        return redirect('login')

    return render(request, 'registration_student.html', {'departments': departments})


from django.contrib import messages

def all_accountants(request):
    from .models import Accountant
    if request.method == 'POST':
        accountant_id = request.POST.get('accountant_id')
        accountant = Accountant.objects.get(id=accountant_id)
        accountant.first_name = request.POST.get('first_name')
        accountant.last_name = request.POST.get('last_name')
        accountant.username = request.POST.get('username')
        accountant.email = request.POST.get('email')
        accountant.phone_number = request.POST.get('phone_number')
        accountant.save()
        messages.success(request, 'Accountant details updated successfully!')
        return redirect('all_accountants')
    accountants = Accountant.objects.filter(is_approved=True, is_rejected=False)
    return render(request, 'all_accountants.html', {'accountants': accountants})

from django.shortcuts import get_object_or_404

def edit_accountant(request, accountant_id):
    accountant = get_object_or_404(Accountant, id=accountant_id)
    if request.method == 'POST':
        accountant.first_name = request.POST.get('first_name')
        accountant.last_name = request.POST.get('last_name')
        accountant.username = request.POST.get('username')
        accountant.email = request.POST.get('email')
        accountant.phone_number = request.POST.get('phone_number')
        accountant.save()
        return redirect('all_accountants')
    return render(request, 'edit_accountant.html', {'accountant': accountant})

def delete_accountant(request, accountant_id):
    accountant = get_object_or_404(Accountant, id=accountant_id)
    accountant.delete()
    return redirect('all_accountants')




from .models import Department
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

def manage_departments(request):
    if request.method == 'POST':
        if 'add_department' in request.POST:
            name = request.POST.get('name')
            if name and not Department.objects.filter(name=name).exists():
                Department.objects.create(name=name)
                messages.success(request, "Department added successfully!")
            else:
                messages.error(request, "Department already exists or name is empty.")
        elif 'edit_department' in request.POST:
            dept_id = request.POST.get('dept_id')
            name = request.POST.get('edit_name')
            dept = get_object_or_404(Department, id=dept_id)
            if name and not Department.objects.filter(name=name).exclude(id=dept_id).exists():
                dept.name = name
                dept.save()
                messages.success(request, "Department updated successfully!")
            else:
                messages.error(request, "Department already exists or name is empty.")
        elif 'delete_department' in request.POST:
            dept_id = request.POST.get('delete_id')
            dept = get_object_or_404(Department, id=dept_id)
            dept.delete()
            messages.success(request, "Department deleted successfully!")
        return redirect('manage_departments')
    departments = Department.objects.all()
    return render(request, 'manage_departments.html', {'departments': departments})






from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from .models import Department, Teacher, Student, TeacherNotification

def assign_student_teacher(request):
    departments = Department.objects.all()
    teachers = Teacher.objects.none()
    students = Student.objects.none()
    selected_department = request.GET.get('department')
    if selected_department:
        teachers = Teacher.objects.filter(department_id=selected_department)
        students = Student.objects.filter(department_id=selected_department)
    if request.method == 'POST':
        department_id = request.POST.get('department')
        teacher_id = request.POST.get('teacher')
        student_id = request.POST.get('student')
        if teacher_id and student_id:
            student = Student.objects.get(id=student_id)
            teacher = Teacher.objects.get(id=teacher_id)
            student.assigned_teacher = teacher
            student.save()
            # Create notification for teacher
            TeacherNotification.objects.create(
                teacher=teacher,
                message=f"{student.first_name} {student.last_name} has been assigned to you."
            )
            messages.success(request, f"{student.first_name} assigned to {teacher.first_name} successfully!")
            return redirect('assign_student_teacher')
        else:
            messages.error(request, "Please select both teacher and student.")
    return render(request, 'assign_student_teacher.html', {
        'departments': departments,
        'teachers': teachers,
        'students': students,
        'selected_department': selected_department,
    })




def get_teachers_students(request):
    department_id = request.GET.get('department_id')
    teachers = list(Teacher.objects.filter(department_id=department_id).values('id', 'first_name', 'last_name'))
    students = list(Student.objects.filter(department_id=department_id).values('id', 'first_name', 'last_name'))
    return JsonResponse({'teachers': teachers, 'students': students})

def get_teachers_students(request):
    department_id = request.GET.get('department_id')
    teachers = list(Teacher.objects.filter(department_id=department_id).values('id', 'first_name', 'last_name'))
    students = list(Student.objects.filter(department_id=department_id).values('id', 'first_name', 'last_name'))
    return JsonResponse({'teachers': teachers, 'students': students})






from .models import Teacher, Student, Attendance
from django.contrib import messages
from django.shortcuts import render, redirect
from datetime import date

def teacher_attendance(request):
    teacher = None
    students = []
    if 'teacher_id' in request.session:
        teacher = Teacher.objects.get(id=request.session['teacher_id'])
        students = Student.objects.filter(assigned_teacher=teacher)
    if request.method == 'POST':
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            if status:
                 
                Attendance.objects.update_or_create(
                    student=student,
                    teacher=teacher,
                    date=date.today(),
                    defaults={'status': status}
                )
        messages.success(request, "Attendance marked successfully!")
        return redirect('teacher_attendance')
   
    attendance_dict = {a.student_id: a.status for a in Attendance.objects.filter(teacher=teacher, date=date.today())}
   
    all_attendance = Attendance.objects.filter(teacher=teacher).order_by('-date')
    return render(request, 'teacher_attendance.html', {
        'students': students,
        'attendance_dict': attendance_dict,
        'all_attendance': all_attendance,
    })
    
    
    
    
    
from .models import Department, Student, Attendance

def admin_view_attendance(request):
    departments = Department.objects.all()
    students = Student.objects.none()
    attendance_records = []
    selected_department = request.GET.get('department')
    selected_student = request.GET.get('student')

    if selected_department:
        students = Student.objects.filter(department_id=selected_department)
    if selected_student:
        attendance_records = Attendance.objects.filter(student_id=selected_student).order_by('-date')

    return render(request, 'admin_view_attendance.html', {
        'departments': departments,
        'students': students,
        'attendance_records': attendance_records,
        'selected_department': selected_department,
        'selected_student': selected_student,
    })
    
    
    
from .models import Department, Student

def accountant_view_students(request):
    departments = Department.objects.all()
    students = Student.objects.none()
    selected_department = request.GET.get('department')
    if selected_department:
        students = Student.objects.filter(department_id=selected_department)
    return render(request, 'accountant_view_students.html', {
        'departments': departments,
        'students': students,
        'selected_department': selected_department,
    })
    
    
    
from .models import FeeFine
from django.contrib import messages

def manage_fees_fines(request):
    fees_fines = FeeFine.objects.all()
    if request.method == 'POST':
        if 'add_fee_fine' in request.POST:
            category = request.POST.get('category')
            description = request.POST.get('description')
            amount = request.POST.get('amount')
            FeeFine.objects.create(category=category, description=description, amount=amount)
            messages.success(request, "Fee/Fine added successfully!")
            return redirect('manage_fees_fines')
        elif 'edit_fee_fine' in request.POST:
            fee_id = request.POST.get('fee_id')
            fee = FeeFine.objects.get(id=fee_id)
            fee.category = request.POST.get('edit_category')
            fee.description = request.POST.get('edit_description')
            fee.amount = request.POST.get('edit_amount')
            fee.save()
            messages.success(request, "Fee/Fine updated successfully!")
            return redirect('manage_fees_fines')
        elif 'delete_fee_fine' in request.POST:
            fee_id = request.POST.get('delete_id')
            FeeFine.objects.get(id=fee_id).delete()
            messages.success(request, "Fee/Fine deleted successfully!")
            return redirect('manage_fees_fines')
    return render(request, 'manage_fees_fines.html', {'fees_fines': fees_fines})



from .models import FeeFine, Payment
from django.contrib import messages
from django.shortcuts import render, redirect

def student_payments(request):
    student = None
    payments = []
    fees_fines = FeeFine.objects.all()
    if 'student_id' in request.session:
        from .models import Student
        student = Student.objects.get(id=request.session['student_id'])
        payments = Payment.objects.filter(student=student)
    if request.method == 'POST':
        fee_fine_id = request.POST.get('fee_fine')
        fee_fine = FeeFine.objects.get(id=fee_fine_id)
        Payment.objects.create(student=student, fee_fine=fee_fine, amount=fee_fine.amount)
        messages.success(request, f"Payment for {fee_fine.category} successful!")
        return redirect('student_payments')
    return render(request, 'student_payments.html', {
        'fees_fines': fees_fines,
        'payments': payments,
    })
    
    
    
from .models import Student, Payment

def view_all_payments_admin(request):
    students = Student.objects.all()
    selected_student = request.GET.get('student')
    payments = Payment.objects.all().order_by('-paid_on')
    if selected_student:
        payments = payments.filter(student_id=selected_student)
    return render(request, 'view_all_payments_admin.html', {
        'students': students,
        'payments': payments,
        'selected_student': selected_student,
    })

    
from .models import Student, Payment

def view_all_payments_acc(request):
    students = Student.objects.all()
    selected_student = request.GET.get('student')
    payments = Payment.objects.all().order_by('-paid_on')
    if selected_student:
        payments = payments.filter(student_id=selected_student)
    return render(request, 'view_all_payments_acc.html', {
        'students': students,
        'payments': payments,
        'selected_student': selected_student,
    })

def teacher_view_payments(request):
    teacher = None
    payments = []
    if 'teacher_id' in request.session:
        from .models import Teacher, Student
        teacher = Teacher.objects.get(id=request.session['teacher_id'])
        students = Student.objects.filter(assigned_teacher=teacher)
        payments = Payment.objects.filter(student__in=students).select_related('student', 'fee_fine').order_by('-paid_on')
    return render(request, 'teacher_view_payments.html', {'payments': payments})



def reset_password_acc(request):
    if 'accountant_id' not in request.session:
        return redirect('login')
    from .models import Accountant
    accountant = Accountant.objects.get(id=request.session['accountant_id'])
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if current_password != accountant.password:
            messages.error(request, "Current password is incorrect.")
        elif new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
        elif not validate_password_strength(new_password):
            messages.error(request, "Password must be at least 8 characters, include upper and lower case, a number, and a symbol.")
        else:
            accountant.password = new_password
            accountant.save()
            messages.success(request, "Password changed successfully!")
            return redirect('reset_password_acc')
    return render(request, 'reset_password_acc.html', {'accountant': accountant})

import re
def validate_password_strength(password):
    return bool(re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$', password))




def reset_password_student(request):
    if 'student_id' not in request.session:
        return redirect('login')
    from .models import Student
    student = Student.objects.get(id=request.session['student_id'])
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if current_password != student.password:
            messages.error(request, "Current password is incorrect.")
        elif new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
        elif not validate_password_strength(new_password):
            messages.error(request, "Password must be at least 8 characters, include upper and lower case, a number, and a symbol.")
        else:
            student.password = new_password
            student.save()
            messages.success(request, "Password changed successfully!")
            return redirect('reset_password_student')
    return render(request, 'reset_password_student.html', {'student': student})

import re
def validate_password_strength(password):
    return bool(re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$', password))


def reset_password_teacher(request):
    if 'teacher_id' not in request.session:
        return redirect('login')
    from .models import Teacher
    teacher = Teacher.objects.get(id=request.session['teacher_id'])
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if current_password != teacher.password:
            messages.error(request, "Current password is incorrect.")
        elif new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
        elif not validate_password_strength(new_password):
            messages.error(request, "Password must be at least 8 characters, include upper and lower case, a number, and a symbol.")
        else:
            teacher.password = new_password
            teacher.save()
            messages.success(request, "Password changed successfully!")
            return redirect('reset_password_teacher')
    return render(request, 'reset_password_teacher.html', {'teacher': teacher})

import re
def validate_password_strength(password):
    return bool(re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$', password))


def send_student_alert(request):
    if 'student_id' not in request.session:
        return redirect('login')
    from .models import Student
    student = Student.objects.get(id=request.session['student_id'])
    if request.method == 'POST':
        # Use a default message
        message = "Emergency alert: Possible harassment or violence reported by the student."
        alert = StudentAlert.objects.create(student=student, message=message)
        # Notify assigned teacher
        if student.assigned_teacher:
            TeacherNotification.objects.create(
                teacher=student.assigned_teacher,
                message=f"ALERT: {student.first_name} {student.last_name} triggered the panic button!"
            )
        messages.success(request, "Alert sent to your assigned teacher and admin.")
        return redirect('dashboard_student')
    return render(request, 'dashboard_student.html')


def all_teachers(request):
    from .models import Teacher
    teachers = Teacher.objects.filter(is_approved=True, is_rejected=False)
    return render(request, 'all_teachers.html', {'teachers': teachers})

def all_students(request):
    from .models import Student
    students = Student.objects.filter(is_approved=True, is_rejected=False)
    return render(request, 'all_students.html', {'students': students})


def edit_student(request, student_id):
    from .models import Student
    student = Student.objects.get(id=student_id)
    if request.method == 'POST':
        student.username = request.POST.get('username')

        student.first_name = request.POST.get('first_name')
        
        student.last_name = request.POST.get('last_name')
        student.email = request.POST.get('email')
        student.phone_number = request.POST.get('phone_number')
        
        student.save()
        messages.success(request, "Student updated successfully!")
        return redirect('all_students')
    return render(request, 'edit_student.html', {'student': student})

def delete_student(request, student_id):
    from .models import Student
    student = Student.objects.get(id=student_id)
    if request.method == 'POST':
        student.delete()
        messages.success(request, "Student deleted successfully!")
        return redirect('all_students')
    return render(request, 'delete_student.html', {'student': student})



def edit_teacher(request, teacher_id):
    from .models import Teacher
    teacher = Teacher.objects.get(id=teacher_id)
    if request.method == 'POST':
        teacher.username = request.POST.get('username')

        teacher.first_name = request.POST.get('first_name')
        teacher.last_name = request.POST.get('last_name')
        teacher.email = request.POST.get('email')
        teacher.phone_number = request.POST.get('phone_number')
        teacher.save()
        messages.success(request, "Teacher updated successfully!")
        return redirect('all_teachers')
    return render(request, 'edit_teacher.html', {'teacher': teacher})



def delete_teacher(request, teacher_id):
    from .models import Teacher
    teacher = Teacher.objects.get(id=teacher_id)
    if request.method == 'POST':
        teacher.delete()
        messages.success(request, "Teacher deleted successfully!")
        return redirect('all_teachers')
    return render(request, 'delete_teacher.html', {'teacher': teacher})



from django.core.mail import send_mail
from .models import Teacher

def approve_teacher(request, teacher_id):
    teacher = Teacher.objects.get(id=teacher_id)
    teacher.is_approved = True
    teacher.is_rejected = False
    teacher.save()
    send_mail(
        subject='Account Approved',
        message=f'Hello {teacher.first_name},\n\nYour account has been approved. You can now log in.\nYour password is: {teacher.password}',
        from_email='campusmanager@gmail.com',
        recipient_list=[teacher.email],
        fail_silently=False,
    )
    messages.success(request, "Teacher approved")
    return redirect('all_teachers_approval')

def reject_teacher(request, teacher_id):
    teacher = Teacher.objects.get(id=teacher_id)
    teacher.is_approved = False
    teacher.is_rejected = True
    teacher.save()
    send_mail(
        subject='Account Rejected',
        message=f'Hello {teacher.first_name},\n\nYour registration has been rejected by the admin.',
        from_email='campusmanager@gmail.com',
        recipient_list=[teacher.email],
        fail_silently=False,
    )
    messages.success(request, "Teacher rejected")
    return redirect('all_teachers_approval')




def approve_student(request, student_id):
    student = Student.objects.get(id=student_id)
    student.is_approved = True
    student.is_rejected = False
    student.save()
    send_mail(
        subject='Account Approved',
        message=f'Hello {student.first_name},\n\nYour account has been approved. You can now log in.\nYour password is: {student.password}',
        from_email='campusmanager@gmail.com',
        recipient_list=[student.email],
        fail_silently=False,
    )
    messages.success(request, "Student approved")
    return redirect('all_student_approval')

def reject_student(request, student_id):
    student = Student.objects.get(id=student_id)
    student.is_approved = False
    student.is_rejected = True
    student.save()
    send_mail(
        subject='Account Rejected',
        message=f'Hello {student.first_name},\n\nYour registration has been rejected by the admin.',
        from_email='campusmanager@gmail.com',
        recipient_list=[student.email],
        fail_silently=False,
    )
    messages.success(request, "Student rejected.")
    return redirect('all_student_approval')





def approve_accountant(request, accountant_id):
    accountant = Accountant.objects.get(id=accountant_id)
    accountant.is_approved = True
    accountant.is_rejected = False
    accountant.save()
    send_mail(
        subject='Account Approved',
        message=f'Hello {accountant.first_name},\n\nYour account has been approved. You can now log in.\nYour password is: {accountant.password}',
        from_email='campusmanager@gmail.com',
        recipient_list=[accountant.email],
        fail_silently=False,
    )
    messages.success(request, "Accountant approved.")
    return redirect('all_accountant_approval')

def reject_accountant(request, accountant_id):
    accountant = Accountant.objects.get(id=accountant_id)
    accountant.is_approved = False
    accountant.is_rejected = True
    accountant.save()
    send_mail(
        subject='Account Rejected',
        message=f'Hello {accountant.first_name},\n\nYour registration has been rejected by the admin.',
        from_email='campusmanager@gmail.com',
        recipient_list=[accountant.email],
        fail_silently=False,
    )
    messages.success(request, "Accountant rejected.")
    return redirect('all_accountant_approval')


from django.http import JsonResponse
from .models import Accountant

def check_username(request):
    username = request.GET.get('username', '')
    current_id = request.GET.get('current_id')
    
    exists = Accountant.objects.exclude(id=current_id).filter(username=username).exists()
    
    return JsonResponse({'exists': exists})



from django.http import JsonResponse
from .models import Student

def check_username_student(request):
    username = request.GET.get('username', '')
    current_id = request.GET.get('current_id')
    
    try:
        # Convert current_id to integer if it exists
        current_id = int(current_id) if current_id else None
        
        # Check if username exists excluding current student
        exists = Student.objects.exclude(id=current_id).filter(username=username).exists()
        return JsonResponse({'exists': exists})
    except:
        return JsonResponse({'exists': False})

from django.http import JsonResponse
from .models import Accountant

def check_username_teacher(request):
    username = request.GET.get('username', '')
    current_id = request.GET.get('current_id')
    
    exists = Teacher.objects.exclude(id=current_id).filter(username=username).exists()
    
    return JsonResponse({'exists': exists})



def teacher_view_student_details(request):
    teacher_id = request.session.get('teacher_id')
    assigned_students = Student.objects.filter(assigned_teacher_id=teacher_id)
    
    selected_student = None
    student_fees = None
    student_id = request.GET.get('student_id')
    
    if student_id:
        selected_student = Student.objects.get(id=student_id)
         
        student_fees = Payment.objects.filter(student=selected_student).order_by('-paid_on')
    
    context = {
        'assigned_students': assigned_students,
        'selected_student': selected_student,
        'student_fees': student_fees,
    }
    
    return render(request, 'teacher_view_student_details.html', context)