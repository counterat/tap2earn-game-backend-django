from rest_framework import serializers

from .models import UserSquad, Squad

class UserSquadSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model: UserSquad
        fields = [
            "id",
            "user_id",
            "squad_id"
        ]
        

class SquadSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model: Squad
        fields = [
            "id",
            "founder_id",
            "title",
            "link_to_squad",
            "created_at"
            "coins"
        ]
    