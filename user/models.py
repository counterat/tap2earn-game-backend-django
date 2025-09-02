from django.db import models

# Create your models here.
class User(models.Model):
    id = models.BigIntegerField(primary_key=True)
    name = models.CharField(max_length=255)
    username = models.CharField(max_length=255, blank=True)
    is_premium = models.BooleanField(default=False)
    photo_url = models.URLField(blank=True)
    
    invited_by = models.ForeignKey(
        'self',
        models.SET_NULL,
        'invited_users',
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_blocked = models.BooleanField(default=False)
    
    
