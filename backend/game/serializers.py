from rest_framework import serializers

<<<<<<< HEAD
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
=======
from .models import Category, GameSession


class CategorySerializer(serializers.ModelSerializer):
    song_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "cover", "song_count"]


class StartGameSerializer(serializers.Serializer):
    player_name = serializers.CharField(max_length=50)
    category = serializers.SlugField(required=False, allow_blank=True)


class AnswerSerializer(serializers.Serializer):
    # null = хугацаа дуусч хариулаагүй
    option_id = serializers.IntegerField(required=False, allow_null=True)


class LeaderboardSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source="category.name", default=None)

    class Meta:
        model = GameSession
        fields = ["id", "player_name", "category", "score", "created_at"]
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
