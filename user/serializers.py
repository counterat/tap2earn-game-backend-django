from rest_framework import serializers, viewsets

from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = "__all__"   
    
class PublicUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id", 
            "name",
            "username",
            "photo_url",
            "income"
        )