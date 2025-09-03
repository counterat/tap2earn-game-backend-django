from django.db import models

from user.models import User

# Create your models here.
class Task(models.Model):
    id = models.BigIntegerField(primary_key=True)
    name = models.CharField(max_length=255) 
    reward = models.IntegerField()
    link = models.URLField(blank=True)
    is_permanent = models.BooleanField(default=False)
    photo_url = models.URLField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
class UserTask(models.Model):
    id = models.BigIntegerField(primary_key=True)

    user = models.ForeignKey(
        User,
        models.CASCADE,
        "user_tasks"
    )
    task = models.ForeignKey(
        Task,
        models.CASCADE,
        "user_tasks"
    )