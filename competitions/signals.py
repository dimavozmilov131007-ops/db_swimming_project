from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import UserRole, UserProfile


@receiver(post_save, sender=get_user_model())
def assign_organizer_role_to_superuser(sender, instance, created, **kwargs):
    """Выдача статуса "Организатор" при создании суперпользователя"""
    if instance.is_superuser:
        UserProfile.objects.update_or_create(
            user=instance,
            defaults={"role": UserRole.ORGANIZER},
        )
