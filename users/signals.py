from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, Profile
from .thread_locals import get_current_request
from django.db import IntegrityError

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        request = get_current_request()
        # Skip profile creation if coming from Django Admin
        if request and request.path.startswith('/admin/'):
            return

        try:
            if not Profile.objects.filter(user=instance).exists():
                Profile.objects.create(user=instance)
        except IntegrityError:
            pass
    else:
        try:
            instance.profile.save()
        except Profile.DoesNotExist:
            pass
