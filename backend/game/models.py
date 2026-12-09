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
