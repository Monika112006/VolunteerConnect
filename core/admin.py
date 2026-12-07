
from django.contrib import admin

from .models import (
    Volunteer,
    Event,
    Zone,
    Shift,
    Signup,
    Attendance,
    Announcement,
    AuditLog,
    ZoneAssignment,
)


@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'phone', 'created_at')
    search_fields = ('user__username', 'user__email')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'location', 'start_date', 'end_date', 'created_by')
    search_fields = ('title', 'location')
    list_filter = ('start_date',)


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'event')
    search_fields = ('name', 'event__title')


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'event', 'zone', 'start_time', 'end_time', 'capacity')
    search_fields = ('title', 'event__title', 'zone__name')


@admin.register(Signup)
class SignupAdmin(admin.ModelAdmin):
    list_display = ('id', 'volunteer', 'shift', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('volunteer__user__username', 'shift__title')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'signup', 'status', 'marked_by', 'marked_at')
    list_filter = ('status',)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'event', 'created_by', 'created_at')
    search_fields = ('title', 'event__title')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'actor', 'action', 'entity_type', 'entity_id', 'result', 'created_at')
    list_filter = ('action', 'result')
    search_fields = ('actor__username', 'entity_type', 'action')


@admin.register(ZoneAssignment)
class ZoneAssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'zone_lead', 'zone')
    search_fields = ('zone_lead__username', 'zone__name')
