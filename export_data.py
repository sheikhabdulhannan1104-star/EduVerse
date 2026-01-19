#!/usr/bin/env python
import os
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Avatar.settings')
django.setup()

from App.models import *
from django.contrib.auth.models import User

def export_data():
    data = {
        'users': [],
        'user_profiles': [],
        'teachers': [],
        'consultations': [],
        'events': [],
        'audit_subjects': [],
        'semesters': [],
        'subjects': [],
        'student_schedules': []
    }
    
    # Export Users
    for user in User.objects.all():
        user_data = {
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'is_staff': user.is_staff,
            'is_active': user.is_active,
            'date_joined': user.date_joined.isoformat(),
        }
        # Get password hash
        user_data['password'] = user.password
        data['users'].append(user_data)
    
    # Export User Profiles
    for profile in UserProfile.objects.all():
        profile_data = {
            'user_username': profile.user.username,
            'department': profile.department,
            'semester_number': profile.semester.number if profile.semester else None,
            'profile_image': str(profile.profile_image) if profile.profile_image else None,
            'user_type': profile.user_type,
        }
        data['user_profiles'].append(profile_data)
    
    # Export Teachers
    for teacher in Teacher.objects.all():
        teacher_data = {
            'user_username': teacher.user.username if teacher.user else None,
            'name': teacher.name,
            'title': teacher.title,
            'office_room': teacher.office_room,
            'email': teacher.email,
            'available_time': teacher.available_time,
            'photo': str(teacher.photo) if teacher.photo else None,
            'brief_profile': teacher.brief_profile,
            'education1': teacher.education1,
            'education2': teacher.education2,
            'education3': teacher.education3,
            'research_area': teacher.research_area,
            'slug': teacher.slug,
        }
        data['teachers'].append(teacher_data)
    
    # Export Consultations
    for cons in Consultation.objects.all():
        cons_data = {
            'student_username': cons.student.username,
            'teacher_name': cons.teacher.name,
            'day': cons.day,
            'time': str(cons.time),
            'created_at': cons.created_at.isoformat(),
            'status': cons.status,
        }
        data['consultations'].append(cons_data)
    
    # Export Events
    for event in Event.objects.all():
        event_data = {
            'event_name': event.event_name,
            'event_date': str(event.event_date),
            'event_time': str(event.event_time),
            'event_venue': event.event_venue,
            'event_image': str(event.event_image) if event.event_image else None,
        }
        data['events'].append(event_data)
    
    # Export Audit Subjects
    for subj in AuditSubject.objects.all():
        subj_data = {
            'user_username': subj.user.username,
            'subject_name': subj.subject_name,
            'approved': subj.approved,
            'selected_at': subj.selected_at.isoformat(),
        }
        data['audit_subjects'].append(subj_data)
    
    # Export Semesters
    for semester in Semester.objects.all():
        semester_data = {
            'number': semester.number,
        }
        data['semesters'].append(semester_data)
    
    # Export Subjects
    for subject in Subject.objects.all():
        subject_data = {
            'semester_number': subject.semester.number,
            'name': subject.name,
            'code': subject.code,
            'time_slot': subject.time_slot,
            'teacher_name': subject.teacher_name,
            'room_number': subject.room_number,
        }
        data['subjects'].append(subject_data)
    
    # Export Student Schedules
    for schedule in StudentSchedule.objects.all():
        schedule_data = {
            'student_username': schedule.student.username,
            'semester_number': schedule.semester.number,
            'subject_codes': [subj.code for subj in schedule.subjects.all()],
        }
        data['student_schedules'].append(schedule_data)
    
    # Save to JSON file
    with open('local_data_export.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print("Data exported to local_data_export.json")
    print(f"Users: {len(data['users'])}")
    print(f"User Profiles: {len(data['user_profiles'])}")
    print(f"Teachers: {len(data['teachers'])}")
    print(f"Consultations: {len(data['consultations'])}")
    print(f"Events: {len(data['events'])}")
    print(f"Audit Subjects: {len(data['audit_subjects'])}")
    print(f"Semesters: {len(data['semesters'])}")
    print(f"Subjects: {len(data['subjects'])}")
    print(f"Student Schedules: {len(data['student_schedules'])}")

if __name__ == '__main__':
    export_data()
