from django.db import models
from user.models import User
# Create your models here.

class Squad(models.Model):
    id = models.BigIntegerField(primary_key=True)
    founder = models.ForeignKey(
        User,
        models.CASCADE,
        "founded_squads"
    )

    title = models.CharField(max_length=255) 
    link_to_squad = models.URLField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
class UserSquad(models.Model):
    id = models.BigIntegerField(primary_key=True)

    user = models.ForeignKey(
        User,
        models.CASCADE,
        "user_squad"
    )
    squad = models.ForeignKey(
        Squad,
        models.CASCADE,
        "user_squads"
    )