from django.db import models


class Song(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "easy", "Амархан"
        MEDIUM = "medium", "Дундаж"
        HARD = "hard", "Хэцүү"
        EXPERT = "expert", "Мэргэжилтэн"
        IMPOSSIBLE = "impossible", "Боломжгүй"

    class Category(models.TextChoices):
        MONGOL = "mongol", "Монгол"
        FOREIGN = "foreign", "Гадаад"
        KOREAN = "korean", "Солонгос"

    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200)
    genre = models.CharField(max_length=100, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    audio_file = models.FileField(upload_to="songs/")
    cover = models.ImageField(upload_to="covers/", blank=True, null=True)
    clip_start = models.PositiveIntegerField(default=0, help_text="'Эхнээс нь' унтраалттай үед хэдэн секундээс эхлэх")
    difficulty = models.CharField(max_length=12, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    category = models.CharField(
        max_length=12, choices=Category.choices, default=Category.MONGOL, help_text="Монгол / Гадаад / Солонгос"
    )
    is_popular = models.BooleanField(default=False, help_text="'Алдартай' сан руу орох эсэх")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.artist} - {self.title}"
