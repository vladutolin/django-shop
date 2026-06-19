from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import Cart


@shared_task
def delete_expired_carts():
    threshold = timezone.now() - timedelta(days=7)

    Cart.objects.filter(
        updated_at__lt=threshold,
        user__isnull=True
    ).delete()