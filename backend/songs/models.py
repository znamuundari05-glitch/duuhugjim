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
    # Дуу нь локал файл ЭСВЭЛ гадаад URL-аар байж болно.
    # Render дээр диск цэвэрлэгддэг тул audio_url (жишээ нь GitHub Release)
    # ашиглавал файлыг repo-д оруулах шаардлагагүй.
    audio_file = models.FileField(upload_to="songs/", blank=True)
    audio_url = models.URLField(
        max_length=500, blank=True, help_text="Гадаад шууд холбоос (.mp3). Бөглөвөл локал файлын оронд үүнийг ашиглана."
    )
    cover = models.ImageField(upload_to="covers/", blank=True, null=True)
    clip_start = models.PositiveIntegerField(default=0, help_text="'Эхнээс нь' унтраалттай үед хэдэн секундээс эхлэх")
    difficulty = models.CharField(max_length=12, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    category = models.CharField(
        max_length=12, choices=Category.choices, default=Category.MONGOL, help_text="Монгол / Гадаад / Солонгос"
    )
    is_popular = models.BooleanField(default=False, help_text="'Алдартай' сан руу орох эсэх")
    # "Шинэ хоолой" горим: дууны үгийг хиймэл хоолойгоор уншуулж таалгана.
    # lyrics-ийг энд бөглөөд `python manage.py make_lyrics_audio` ажиллуулахад
    # уншлагын файл болон түүний үргэлжлэх хугацаа автоматаар бөглөгдөнө.
    lyrics = models.TextField(
        blank=True, help_text="Дууны үг (мөр бүр тусдаа). Бөглөвөл 'Шинэ хоолой' горимд орно."
    )
    lyrics_audio = models.FileField(upload_to="lyrics/", blank=True, help_text="make_lyrics_audio үүсгэнэ")
    lyrics_duration = models.FloatField(default=0, help_text="Уншлагын урт (секунд)")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.artist} - {self.title}"

    @property
    def lyrics_lines(self):
        """Үгийн хоосон биш мөрүүд."""
        return [ln.strip() for ln in self.lyrics.splitlines() if ln.strip()]

    @property
    def has_lyrics_audio(self):
        """'Шинэ хоолой' горимд тоглуулах боломжтой эсэх."""
        return bool(self.lyrics_audio) and self.lyrics_audio.storage.exists(self.lyrics_audio.name)

    @property
    def has_audio(self):
        """Тоглуулах боломжтой эх сурвалж (URL эсвэл бодитоор байгаа файл) байгаа эсэх."""
        if self.audio_url:
            return True
        return bool(self.audio_file) and self.audio_file.storage.exists(self.audio_file.name)
