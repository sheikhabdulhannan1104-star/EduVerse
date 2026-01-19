from django.contrib import admin
from App.models import Consultation, Event, Notification, Semester, StudentSchedule, Subject, Teacher, TimeSlot, UserProfile, ChatBot
from .forms import TimeSlotForm
from .models import AuditSubject

@admin.register(AuditSubject)
class AuditSubjectAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject_name', 'approved', 'selected_at')
    list_editable = ('approved',)  # Allows admin to check/uncheck the approved box directly in the list
    list_filter = ('approved', 'selected_at',)
    search_fields = ('user__username', 'subject_name')
    
class TimeSlotAdmin(admin.ModelAdmin):
    form = TimeSlotForm
admin.site.register(TimeSlot, TimeSlotAdmin)
admin.site.register(UserProfile)
admin.site.register(Event)
admin.site.register(Teacher)
admin.site.register(Consultation)
admin.site.register(Notification)
admin.site.register(Semester)
admin.site.register(Subject)
admin.site.register(StudentSchedule)
admin.site.register(ChatBot)

