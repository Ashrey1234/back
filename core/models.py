from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import random

# ----------------------
# Custom User Model
# ----------------------
class User(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('institute', 'Institute'),
        ('university', 'University'),
        ('admin', 'Admin'),
        ('officer', 'Officer')
    ]
    CATEGORY_CHOICES = [
        ('local', 'Local'),
        ('foreign', 'Foreign')
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='local')

    def __str__(self):
        return f"{self.username} ({self.role})"


# ----------------------
# Fee Structure Model
# ----------------------
class FeeStructure(models.Model):
    role_type = models.CharField(max_length=20)
    category = models.CharField(max_length=20)
    amount = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.role_type}-{self.category}: {self.amount}"


# ----------------------
# Payment Model
# ----------------------
# class Payment(models.Model):
#     user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
#     role = models.CharField(max_length=20)
#     nationality = models.CharField(max_length=20)
#     amount = models.PositiveIntegerField()
#     control_number = models.CharField(max_length=20, unique=True)
#     generated_at = models.DateTimeField(default=timezone.now)

#     def generate_control_number(self):
#         for _ in range(10):
#             cn = "20007" + ''.join([str(random.randint(0, 9)) for _ in range(7)])
#             if not Payment.objects.filter(control_number=cn).exists():
#                 self.control_number = cn
#                 self.save()
#                 return cn
#         raise ValueError("Failed to generate unique control number")

#     def __str__(self):
#         return f"{self.control_number} ({self.amount})"


class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    role = models.CharField(max_length=20)
    nationality = models.CharField(max_length=20)
    amount = models.PositiveIntegerField()
    control_number = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=20, default='pending')  # <<< Add this
    generated_at = models.DateTimeField(default=timezone.now)

    def generate_control_number(self):
        for _ in range(10):
            cn = "20007" + ''.join([str(random.randint(0, 9)) for _ in range(7)])
            if not Payment.objects.filter(control_number=cn).exists():
                self.control_number = cn
                self.save()
                return cn
        raise ValueError("Failed to generate unique control number")

    def __str__(self):
        return f"{self.control_number} ({self.amount})"


# ----------------------
# Application Model
# ----------------------
# class Application(models.Model):
#     STATUS_CHOICES = [
#         ('pending', 'Pending'),
#         ('approved', 'Approved'),
#         ('rejected', 'Rejected')
#     ]
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#     title = models.CharField(max_length=255)
#     description = models.TextField()
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
#     submitted_at = models.DateTimeField(default=timezone.now)

#     def __str__(self):
#         return f"{self.title} ({self.status})"

class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255, default="Default Title")   # add default
    description = models.TextField(default="No description")            # add default
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    submitted_at = models.DateTimeField(default=timezone.now)

# ----------------------
# Document Model
# ----------------------
class Document(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE)
    file = models.FileField(upload_to='documents/')
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.file.name}"


# ----------------------
# Certificate Model
# ----------------------
class Certificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='certificates/')
    issued_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} Certificate"


# ----------------------
# PDF Template Model
# ----------------------
class PDFTemplate(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='pdfs/')
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name
