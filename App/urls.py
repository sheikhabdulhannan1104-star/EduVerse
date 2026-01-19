from django.contrib import admin
from django.urls import include, path

from App import views

urlpatterns = [
    path('health/', views.health_check, name='health_check'),
    path('register/',views.Register,name='register'),
    path('', views.prehome, name='home'),
    path('login/',views.Login,name='login'),
    path('logout/', views.LogoutView, name='logout'),
    path('Roadmap/',views.Roadmap,name='Roadmap'),
    path('prehome/',views.prehome,name='prehome'),
    path('notification/',views.notification,name='notification'),
    path('teachernotification/',views.teachernotification,name='teachernotification'),
    path('map/',views.map,name='map'),
    path('home/',views.home,name='home'),
    path('Events/',views.Events,name='Events'),
    path('Events/delete/<int:event_id>/', views.event_delete, name='event_delete'),
    path('Events/edit/<int:event_id>/', views.edit_event, name='edit_event'),
    path('consult/<slug:slug>/', views.consult, name='consult'),
    path('teacherhome/',views.teacherhome,name='teacherhome'),
    path('meeting/',views.meeting,name='meeting'),
    path('chatbot/',views.chatbot,name='chatbot'),
    path('changepassword/',views.changepassword,name='changepassword'),
    path('teacherchange/',views.teacherchange,name='teacherchange'),
    path('history/',views.history,name='history'),
    path('Audit/',views.Audit,name='Audit'),
    path('add-subject/', views.add_subject, name='add_subject'),
    path('Audit1/',views.Audit1,name='Audit1'),
    path('api/Avatar/',views.Avatar, name='Avatar'),
    path('Appoint/',views.Appoint,name='Appoint'),
    path('submit-subjects/', views.submit_subjects, name='submit_subjects'),
    path('guest-login/', views.guest_login, name='guest_login'),
    path('AboutApp/',views.AboutApp,name='AboutApp'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path('submit-subjects/', views.submit_subjects, name='submit_subjects'),
    path('sample/',views.sample, name='sample'),
    path('policy/',views.policy,name='policy')
]
