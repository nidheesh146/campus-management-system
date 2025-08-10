from django.db import models
from django.contrib.auth.models import User


from django.db import models

class Accountant(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=10)
    password = models.CharField(max_length=20,null=True)   
    is_approved = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)

    def __str__(self):
        return self.username


            


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name
    
    
    
    
    
class Teacher(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=10)
    password = models.CharField(max_length=20, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='teachers')
    is_approved = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)
    def __str__(self):
        return self.username
    
    
from django.db import models

class TeacherNotification(models.Model):
    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    
class Student(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=10)
    password = models.CharField(max_length=20, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    assigned_teacher = models.ForeignKey('Teacher', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_students')
    is_approved = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)
    def __str__(self):
        return self.username
    
    
    
    
from django.db import models

class Attendance(models.Model):
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='attendances')
    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=[('Present', 'Present'), ('Absent', 'Absent')])

    def __str__(self):
        return f"{self.student.username} - {self.date} - {self.status}"
    
    
    
class FeeFine(models.Model):
    category = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    
    
class Payment(models.Model):
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='payments')
    fee_fine = models.ForeignKey('FeeFine', on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Paid')   

    def __str__(self):
        return f"{self.student.username} paid {self.amount} for {self.fee_fine.category}"
    
    
class StudentAlert(models.Model):
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='alerts')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Alert from {self.student.username} at {self.created_at}"