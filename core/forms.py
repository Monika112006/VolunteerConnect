
from django import forms

from .models import (
    Event,
    Shift,
    Signup,
    Attendance,
    Announcement
)


class EventForm(forms.ModelForm):

    class Meta:
        model = Event
        fields = [
            'title',
            'description',
            'location',
            'start_date',
            'end_date',
        ]

        widgets = {
            'start_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and end_date <= start_date:
            raise forms.ValidationError(
                'Event end date must be after the start date.'
            )

        return cleaned_data


class ShiftForm(forms.ModelForm):

    class Meta:
        model = Shift
        fields = [
            'event',
            'zone',
            'title',
            'start_time',
            'end_time',
            'capacity',
        ]

        widgets = {
            'start_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        event = cleaned_data.get('event')
        zone = cleaned_data.get('zone')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        capacity = cleaned_data.get('capacity')

        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError(
                'Shift end time must be after the start time.'
            )

        if event and zone and zone.event_id != event.id:
            raise forms.ValidationError(
                'Selected zone must belong to the selected event.'
            )

        if capacity is not None and capacity <= 0:
            raise forms.ValidationError(
                'Shift capacity must be greater than zero.'
            )

        return cleaned_data


class SignupForm(forms.ModelForm):

    class Meta:
        model = Signup
        fields = []


class AttendanceForm(forms.ModelForm):

    class Meta:
        model = Attendance
        fields = ['status']


class AnnouncementForm(forms.ModelForm):

    class Meta:
        model = Announcement
        fields = [
            'event',
            'title',
            'message',
        ]
