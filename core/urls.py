
from django.urls import path
from . import views


urlpatterns = [

    # Dashboard URLs

    path(
        'volunteer/dashboard/',
        views.volunteer_dashboard,
        name='volunteer_dashboard'
    ),

    path(
        'organizer/dashboard/',
        views.organizer_dashboard,
        name='organizer_dashboard'
    ),

    path(
        'zone-lead/dashboard/',
        views.zone_lead_dashboard,
        name='zone_lead_dashboard'
    ),

    path(
        'administrator/dashboard/',
        views.administrator_dashboard,
        name='administrator_dashboard'
    ),

    # Event URLs

    path('events/', views.event_list, name='event_list'),

    path(
        'events/create/',
        views.event_create,
        name='event_create'
    ),

    path(
        'events/<int:event_id>/edit/',
        views.event_update,
        name='event_update'
    ),

    path(
        'events/<int:event_id>/delete/',
        views.event_delete,
        name='event_delete'
    ),

    # Shift URLs

    path('shifts/', views.shift_list, name='shift_list'),

    path(
        'shifts/create/',
        views.shift_create,
        name='shift_create'
    ),

    path(
        'shifts/<int:shift_id>/edit/',
        views.shift_update,
        name='shift_update'
    ),

    path(
        'shifts/<int:shift_id>/delete/',
        views.shift_delete,
        name='shift_delete'
    ),

    # Volunteer Signup

    path(
        'shifts/<int:shift_id>/signup/',
        views.signup_create,
        name='signup_create'
    ),

    path(
        'signups/<int:signup_id>/withdraw/',
        views.signup_withdraw,
        name='signup_withdraw'
    ),

    # Attendance URLs

    path(
        'attendance/<int:signup_id>/',
        views.attendance_mark,
        name='attendance_mark'
    ),

    path(
        'shifts/<int:shift_id>/attendance/',
        views.attendance_roster,
        name='attendance_roster'
    ),

    path(
        'volunteer/attendance/',
        views.volunteer_attendance,
        name='volunteer_attendance'
    ),

    # Announcement URLs

    path(
        'announcements/',
        views.announcement_list,
        name='announcement_list'
    ),

    path(
        'announcements/create/',
        views.announcement_create,
        name='announcement_create'
    ),

    path(
        'announcements/<int:announcement_id>/edit/',
        views.announcement_update,
        name='announcement_update'
    ),

    path(
        'announcements/<int:announcement_id>/delete/',
        views.announcement_delete,
        name='announcement_delete'
    ),

    # Audit Log URL

    path(
        'audit-logs/',
        views.audit_log_list,
        name='audit_log_list'
    ),

]
