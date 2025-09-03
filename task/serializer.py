from rest_framework import serializers, viewsets

from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["task_id", 
        "user_id", "id", "is_completed",
        "name"
        "reward"
        "is_permanent"
        "photo_url"
        "created_at",
        'link']  
    
