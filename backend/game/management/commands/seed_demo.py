"""Туршилтын демо дуунууд үүсгэнэ (жинхэнэ mp3 оруулахаас өмнө тоглоомыг шалгахад).

    python manage.py seed_demo
"""
import io
import math
import random
import struct
import wave

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from songs.models import Song

SAMPLE_RATE = 8000
DEMO_SONGS = [
    ("Талын салхи", "Демо хамтлаг", "easy", True),
    ("Хөх тэнгэр", "Туршилт дуучин", "easy", True),
    ("Аавын нутаг", "Демо хамтлаг", "easy", False),
    ("Шөнийн хот", "Сорил", "medium", True),
    ("Хаврын бороо", "Туршилт дуучин", "medium", False),
    ("Мөрөөдөл", "Сорил", "medium", False),
    ("Алтан намар", "Хуурын чуулга", "hard", True),
    ("Уулын цуурай", "Хуурын чуулга", "hard", False),
    ("Хязгааргүй", "Сорил", "expert", False),
    ("Нүүдэлчин", "Демо хамтлаг", "expert", False),
    ("Мартагдсан ая", "Нууцлаг", "impossible", False),
    ("Сүүлчийн од", "Нууцлаг", "impossible", False),
]

# Пентатоник гамын давтамжууд (Hz)
SCALE = [262, 294, 330, 392, 440, 523, 587, 659]


def make_melody(seed: int, seconds: int = 30) -> bytes:
    rng = random.Random(seed)
    notes = [rng.choice(SCALE) for _ in range(8)]  # дуу бүр өөрийн давтагдах аятай
    note_len = rng.choice([0.25, 0.3, 0.4])
    frames = bytearray()
    total = int(seconds / note_len)
    for i in range(total):
        freq = notes[i % len(notes)]
        n = int(SAMPLE_RATE * note_len)
        for t in range(n):
            env = min(1.0, t / 200) * min(1.0, (n - t) / 400)
            v = math.sin(2 * math.pi * freq * t / SAMPLE_RATE) + 0.3 * math.sin(2 * math.pi * freq * 2 * t / SAMPLE_RATE)
            frames += struct.pack("<h", int(9000 * env * v))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(frames))
    return buf.getvalue()


class Command(BaseCommand):
    help = "Туршилтын демо дуунууд үүсгэнэ"

    def handle(self, *args, **options):
        created = 0
        for i, (title, artist, difficulty, popular) in enumerate(DEMO_SONGS):
            if Song.objects.filter(title=title, artist=artist).exists():
                continue
            song = Song(title=title, artist=artist, difficulty=difficulty, is_popular=popular,
                        genre="Демо", year=2000 + i, clip_start=5)
            song.audio_file.save(f"demo_{i + 1}.wav", ContentFile(make_melody(i)), save=False)
            song.save()
            created += 1
        self.stdout.write(self.style.SUCCESS(f"Demo songs added: {created}"))
