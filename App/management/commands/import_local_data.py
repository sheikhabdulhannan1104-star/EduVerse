from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from App.models import *
import json
import os

class Command(BaseCommand):
    help = 'Import local data from export file'

    def handle(self, *args, **options):
        self.stdout.write('Starting data import from local_data_export.json...')
        
        # Check if file exists
        if not os.path.exists('local_data_export.json'):
            self.stderr.write('Error: local_data_export.json not found')
            return
        
        with open('local_data_export.json', 'r') as f:
            data = json.load(f)
        
        # Import Users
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
                    }
                )
                if not created:
                    self.stdout.write(f'User {user.username} already exists')
                else:
                    # Set password properly - if it's already hashed, use it directly
                    password = user_data.get('password', '')
                    if password.startswith('pbkdf2_'):
                        # Already hashed, set directly
                        user.password = password
                    else:
                        # Plain text, hash it
                        user.set_password(password)
                    user.save()
                    self.stdout.write(f'Created user: {user.username}')
                user_map[user.username] = user
            except Exception as e:
                self.stderr.write(f'Error creating user {user_data["username"]}: {e}')
        
        # Import Semesters (from data or create default 1-8)
        semester_map = {}
        if 'semesters' in data and data['semesters']:
            # Import semesters from data
            for sem_data in data['semesters']:
                semester, created = Semester.objects.get_or_create(number=sem_data['number'])
                semester_map[sem_data['number']] = semester
                if created:
                    self.stdout.write(f'Created semester: {semester.number}')
        else:
            # Create default semesters 1-8 if not in data
            for i in range(1, 9):
                semester, created = Semester.objects.get_or_create(number=i)
                semester_map[i] = semester
        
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
                        self.stdout.write(f'Created profile for {user.username}')
            except Exception as e:
                self.stderr.write(f'Error creating profile: {e}')
        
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
                    self.stdout.write(f'Created teacher: {teacher.name}')
            except Exception as e:
                self.stderr.write(f'Error creating teacher: {e}')
        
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
                    self.stdout.write(f'Created event: {event.event_name}')
            except Exception as e:
                self.stderr.write(f'Error creating event: {e}')
        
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
                        }
                    )
                    if created:
                        self.stdout.write(f'Created consultation: {student.username} -> {teacher.name}')
            except Exception as e:
                self.stderr.write(f'Error creating consultation: {e}')
        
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
                        }
                    )
                    if created:
                        self.stdout.write(f'Created audit subject: {user.username} - {subj_data["subject_name"]}')
            except Exception as e:
                self.stderr.write(f'Error creating audit subject: {e}')
        
        # Import Subjects
        subject_map = {}
        if 'subjects' in data:
            for subj_data in data['subjects']:
                try:
                    semester = semester_map.get(subj_data.get('semester_number'))
                    if semester:
                        subject, created = Subject.objects.get_or_create(
                            code=subj_data['code'],
                            defaults={
                                'semester': semester,
                                'name': subj_data.get('name', ''),
                                'time_slot': subj_data.get('time_slot', ''),
                                'teacher_name': subj_data.get('teacher_name', ''),
                                'room_number': subj_data.get('room_number', ''),
                            }
                        )
                        subject_map[subj_data['code']] = subject
                        if created:
                            self.stdout.write(f'Created subject: {subject.name} ({subject.code})')
                except Exception as e:
                    self.stderr.write(f'Error creating subject {subj_data.get("code", "unknown")}: {e}')
        
        # Import Student Schedules
        if 'student_schedules' in data:
            for schedule_data in data['student_schedules']:
                try:
                    student = user_map.get(schedule_data['student_username'])
                    semester = semester_map.get(schedule_data.get('semester_number'))
                    if student and semester:
                        schedule, created = StudentSchedule.objects.get_or_create(
                            student=student,
                            semester=semester
                        )
                        # Add subjects to schedule
                        for subject_code in schedule_data.get('subject_codes', []):
                            subject = subject_map.get(subject_code)
                            if subject:
                                schedule.subjects.add(subject)
                        if created:
                            self.stdout.write(f'Created schedule for {student.username} - Semester {semester.number}')
                except Exception as e:
                    self.stderr.write(f'Error creating student schedule: {e}')
        
        self.stdout.write(self.style.SUCCESS('Data import completed!'))
