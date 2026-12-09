from rest_framework import serializers

from .models import Song


class SongSerializer(serializers.ModelSerializer):
    class Meta:
        model = Song
        fields = ["id", "title", "artist", "genre", "year", "audio_file", "cover", "clip_start", "difficulty", "category", "is_popular"]
