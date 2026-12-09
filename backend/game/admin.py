from django.contrib import admin

<<<<<<< HEAD
from .models import Guess, Player, Room, Round

admin.site.register(Room)
admin.site.register(Player)
admin.site.register(Round)
admin.site.register(Guess)
=======
from .models import Category, GameRound, GameSession, Song


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ["title", "artist", "category", "start_time", "is_active"]
    list_filter = ["category", "is_active"]
    search_fields = ["title", "artist"]


class GameRoundInline(admin.TabularInline):
    model = GameRound
    extra = 0
    readonly_fields = ["order", "song", "answered_song", "is_correct", "points"]


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ["player_name", "category", "score", "is_finished", "created_at"]
    inlines = [GameRoundInline]
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
