from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta, date, time
from App.models import *
import random


class Command(BaseCommand):
    help = 'Add dummy data to all tables for testing'

    def handle(self, *args, **options):
        self.stdout.write('Starting to add dummy data...')
        
        # Create Semesters (1-8)
        self.stdout.write('Creating semesters...')
        semesters = []
        for i in range(1, 9):
            semester, created = Semester.objects.get_or_create(number=i)
            semesters.append(semester)
            if created:
                self.stdout.write(f'  Created semester {i}')
        
        # Create Users (Students and Teachers)
        self.stdout.write('Creating users...')
        student_users = []
        teacher_users = []
        
        # Create 10 student users
        for i in range(1, 11):
            username = f'student{i}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}.lhr@rootsivy.edu.pk',
                    'first_name': f'Student{i}',
                    'last_name': 'Test',
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'  Created student user: {username}')
            student_users.append(user)
            
            # Create UserProfile for student
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'user_type': 'student',
                    'semester': random.choice(semesters),
                    'department': 'Computer Science',
                    # Use the built-in default profile image so UI is never blank
                    'profile_image': 'profile_images/default.jpg',
                }
            )
        
        # Create 5 teacher users
        teacher_names = [
            ('Dr. Sarah Ahmed', 'sarah.ahmed'),
            ('Prof. Muhammad Ali', 'muhammad.ali'),
            ('Dr. Fatima Khan', 'fatima.khan'),
            ('Prof. Hassan Raza', 'hassan.raza'),
            ('Dr. Ayesha Malik', 'ayesha.malik'),
        ]
        
        for name, username in teacher_names:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}.lhr@rootsivy.edu.pk',
                    'first_name': name.split()[0],
                    'last_name': ' '.join(name.split()[1:]),
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'  Created teacher user: {username}')
            teacher_users.append(user)
            
            # Create UserProfile for teacher
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'user_type': 'teacher',
                    'department': 'Computer Science',
                }
            )
        
        # Create Teachers
        self.stdout.write('Creating teachers...')
        teacher_titles = [
            ('Dr. Sarah Ahmed', 'Associate Professor', 'S-201', 'Monday to Friday, 10:00 AM - 2:00 PM'),
            ('Prof. Muhammad Ali', 'Professor', 'S-202', 'Monday to Friday, 9:00 AM - 1:00 PM'),
            ('Dr. Fatima Khan', 'Assistant Professor', 'S-203', 'Monday to Friday, 11:00 AM - 3:00 PM'),
            ('Prof. Hassan Raza', 'Professor', 'S-204', 'Monday to Friday, 2:00 PM - 5:00 PM'),
            ('Dr. Ayesha Malik', 'Associate Professor', 'S-205', 'Monday to Friday, 3:00 PM - 6:00 PM'),
        ]
        
        teachers = []
        for i, (name, title, office, avail_time) in enumerate(teacher_titles):
            user = teacher_users[i] if i < len(teacher_users) else None
            teacher, created = Teacher.objects.get_or_create(
                name=name,
                defaults={
                    'user': user,
                    'title': title,
                    'office_room': office,
                    'email': f'{teacher_names[i][1]}.lhr@rootsivy.edu.pk',
                    'available_time': avail_time,
                    'brief_profile': f'{name} is an experienced educator with expertise in Computer Science. They have been teaching for over 10 years and are passionate about student success.',
                    'education1': 'Ph.D. in Computer Science from University of Engineering and Technology',
                    'education2': 'M.S. in Software Engineering',
                    'education3': 'B.S. in Computer Science',
                    'research_area': 'Machine Learning, Data Structures, Algorithms, Software Engineering',
                    # Use an existing teacher image so appointment cards look complete
                    # This file exists in the repo under media/teachers/
                    'photo': 'teachers/th1.jpeg',
                }
            )
            if created:
                self.stdout.write(f'  Created teacher: {name}')
            teachers.append(teacher)
        
        # Create TimeSlots for teachers
        self.stdout.write('Creating time slots...')
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        times_list = ['09:00', '10:00', '11:00', '14:00', '15:00', '16:00']
        
        for teacher in teachers:
            for day in random.sample(days, 3):  # Each teacher available 3 days
                slot_time = random.choice(times_list)
                TimeSlot.objects.get_or_create(
                    teacher=teacher,
                    day=day,
                    time=slot_time,
                )
        self.stdout.write(f'  Created time slots for {len(teachers)} teachers')
        
        # Create Subjects
        self.stdout.write('Creating subjects...')
        subjects_data = [
            # Semester 1
            ('Introduction to Programming', 'CS101', 1, '9:00 AM TO 10:30 AM', 'Dr. Sarah Ahmed', 'S-101'),
            ('Discrete Mathematics', 'CS102', 1, '10:30 AM TO 12:00 PM', 'Prof. Muhammad Ali', 'S-102'),
            ('English Composition', 'ENG101', 1, '1:00 PM TO 2:30 PM', 'Dr. Fatima Khan', 'S-103'),
            ('Calculus I', 'MATH101', 1, '2:30 PM TO 4:00 PM', 'Prof. Hassan Raza', 'S-104'),
            ('Introduction to Computer Science', 'CS103', 1, '4:00 PM TO 5:30 PM', 'Dr. Ayesha Malik', 'S-105'),
            
            # Semester 2
            ('Data Structures', 'CS201', 2, '9:00 AM TO 10:30 AM', 'Dr. Sarah Ahmed', 'S-101'),
            ('Object-Oriented Programming', 'CS202', 2, '10:30 AM TO 12:00 PM', 'Prof. Muhammad Ali', 'S-102'),
            ('Linear Algebra', 'MATH201', 2, '1:00 PM TO 2:30 PM', 'Dr. Fatima Khan', 'S-103'),
            ('Database Systems', 'CS203', 2, '2:30 PM TO 4:00 PM', 'Prof. Hassan Raza', 'S-104'),
            ('Web Development', 'CS204', 2, '4:00 PM TO 5:30 PM', 'Dr. Ayesha Malik', 'S-105'),
            
            # Semester 3
            ('Algorithms', 'CS301', 3, '9:00 AM TO 10:30 AM', 'Dr. Sarah Ahmed', 'S-101'),
            ('Operating Systems', 'CS302', 3, '10:30 AM TO 12:00 PM', 'Prof. Muhammad Ali', 'S-102'),
            ('Computer Networks', 'CS303', 3, '1:00 PM TO 2:30 PM', 'Dr. Fatima Khan', 'S-103'),
            ('Software Engineering', 'CS304', 3, '2:30 PM TO 4:00 PM', 'Prof. Hassan Raza', 'S-104'),
            ('Machine Learning', 'CS305', 3, '4:00 PM TO 5:30 PM', 'Dr. Ayesha Malik', 'S-105'),
            
            # Semester 4
            ('Artificial Intelligence', 'CS401', 4, '9:00 AM TO 10:30 AM', 'Dr. Sarah Ahmed', 'S-101'),
            ('Computer Graphics', 'CS402', 4, '10:30 AM TO 12:00 PM', 'Prof. Muhammad Ali', 'S-102'),
            ('Cybersecurity', 'CS403', 4, '1:00 PM TO 2:30 PM', 'Dr. Fatima Khan', 'S-103'),
            ('Mobile App Development', 'CS404', 4, '2:30 PM TO 4:00 PM', 'Prof. Hassan Raza', 'S-104'),
            ('Cloud Computing', 'CS405', 4, '4:00 PM TO 5:30 PM', 'Dr. Ayesha Malik', 'S-105'),
        ]
        
        subjects = []
        for name, code, sem_num, time_slot, teacher_name, room in subjects_data:
            semester = semesters[sem_num - 1]
            subject, created = Subject.objects.get_or_create(
                code=code,
                defaults={
                    'semester': semester,
                    'name': name,
                    'time_slot': time_slot,
                    'teacher_name': teacher_name,
                    'room_number': room,
                }
            )
            if created:
                self.stdout.write(f'  Created subject: {name} ({code})')
            subjects.append(subject)
        
        # Create StudentSchedules
        self.stdout.write('Creating student schedules...')
        for student in student_users[:5]:  # First 5 students
            semester = random.choice(semesters[:4])  # Semesters 1-4
            schedule, created = StudentSchedule.objects.get_or_create(
                student=student,
                semester=semester,
            )
            # Add 3-5 subjects to each schedule
            semester_subjects = [s for s in subjects if s.semester == semester]
            if semester_subjects:
                selected_subjects = random.sample(semester_subjects, min(4, len(semester_subjects)))
                for subject in selected_subjects:
                    schedule.subjects.add(subject)
            if created:
                self.stdout.write(f'  Created schedule for {student.username}')
        
        # Create Events (without images for dummy data)
        self.stdout.write('Creating events...')
        events_data = [
            ('Tech Fest 2024', date.today() + timedelta(days=7), time(10, 0), 'Main Auditorium'),
            ('Career Fair', date.today() + timedelta(days=14), time(9, 0), 'Exhibition Hall'),
            ('Hackathon Competition', date.today() + timedelta(days=21), time(8, 0), 'Computer Lab'),
            ('Guest Lecture: AI in Industry', date.today() + timedelta(days=10), time(14, 0), 'Lecture Hall A'),
            ('Sports Day', date.today() + timedelta(days=30), time(8, 0), 'Sports Ground'),
        ]
        
        for event_name, event_date, event_time, venue in events_data:
            event, created = Event.objects.get_or_create(
                event_name=event_name,
                defaults={
                    'event_date': event_date,
                    'event_time': event_time,
                    'event_venue': venue,
                    'event_image': None,  # No image for dummy data
                }
            )
            if created:
                self.stdout.write(f'  Created event: {event_name}')
        
        # Create Consultations
        self.stdout.write('Creating consultations...')
        statuses = ['Pending', 'Accepted', 'Rejected']
        for i in range(10):
            student = random.choice(student_users)
            teacher = random.choice(teachers)
            day = random.choice(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'])
            consult_time = random.choice(['09:00', '10:00', '11:00', '14:00', '15:00'])
            status = random.choice(statuses)
            
            consultation, created = Consultation.objects.get_or_create(
                student=student,
                teacher=teacher,
                day=day,
                time=consult_time,
                defaults={
                    'status': status,
                }
            )
            if created:
                self.stdout.write(f'  Created consultation: {student.username} - {teacher.name}')
        
        # Create Notifications
        self.stdout.write('Creating notifications...')
        notifications_data = [
            (None, 'Welcome to EduVerse! Check out the new features.'),
            (None, 'Registration for Spring 2024 semester is now open.'),
            (None, 'Library hours have been extended. New timings: 8 AM - 8 PM.'),
            (None, 'Mid-term exams will begin next week. Please check your schedule.'),
        ]
        
        for user, message in notifications_data:
            notification, created = Notification.objects.get_or_create(
                user=user,
                message=message,
            )
            if created:
                self.stdout.write(f'  Created notification: {message[:50]}...')
        
        # Create personal notifications for some users
        for student in student_users[:3]:
            notification, created = Notification.objects.get_or_create(
                user=student,
                message=f'Your consultation request has been accepted, {student.username}!',
            )
            if created:
                self.stdout.write(f'  Created personal notification for {student.username}')
        
        # Create AuditSubjects
        self.stdout.write('Creating audit subjects...')
        audit_subjects = ['Advanced Algorithms', 'Distributed Systems', 'Computer Vision', 'Natural Language Processing']
        for student in student_users[:3]:
            for subject_name in random.sample(audit_subjects, 2):
                audit_subject, created = AuditSubject.objects.get_or_create(
                    user=student,
                    subject_name=subject_name,
                    defaults={
                        'approved': random.choice([True, False]),
                    }
                )
                if created:
                    self.stdout.write(f'  Created audit subject: {subject_name} for {student.username}')
        
        # Create ChatBot entries
        self.stdout.write('Creating chatbot entries...')
        chatbot_qa = [
            ('What is the deadline for project submission?', 'The deadline for project submission is usually 2 weeks before the final exams. Please check with your course instructor for specific dates.'),
            ('How can I book a consultation with a professor?', 'You can book a consultation by going to the Appointment section, selecting a professor, and choosing an available time slot.'),
            ('Where can I find my class schedule?', 'Your class schedule is available on the home page. You can also filter by semester to see specific courses.'),
        ]
        
        for student in student_users[:3]:
            for question, answer in chatbot_qa:
                chatbot, created = ChatBot.objects.get_or_create(
                    user=student,
                    question=question,
                    defaults={
                        'answer': answer,
                    }
                )
                if created:
                    self.stdout.write(f'  Created chatbot entry for {student.username}')
        
        self.stdout.write(self.style.SUCCESS('\nSuccessfully added dummy data to all tables!'))
        self.stdout.write('\nSummary:')
        self.stdout.write(f'  - Semesters: {Semester.objects.count()}')
        self.stdout.write(f'  - Users: {User.objects.count()}')
        self.stdout.write(f'  - Teachers: {Teacher.objects.count()}')
        self.stdout.write(f'  - Subjects: {Subject.objects.count()}')
        self.stdout.write(f'  - Events: {Event.objects.count()}')
        self.stdout.write(f'  - Consultations: {Consultation.objects.count()}')
        self.stdout.write(f'  - Notifications: {Notification.objects.count()}')
        self.stdout.write(f'  - Student Schedules: {StudentSchedule.objects.count()}')
        self.stdout.write(f'  - Audit Subjects: {AuditSubject.objects.count()}')
        self.stdout.write(f'  - ChatBot Entries: {ChatBot.objects.count()}')
        self.stdout.write('\nTest credentials:')
        self.stdout.write('  Students: student1 to student10 (password: password123)')
        self.stdout.write('  Teachers: sarah.ahmed, muhammad.ali, fatima.khan, hassan.raza, ayesha.malik (password: password123)')
