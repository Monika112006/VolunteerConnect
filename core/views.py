
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from .models import (
    Volunteer,
    Event,
    Zone,
    Shift,
    Signup,
    Attendance,
    ZoneAssignment,
    Announcement,
    AuditLog
)

from .forms import (
    EventForm,
    ShiftForm,
    SignupForm,
    AttendanceForm,
    AnnouncementForm
)

from .audit import log_action

@login_required
def volunteer_dashboard(request):
    if request.user.role != 'VOLUNTEER':
        return HttpResponseForbidden("Access denied.")

    volunteer = get_object_or_404(
        Volunteer,
        user=request.user
    )

    active_signups = Signup.objects.filter(
        volunteer=volunteer,
        status=Signup.Status.ACTIVE
    ).count()

    return render(
        request,
        'core/volunteer_dashboard.html',
        {
            'volunteer': volunteer,
            'active_signups': active_signups
        }
    )
# Dashboard Views

@login_required
def organizer_dashboard(request):
    if request.user.role != 'ORGANIZER':
        return HttpResponseForbidden("Access denied.")

    return render(
        request,
        'core/organizer_dashboard.html'
    )
@login_required
def zone_lead_dashboard(request):
    if request.user.role != 'ZONE_LEAD':
        return HttpResponseForbidden("Access denied.")

    return render(
        request,
        'core/zone_lead_dashboard.html'
    )


@login_required
def administrator_dashboard(request):
    if request.user.role != 'ADMIN':
        return HttpResponseForbidden("Access denied.")

    return render(
        request,
        'core/administrator_dashboard.html'
    )


# Event Management

@login_required
def event_list(request):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    events = Event.objects.all()

    return render(
        request,
        'core/event_list.html',
        {'events': events}
    )


@login_required
def event_create(request):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        form = EventForm(request.POST)

        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()

            log_action(
                actor=request.user,
                action='CREATE',
                entity=event,
                new_state={
                    'title': event.title,
                    'description': event.description,
                    'location': event.location,
                    'start_date': str(event.start_date),
                    'end_date': str(event.end_date)
                }
            )

            messages.success(request, 'Event created successfully.')
            return redirect('event_list')
    else:
        form = EventForm()

    return render(
        request,
        'core/event_form.html',
        {
            'form': form,
            'title': 'Create Event'
        }
    )


@login_required
def event_update(request, event_id):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':
        old_event = Event.objects.get(id=event_id)

        old_state = {
            'title': old_event.title,
            'description': old_event.description,
            'location': old_event.location,
            'start_date': str(old_event.start_date),
            'end_date': str(old_event.end_date)
        }

        form = EventForm(request.POST, instance=event)

        if form.is_valid():
            updated_event = form.save()

            new_state = {
                'title': updated_event.title,
                'description': updated_event.description,
                'location': updated_event.location,
                'start_date': str(updated_event.start_date),
                'end_date': str(updated_event.end_date)
            }

            log_action(
                actor=request.user,
                action='UPDATE',
                entity=updated_event,
                old_state=old_state,
                new_state=new_state
            )

            messages.success(
                request,
                'Event updated successfully.'
            )
            return redirect('event_list')

    else:
        form = EventForm(instance=event)

    return render(
        request,
        'core/event_form.html',
        {
            'form': form,
            'title': 'Update Event'
        }
    )


@login_required
def event_delete(request, event_id):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':
        old_state = {
            'title': event.title,
            'description': event.description,
            'location': event.location,
            'start_date': str(event.start_date),
            'end_date': str(event.end_date)
        }

        log_action(
            actor=request.user,
            action='DELETE',
            entity=event,
            old_state=old_state
        )

        event.delete()

        messages.success(
            request,
            'Event deleted successfully.'
        )
        return redirect('event_list')

    return render(
        request,
        'core/event_confirm_delete.html',
        {'event': event}
    )


# Shift Permission Helper

def can_manage_shift(user, shift=None):
    if user.role in ['ORGANIZER', 'ADMIN']:
        return True

    if user.role == 'ZONE_LEAD' and shift is not None:
        return ZoneAssignment.objects.filter(
            zone_lead=user,
            zone=shift.zone
        ).exists()

    return False


# Shift Management


