from django.db import models
from django.contrib.auth.models import User
from jupyterlab_server import slugify

class AuditSubject(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='audit_subjects')
    subject_name = models.CharField(max_length=100)
    approved = models.BooleanField(default=False)
    selected_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject_name} ({'Approved' if self.approved else 'Pending'}) for {self.user.username}"

class Event(models.Model):
    event_name = models.CharField(max_length=100)
    event_date = models.DateField()
    event_time = models.TimeField()
    event_venue = models.CharField(max_length=100)
    event_image = models.ImageField(blank=True, null=True)

    def __str__(self):
        return self.event_name

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=100)
    office_room = models.CharField(max_length=50)
    email = models.EmailField()
    available_time = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='teachers/', blank=True, null=True)
    brief_profile = models.TextField()
    education1 = models.TextField() 
    education2 = models.TextField(null=True, blank=True)
    education3 = models.TextField(null=True, blank=True)
    research_area = models.TextField()
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class TimeSlot(models.Model):
    DAYS =[
        ('Monday' , 'Monday'),
        ('Tuesday' , 'Tuesday'),
        ('Wednesday' , 'Wednesday'),
        ('Thursday' , 'Thursday'),
        ('Friday' , 'Friday'),
        ('Saturday' , 'Saturday'),
    ]
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name='timeslots')
    day = models.CharField(max_length=10, choices=DAYS)
    time = models.TimeField()

    def __str__(self):
        return f"{self.teacher.name} - {self.day} - {self.time}"
    
class Consultation(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]
    student = models.ForeignKey(User, on_delete=models.CASCADE)  # Links to user
    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE)  # Links to Teacher model
    day = models.CharField(max_length=10)
    time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.student.username} - {self.teacher.name} on {self.day} at {self.time}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # Null means general
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)  # For personal notifications
    read_by = models.ManyToManyField(User, blank=True, related_name='read_general_notifications')  # For general

    def __str__(self):
        return self.message

class Semester(models.Model):
    number = models.IntegerField(unique=True)  # 1 to 8

    def __str__(self):
        return f"Semester {self.number}"

class Subject(models.Model):
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    time_slot = models.CharField(max_length=100)
    teacher_name = models.CharField(max_length=255, blank=True, null=True)
    room_number = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.code}) - {self.semester}"



class UserProfile(models.Model):
    USER_TYPES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPES, default='student')
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, null=True, blank=True)
    profile_image = models.ImageField(upload_to='profile_images/', default='profile_images/default.jpg',blank=True)
    department = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.user.username

class StudentSchedule(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    subjects = models.ManyToManyField(Subject)
    def __str__(self):
        return f"{self.student.username} - Semester {self.semester.number}"
    
    
class ChatBot(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.TextField()
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"ChatBot Q&A by {self.user.username} on {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}"