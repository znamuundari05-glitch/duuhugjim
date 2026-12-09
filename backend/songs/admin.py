from django.contrib import admin

from .models import Song


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ["title", "artist", "genre", "category", "difficulty", "is_popular", "audio_ok", "lyrics_ok"]
    list_filter = ["category", "difficulty", "is_popular", "genre"]
    list_editable = ["category", "difficulty", "is_popular"]
    search_fields = ["title", "artist"]

    @admin.display(description="Аудио", boolean=True)
    def audio_ok(self, obj):
        """Тоглуулах эх сурвалж (URL эсвэл бодитоор байгаа файл) байгаа эсэх."""
        return obj.has_audio

    @admin.display(description="Үг уншсан", boolean=True)
    def lyrics_ok(self, obj):
        """'Шинэ хоолой' горимд бэлэн эсэх (үг бичигдсэн + уншлага үүссэн)."""
        return bool(obj.lyrics) and obj.has_lyrics_audio
