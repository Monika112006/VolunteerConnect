
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User
from core.models import Volunteer, Organizer


class VolunteerRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)
    name = forms.CharField(max_length=150, required=False)
    phone = forms.CharField(max_length=15, required=False)
    age = forms.IntegerField(required=False, min_value=1)
    city = forms.CharField(max_length=100, required=False)
    emergency_contact = forms.CharField(max_length=15, required=False)
    organisation_name = forms.CharField(max_length=200, required=False)
    designation = forms.CharField(max_length=100, required=False)

    role = forms.ChoiceField(
        choices=[
            (User.Role.VOLUNTEER, 'Volunteer'),
            (User.Role.ORGANIZER, 'Organizer'),
        ],
        widget=forms.RadioSelect,
        initial=User.Role.VOLUNTEER,
        required=True
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'role',
            'name',
            'phone',
            'age',
            'city',
            'emergency_contact',
            'organisation_name',
            'designation',
            'password1',
            'password2'
        ]

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')

        if role == User.Role.VOLUNTEER:
            required_fields = [
                'name', 'phone', 'age', 'city', 'emergency_contact'
            ]

        elif role == User.Role.ORGANIZER:
            required_fields = ['name', 'phone', 'city']

        else:
            required_fields = []

        for field in required_fields:
            if not cleaned_data.get(field):
                self.add_error(field, 'This field is required.')

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']
        user.first_name = self.cleaned_data['name']

        if commit:
            user.save()

            if user.role == User.Role.VOLUNTEER:
                Volunteer.objects.create(
                    user=user,
                    phone=self.cleaned_data['phone'],
                    age=self.cleaned_data['age'],
                    city=self.cleaned_data['city'],
                    emergency_contact=self.cleaned_data['emergency_contact']
                )

            elif user.role == User.Role.ORGANIZER:
                Organizer.objects.create(
                    user=user,
                    phone=self.cleaned_data['phone'],
                    city=self.cleaned_data['city'],
                    organisation_name=self.cleaned_data['organisation_name'],
                    designation=self.cleaned_data['designation']
                )

        return user
