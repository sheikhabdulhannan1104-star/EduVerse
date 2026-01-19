#!/usr/bin/env python
import os
import django
import json
from datetime import datetime, date, time

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Avatar.settings')
django.setup()

from App.models import *
from django.contrib.auth.models import User
from django.core.files.base import ContentFile

def import_data():
    with open('local_data_export.json', 'r') as f:
        data = json.load(f)
    
    print("Starting data import...")
    
    # Import Users first
    user_map = {}
    for user_data in data['users']:
        try:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'first_name': user_data.get('first_name', ''),
                    'last_name': user_data.get('last_name', ''),
                    'is_staff': user_data.get('is_staff', False),
                    'is_active': user_data.get('is_active', True),
                    'date_joined': user_data.get('date_joined'),
                }
            )
            if not created:
                print(f"User {user.username} already exists")
            else:
                user.password = user_data['password']  # Keep existing hash
                user.save()
                print(f"Created user: {user.username}")
            user_map[user.username] = user
        except Exception as e:
            print(f"Error creating user {user_data['username']}: {e}")
    
    # Import Semesters
    semester_map = {}
    for i in range(1, 9):  # Create semesters 1-8
        semester, created = Semester.objects.get_or_create(number=i)
        semester_map[i] = semester
        if created:
            print(f"Created semester {i}")
    
    # Import User Profiles
    for profile_data in data['user_profiles']:
        try:
            user = user_map.get(profile_data['user_username'])
            if user:
                profile, created = UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'department': profile_data.get('department'),
                        'semester': semester_map.get(profile_data.get('semester_number')) if profile_data.get('semester_number') else None,
                        'user_type': profile_data.get('user_type', 'student'),
                    }
                )
                if created:
                    print(f"Created profile for {user.username}")
                else:
                    print(f"Profile for {user.username} already exists")
        except Exception as e:
            print(f"Error creating profile for {profile_data['user_username']}: {e}")
    
    # Import Teachers
    teacher_map = {}
    for teacher_data in data['teachers']:
        try:
            user = user_map.get(teacher_data.get('user_username')) if teacher_data.get('user_username') else None
            teacher, created = Teacher.objects.get_or_create(
                name=teacher_data['name'],
                defaults={
                    'user': user,
                    'title': teacher_data.get('title'),
                    'office_room': teacher_data.get('office_room'),
                    'email': teacher_data.get('email'),
                    'available_time': teacher_data.get('available_time'),
                    'brief_profile': teacher_data.get('brief_profile'),
                    'education1': teacher_data.get('education1'),
                    'education2': teacher_data.get('education2'),
                    'education3': teacher_data.get('education3'),
                    'research_area': teacher_data.get('research_area'),
                    'slug': teacher_data.get('slug'),
                }
            )
            teacher_map[teacher.name] = teacher
            if created:
                print(f"Created teacher: {teacher.name}")
            else:
                print(f"Teacher {teacher.name} already exists")
        except Exception as e:
            print(f"Error creating teacher {teacher_data['name']}: {e}")
    
    # Import Events
    for event_data in data['events']:
        try:
            event, created = Event.objects.get_or_create(
                event_name=event_data['event_name'],
                defaults={
                    'event_date': event_data['event_date'],
                    'event_time': event_data['event_time'],
                    'event_venue': event_data['event_venue'],
                }
            )
            if created:
                print(f"Created event: {event.event_name}")
            else:
                print(f"Event {event.event_name} already exists")
        except Exception as e:
            print(f"Error creating event {event_data['event_name']}: {e}")
    
    # Import Consultations
    for cons_data in data['consultations']:
        try:
            student = user_map.get(cons_data['student_username'])
            teacher = teacher_map.get(cons_data['teacher_name'])
            if student and teacher:
                consultation, created = Consultation.objects.get_or_create(
                    student=student,
                    teacher=teacher,
                    day=cons_data['day'],
                    time=cons_data['time'],
                    defaults={
                        'status': cons_data.get('status', 'Pending'),
                        'created_at': cons_data.get('created_at'),
                    }
                )
                if created:
                    print(f"Created consultation: {student.username} -> {teacher.name}")
                else:
                    print(f"Consultation already exists: {student.username} -> {teacher.name}")
        except Exception as e:
            print(f"Error creating consultation: {e}")
    
    # Import Audit Subjects
    for subj_data in data['audit_subjects']:
        try:
            user = user_map.get(subj_data['user_username'])
            if user:
                audit_subject, created = AuditSubject.objects.get_or_create(
                    user=user,
                    subject_name=subj_data['subject_name'],
                    defaults={
                        'approved': subj_data.get('approved', False),
                        'selected_at': subj_data.get('selected_at'),
                    }
                )
                if created:
                    print(f"Created audit subject: {user.username} - {subj_data['subject_name']}")
        except Exception as e:
            print(f"Error creating audit subject: {e}")
    
    print("Data import completed!")

if __name__ == '__main__':
    import_data()
