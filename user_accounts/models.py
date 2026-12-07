
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    class Role(models.TextChoices):
        VOLUNTEER = 'VOLUNTEER', 'Volunteer'
        ORGANIZER = 'ORGANIZER', 'Organizer'
        ZONE_LEAD = 'ZONE_LEAD', 'Zone Lead'
        ADMIN = 'ADMIN', 'Administrator'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.VOLUNTEER
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