@login_required
def shift_list(request):
    if request.user.role == 'ZONE_LEAD':
        assigned_zones = ZoneAssignment.objects.filter(
            zone_lead=request.user
        ).values_list('zone_id', flat=True)

        shifts = list(
            Shift.objects.filter(zone_id__in=assigned_zones)
        )

    elif request.user.role in ['VOLUNTEER', 'ORGANIZER', 'ADMIN']:
        shifts = list(Shift.objects.all())

    else:
        return HttpResponseForbidden("Access denied.")

    if request.user.role == 'VOLUNTEER':
        volunteer = get_object_or_404(
            Volunteer,
            user=request.user
        )

        active_signups = Signup.objects.filter(
            volunteer=volunteer,
            status=Signup.Status.ACTIVE
        )

        signup_by_shift = {
            signup.shift_id: signup
            for signup in active_signups
        }

        for shift in shifts:
            shift.my_signup = signup_by_shift.get(shift.id)

    return render(
        request,
        'core/shift_list.html',
        {'shifts': shifts}
    )


@login_required
def shift_create(request):
    if request.user.role not in ['ORGANIZER', 'ADMIN', 'ZONE_LEAD']:
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        form = ShiftForm(request.POST)

        if form.is_valid():
            shift = form.save(commit=False)

            if not can_manage_shift(request.user, shift):
                return HttpResponseForbidden("Access denied.")

            shift.save()

            log_action(
                actor=request.user,
                action='CREATE',
                entity=shift,
                new_state={
                    'event_id': shift.event_id,
                    'zone_id': shift.zone_id,
                    'title': shift.title,
                    'start_time': str(shift.start_time),
                    'end_time': str(shift.end_time),
                    'capacity': shift.capacity
                }
            )

            messages.success(request, 'Shift created successfully.')
            return redirect('shift_list')
    else:
        form = ShiftForm()

        if request.user.role == 'ZONE_LEAD':
            assigned_zones = ZoneAssignment.objects.filter(
                zone_lead=request.user
            ).values_list('zone_id', flat=True)

            form.fields['zone'].queryset = Zone.objects.filter(
                id__in=assigned_zones
            )

    return render(
        request,
        'core/shift_form.html',
        {
            'form': form,
            'title': 'Create Shift'
        }
    )


@login_required
def shift_update(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)

    if not can_manage_shift(request.user, shift):
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        old_state = {
            'event_id': shift.event_id,
            'zone_id': shift.zone_id,
            'title': shift.title,
            'start_time': str(shift.start_time),
            'end_time': str(shift.end_time),
            'capacity': shift.capacity
        }

        form = ShiftForm(request.POST, instance=shift)

        if form.is_valid():
            updated_shift = form.save(commit=False)

            if not can_manage_shift(request.user, updated_shift):
                return HttpResponseForbidden("Access denied.")

            updated_shift.save()

            new_state = {
                'event_id': updated_shift.event_id,
                'zone_id': updated_shift.zone_id,
                'title': updated_shift.title,
                'start_time': str(updated_shift.start_time),
                'end_time': str(updated_shift.end_time),
                'capacity': updated_shift.capacity
            }

            log_action(
                actor=request.user,
                action='UPDATE',
                entity=updated_shift,
                old_state=old_state,
                new_state=new_state
            )

            messages.success(request, 'Shift updated successfully.')
            return redirect('shift_list')

    else:
        form = ShiftForm(instance=shift)

        if request.user.role == 'ZONE_LEAD':
            assigned_zones = ZoneAssignment.objects.filter(
                zone_lead=request.user
            ).values_list('zone_id', flat=True)

            form.fields['zone'].queryset = Zone.objects.filter(
                id__in=assigned_zones
            )

    return render(
        request,
        'core/shift_form.html',
        {
            'form': form,
            'title': 'Update Shift'
        }
    )


@login_required
def shift_delete(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)

    if not can_manage_shift(request.user, shift):
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        old_state = {
            'event_id': shift.event_id,
            'zone_id': shift.zone_id,
            'title': shift.title,
            'start_time': str(shift.start_time),
            'end_time': str(shift.end_time),
            'capacity': shift.capacity
        }

        log_action(
            actor=request.user,
            action='DELETE',
            entity=shift,
            old_state=old_state
        )

        shift.delete()

        messages.success(request, 'Shift deleted successfully.')
        return redirect('shift_list')

    return render(
        request,
        'core/shift_confirm_delete.html',
        {'shift': shift}
    )


