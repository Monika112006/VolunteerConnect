
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.urls import reverse

from .forms import VolunteerRegistrationForm
from .models import User


def register(request):
    if request.method == 'POST':
        form = VolunteerRegistrationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your volunteer account has been created successfully.'
            )

            return redirect('login')

    else:
        form = VolunteerRegistrationForm()

    return render(
        request,
        'user_accounts/register.html',
        {'form': form}
    )


class RoleBasedLoginView(LoginView):

    template_name = 'user_accounts/login.html'

    def get_success_url(self):
        role = self.request.user.role

        dashboard_urls = {
            User.Role.VOLUNTEER: 'volunteer_dashboard',
            User.Role.ORGANIZER: 'organizer_dashboard',
            User.Role.ZONE_LEAD: 'zone_lead_dashboard',
            User.Role.ADMIN: 'administrator_dashboard',
        }

        url_name = dashboard_urls.get(role, 'login')

        return reverse(url_name)
