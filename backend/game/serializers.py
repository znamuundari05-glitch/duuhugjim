from rest_framework import serializers

from .models import Player, Room


class PlayerSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Player
        fields = ["id", "username", "score"]


class RoomSerializer(serializers.ModelSerializer):
    host = serializers.CharField(source="host.username", read_only=True)
    players = PlayerSerializer(many=True, read_only=True)

    class Meta:
        model = Room
        fields = ["id", "code", "host", "status", "total_rounds", "round_seconds", "current_round", "players"]
        read_only_fields = ["code", "status", "current_round"]
