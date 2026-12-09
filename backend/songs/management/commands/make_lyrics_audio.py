"""Дууны үгийг хиймэл хоолойгоор уншуулж mp3 болгоно ("Шинэ хоолой" горим).

Админаас (эсвэл shell-ээс) дууны `lyrics` талбарыг бөглөсний дараа ажиллуулна:

    python manage.py make_lyrics_audio                 # үг нь бөглөөтэй, уншлагагүй бүх дуу
    python manage.py make_lyrics_audio --all           # байгааг нь ч дахин үүсгэнэ
    python manage.py make_lyrics_audio --id 12 --id 15 # зөвхөн сонгосон дуу
    python manage.py make_lyrics_audio --voice female  # эмэгтэй хоолойгоор
    python manage.py make_lyrics_audio --dry-run       # юу үүсэхийг л харуулна

Интернэт шаардана (Microsoft Edge-ийн унших үйлчилгээ, түлхүүр хэрэггүй).
Нэг удаа үүсгэчихвэл сайт дээр файлаас нь тоглох тул дахин дуудахгүй.
"""
import asyncio
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from songs.models import Song

VOICES = {
    "male": "mn-MN-BataaNeural",
    "female": "mn-MN-YesuiNeural",
}
# Шүлэг шиг тодорхой сонсогдохын тулд жаахан удаан уншуулна
RATE = "-15%"


def read_duration(path: Path) -> float:
    try:
        from mutagen.mp3 import MP3

        return float(MP3(path).info.length)
    except Exception:
        return 0.0


class Command(BaseCommand):
    help = "Дууны үгийг хиймэл хоолойгоор уншуулж mp3 үүсгэнэ."

    def add_arguments(self, parser):
        parser.add_argument("--all", action="store_true", help="Уншлага нь байгаа дууг ч дахин үүсгэнэ")
        parser.add_argument("--id", type=int, action="append", help="Зөвхөн энэ id-тай дуу (олон удаа бичиж болно)")
        parser.add_argument("--voice", default="male", choices=sorted(VOICES), help="Хоолой: male / female")
        parser.add_argument("--rate", default=RATE, help="Унших хурд, жишээ нь -15%% эсвэл +0%%")
        parser.add_argument("--dry-run", action="store_true", help="Юу үүсэхийг харуулна, файл бичихгүй")

    def handle(self, *args, **opts):
        try:
            import edge_tts  # noqa: F401
        except ImportError as exc:
            raise CommandError("edge-tts суулгаагүй байна:  pip install edge-tts") from exc

        songs = Song.objects.exclude(lyrics="").order_by("id")
        if opts["id"]:
            songs = songs.filter(id__in=opts["id"])
        todo = [s for s in songs if opts["all"] or not s.has_lyrics_audio]

        if not todo:
            total = songs.count()
            if not total:
                self.stdout.write(
                    "Үг нь бөглөсөн дуу алга байна.\n"
                    "Админ > Songs > дуугаа нээгээд 'Lyrics' талбарт үгийг нь бичээд хадгална."
                )
            else:
                self.stdout.write(f"Бүх {total} дууны уншлага аль хэдийн үүссэн байна. (Дахин үүсгэх бол --all)")
            return

        voice = VOICES[opts["voice"]]
        self.stdout.write(f"Хоолой: {voice} | хурд: {opts['rate']} | {len(todo)} дуу\n")

        dest = Path(settings.MEDIA_ROOT) / "lyrics"
        dest.mkdir(parents=True, exist_ok=True)

        done = failed = 0
        for song in todo:
            text = "\n".join(song.lyrics_lines)
            mark = "·" if opts["dry_run"] else "✓"
            self.stdout.write(f"  {mark}  {song.artist} - {song.title}  ({len(text)} тэмдэгт)")
            if opts["dry_run"]:
                continue
            path = dest / f"song_{song.id}.mp3"
            try:
                asyncio.run(self._speak(text, voice, opts["rate"], path))
            except Exception as exc:  # сүлжээний алдаа г.м — нэг дуу бүтэхгүй бол бусдыг үргэлжлүүлнэ
                self.stderr.write(self.style.WARNING(f"      алдаа: {type(exc).__name__}: {exc}"))
                failed += 1
                continue
            song.lyrics_audio.name = f"lyrics/{path.name}"
            song.lyrics_duration = read_duration(path)
            song.save(update_fields=["lyrics_audio", "lyrics_duration"])
            self.stdout.write(f"      {song.lyrics_duration:.1f} сек")
            done += 1

        self.stdout.write("")
        if opts["dry_run"]:
            self.stdout.write(self.style.WARNING(f"Туршилт (--dry-run): {len(todo)} дуу уншигдах байсан."))
        else:
            msg = f"Дууслаа — {done} уншлага үүслээ."
            if failed:
                msg += f" {failed} дуу бүтсэнгүй."
            self.stdout.write(self.style.SUCCESS(msg))

    @staticmethod
    async def _speak(text, voice, rate, path):
        import edge_tts

        await edge_tts.Communicate(text, voice, rate=rate).save(str(path))
