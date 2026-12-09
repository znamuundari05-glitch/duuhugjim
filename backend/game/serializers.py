from rest_framework import serializers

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
