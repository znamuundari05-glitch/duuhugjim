<<<<<<< HEAD
import random
import string
import uuid

from django.contrib.auth.models import User
from django.db import models

from songs.models import Song


def generate_room_code():
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


class Room(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "Хүлээж байна"
        PLAYING = "playing", "Тоглож байна"
        FINISHED = "finished", "Дууссан"

    code = models.CharField(max_length=6, unique=True, default=generate_room_code)
    host = models.ForeignKey(User, on_delete=models.CASCADE, related_name="hosted_rooms")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WAITING)
    total_rounds = models.PositiveIntegerField(default=5)
    round_seconds = models.PositiveIntegerField(default=30)
    current_round = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.code


class Player(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="players")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["room", "user"]

    def __str__(self):
        return f"{self.user.username} @ {self.room.code}"


class Round(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="rounds")
    number = models.PositiveIntegerField()
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["room", "number"]


class GameSession(models.Model):
    """Ганцаарчилсан тоглолт: нэг дуу, 5 оролдлого."""

    class Status(models.TextChoices):
        PLAYING = "playing", "Тоглож байна"
        WON = "won", "Таасан"
        LOST = "lost", "Тааж чадаагүй"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="sessions")
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    difficulty = models.CharField(max_length=12, choices=Song.Difficulty.choices)
    category = models.CharField(max_length=12, choices=Song.Category.choices, default=Song.Category.MONGOL)
    popular_only = models.BooleanField(default=False)
    from_start = models.BooleanField(default=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PLAYING)
    history = models.JSONField(default=list)  # [{"type": "skip"} | {"type": "guess", "text": "...", "correct": bool}]
    points = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    @property
    def attempts_used(self):
        return len(self.history)

    @property
    def clip_start(self):
        from .logic import INTRO_SKIP_SECONDS, LEVEL_START_SECONDS

        if self.difficulty in LEVEL_START_SECONDS:
            return LEVEL_START_SECONDS[self.difficulty]
        return INTRO_SKIP_SECONDS if self.from_start else self.song.clip_start


class Guess(models.Model):
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name="guesses")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="guesses")
    text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    points = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
=======
import uuid

from django.db import models


class Category(models.Model):
    name = models.CharField("Нэр", max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField("Тайлбар", blank=True)
    cover = models.ImageField("Зураг", upload_to="covers/", blank=True)

    class Meta:
        verbose_name = "Ангилал"
        verbose_name_plural = "Ангиллууд"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Song(models.Model):
    title = models.CharField("Дууны нэр", max_length=200)
    artist = models.CharField("Дуучин", max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="songs")
    audio = models.FileField("Аудио файл", upload_to="songs/")
    start_time = models.PositiveIntegerField("Эхлэх секунд", default=0)
    is_active = models.BooleanField("Идэвхтэй", default=True)

    class Meta:
        verbose_name = "Дуу"
        verbose_name_plural = "Дуунууд"
        ordering = ["artist", "title"]

    def __str__(self):
        return f"{self.artist} - {self.title}"


class GameSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    player_name = models.CharField("Тоглогч", max_length=50)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    score = models.PositiveIntegerField("Оноо", default=0)
    current_round = models.PositiveIntegerField(default=0)
    is_finished = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Тоглоом"
        verbose_name_plural = "Тоглоомууд"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.player_name} ({self.score})"


class GameRound(models.Model):
    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name="rounds")
    order = models.PositiveIntegerField()
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    option_ids = models.JSONField(default=list)
    started_at = models.DateTimeField(null=True, blank=True)
    answered_song = models.ForeignKey(
        Song, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    is_answered = models.BooleanField(default=False)
    is_correct = models.BooleanField(default=False)
    points = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        unique_together = [("session", "order")]
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
