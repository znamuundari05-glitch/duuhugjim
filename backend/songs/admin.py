from django.contrib import admin

from .models import Song


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ["title", "artist", "genre", "category", "difficulty", "is_popular", "audio_ok"]
    list_filter = ["category", "difficulty", "is_popular", "genre"]
    list_editable = ["category", "difficulty", "is_popular"]
    search_fields = ["title", "artist"]

    @admin.display(description="Аудио", boolean=True)
    def audio_ok(self, obj):
        """Тоглуулах эх сурвалж (URL эсвэл бодитоор байгаа файл) байгаа эсэх."""
        return obj.has_audio