# Volunteer Signup

@login_required
def signup_create(request, shift_id):
    if request.user.role != 'VOLUNTEER':
        return HttpResponseForbidden("Access denied.")

    shift = get_object_or_404(Shift, id=shift_id)

    volunteer = get_object_or_404(
        Volunteer,
        user=request.user
    )

    existing_signup = Signup.objects.filter(
        volunteer=volunteer,
        shift=shift,
        status=Signup.Status.ACTIVE
    ).exists()

    if existing_signup:
        messages.warning(
            request,
            'You have already signed up for this shift.'
        )
        return redirect('shift_list')

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                locked_shift = Shift.objects.select_for_update().get(
                    id=shift_id
                )

                active_signups = Signup.objects.filter(
                    shift=locked_shift,
                    status=Signup.Status.ACTIVE
                ).count()

                if active_signups >= locked_shift.capacity:
                    messages.error(
                        request,
                        'Sorry, this shift is full.'
                    )
                    return redirect('shift_list')

                signup = form.save(commit=False)
                signup.volunteer = volunteer
                signup.shift = locked_shift
                signup.save()

                log_action(
                    actor=request.user,
                    action='CREATE',
                    entity=signup,
                    new_state={
                        'volunteer_id': signup.volunteer_id,
                        'shift_id': signup.shift_id,
                        'status': signup.status
                    }
                )

            messages.success(
                request,
                'You have successfully signed up for this shift.'
            )
            return redirect('shift_list')
    else:
        form = SignupForm()

    return render(
        request,
        'core/signup_confirm.html',
        {
            'form': form,
            'shift': shift
        }
    )


@login_required
def signup_withdraw(request, signup_id):
    if request.user.role != 'VOLUNTEER':
        return HttpResponseForbidden("Access denied.")

    if request.method != 'POST':
        return HttpResponseForbidden("Invalid request.")

    with transaction.atomic():
        signup = get_object_or_404(
            Signup.objects.select_for_update(),
            id=signup_id,
            volunteer__user=request.user,
            status=Signup.Status.ACTIVE
        )

        old_state = {
            'volunteer_id': signup.volunteer_id,
            'shift_id': signup.shift_id,
            'status': signup.status
        }

        signup.status = Signup.Status.WITHDRAWN
        signup.save()

        log_action(
            actor=request.user,
            action='UPDATE',
            entity=signup,
            old_state=old_state,
            new_state={
                'volunteer_id': signup.volunteer_id,
                'shift_id': signup.shift_id,
                'status': signup.status
            }
        )

    messages.success(
        request,
        'You have successfully withdrawn from this shift.'
    )

    return redirect('shift_list')


# Attendance Management

@login_required
def attendance_mark(request, signup_id):
    signup = get_object_or_404(Signup, id=signup_id)

    if request.user.role not in ['ORGANIZER', 'ADMIN', 'ZONE_LEAD']:
        return HttpResponseForbidden("Access denied.")

    if request.user.role == 'ZONE_LEAD':
        assigned = ZoneAssignment.objects.filter(
            zone_lead=request.user,
            zone=signup.shift.zone
        ).exists()

        if not assigned:
            return HttpResponseForbidden("Access denied.")

    attendance = Attendance.objects.filter(
        signup=signup
    ).first()

    if request.method == 'POST':
        form = AttendanceForm(
            request.POST,
            instance=attendance
        )

        if form.is_valid():

            if attendance is None:
                action = 'CREATE'
                old_state = None
            else:
                action = 'UPDATE'
                old_state = {
                    'signup_id': attendance.signup_id,
                    'status': attendance.status,
                    'marked_by_id': attendance.marked_by_id
                }

            attendance_record = form.save(commit=False)
            attendance_record.signup = signup
            attendance_record.marked_by = request.user
            attendance_record.save()

            new_state = {
                'signup_id': attendance_record.signup_id,
                'status': attendance_record.status,
                'marked_by_id': attendance_record.marked_by_id
            }

            log_action(
                actor=request.user,
                action=action,
                entity=attendance_record,
                old_state=old_state,
                new_state=new_state
            )

            messages.success(
                request,
                'Attendance saved successfully.'
            )
            return redirect('shift_list')
    else:
        form = AttendanceForm(instance=attendance)

    return render(
        request,
        'core/attendance_form.html',
        {
            'form': form,
            'signup': signup
        }
    )


@login_required
def attendance_roster(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)

    if request.user.role not in ['ORGANIZER', 'ADMIN', 'ZONE_LEAD']:
        return HttpResponseForbidden("Access denied.")

    if request.user.role == 'ZONE_LEAD':
        assigned = ZoneAssignment.objects.filter(
            zone_lead=request.user,
            zone=shift.zone
        ).exists()

        if not assigned:
            return HttpResponseForbidden("Access denied.")

    signups = Signup.objects.filter(
        shift=shift,
        status=Signup.Status.ACTIVE
    ).select_related(
        'volunteer__user',
        'shift',
        'attendance'
    )

    return render(
        request,
        'core/attendance_roster.html',
        {
            'shift': shift,
            'signups': signups
        }
    )


@login_required
def volunteer_attendance(request):
    if request.user.role != 'VOLUNTEER':
        return HttpResponseForbidden("Access denied.")

    volunteer = get_object_or_404(
        Volunteer,
        user=request.user
    )

    signups = Signup.objects.filter(
        volunteer=volunteer
    ).select_related(
        'shift__event',
        'shift__zone',
        'attendance'
    )

    return render(
        request,
        'core/volunteer_attendance.html',
        {'signups': signups}
    )


# Announcement Management

@login_required
def announcement_list(request):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    announcements = Announcement.objects.select_related(
        'event',
        'created_by'
    ).all()

    return render(
        request,
        'core/announcement_list.html',
        {'announcements': announcements}
    )


@login_required
def announcement_create(request):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        form = AnnouncementForm(request.POST)

        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()

            log_action(
                actor=request.user,
                action='CREATE',
                entity=announcement,
                new_state={
                    'event_id': announcement.event_id,
                    'title': announcement.title,
                    'message': announcement.message
                }
            )

            messages.success(
                request,
                'Announcement created successfully.'
            )
            return redirect('announcement_list')
    else:
        form = AnnouncementForm()

    return render(
        request,
        'core/announcement_form.html',
        {
            'form': form,
            'title': 'Create Announcement'
        }
    )


@login_required
def announcement_update(request, announcement_id):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    announcement = get_object_or_404(
        Announcement,
        id=announcement_id
    )

    if request.method == 'POST':
        old_state = {
            'event_id': announcement.event_id,
            'title': announcement.title,
            'message': announcement.message
        }

        form = AnnouncementForm(
            request.POST,
            instance=announcement
        )

        if form.is_valid():
            updated_announcement = form.save()

            new_state = {
                'event_id': updated_announcement.event_id,
                'title': updated_announcement.title,
                'message': updated_announcement.message
            }

            log_action(
                actor=request.user,
                action='UPDATE',
                entity=updated_announcement,
                old_state=old_state,
                new_state=new_state
            )

            messages.success(
                request,
                'Announcement updated successfully.'
            )
            return redirect('announcement_list')
    else:
        form = AnnouncementForm(instance=announcement)

    return render(
        request,
        'core/announcement_form.html',
        {
            'form': form,
            'title': 'Update Announcement'
        }
    )


@login_required
def announcement_delete(request, announcement_id):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden("Access denied.")

    announcement = get_object_or_404(
        Announcement,
        id=announcement_id
    )

    if request.method == 'POST':
        old_state = {
            'event_id': announcement.event_id,
            'title': announcement.title,
            'message': announcement.message
        }

        log_action(
            actor=request.user,
            action='DELETE',
            entity=announcement,
            old_state=old_state
        )

        announcement.delete()

        messages.success(
            request,
            'Announcement deleted successfully.'
        )
        return redirect('announcement_list')

    return render(
        request,
        'core/announcement_confirm_delete.html',
        {'announcement': announcement}
    )


# Audit Log Management

@login_required
def audit_log_list(request):
    if request.user.role not in ['ORGANIZER', 'ADMIN']:
        return HttpResponseForbidden(
            "You are not allowed to access audit logs."
        )

    audit_logs = AuditLog.objects.select_related(
        'actor'
    ).order_by('-created_at')

    return render(
        request,
        'core/audit_log_list.html',
        {'audit_logs': audit_logs}
    )
