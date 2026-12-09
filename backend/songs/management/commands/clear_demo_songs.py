"""seed_demo-гоор үүсгэсэн хиймэл демо дуунуудыг устгана.

Жинхэнэ дуугаа импортолсны дараа ажиллуулна:

    python manage.py clear_demo_songs --dry-run   # эхлээд юу устахыг хар
    python manage.py clear_demo_songs             # дараа нь устга
"""
from pathlib import Path

from django.core.management.base import BaseCommand

from songs.models import Song


class Command(BaseCommand):
    help = "Демо дуунуудыг (songs/demo_*.wav) баазаас болон дискнээс устгана."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Юу устахыг харуулна, устгахгүй")
        parser.add_argument("--all", action="store_true", help="Демо гэлтгүй БҮХ дууг устгана (болгоомжтой!)")

    def handle(self, *args, **opts):
        qs = Song.objects.all() if opts["all"] else Song.objects.filter(audio_file__startswith="songs/demo_")
        if not qs.exists():
            self.stdout.write("Устгах дуу олдсонгүй.")
            return

        self.stdout.write(f"{qs.count()} дуу устгагдана:\n")
        removed_files = 0
        for song in qs:
            self.stdout.write(f"  {'·' if opts['dry_run'] else '✗'}  {song.artist} - {song.title}  ({song.audio_file.name})")
            if opts["dry_run"]:
                continue
            for field in (song.audio_file, song.cover):
                if not field:
                    continue
                path = Path(field.path)
                if path.is_file():
                    path.unlink()
                    removed_files += 1
            song.delete()

        self.stdout.write("")
        if opts["dry_run"]:
            self.stdout.write(self.style.WARNING("Туршилт (--dry-run): юу ч устгаагүй."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Устгалаа. Файл {removed_files} ширхэг. Үлдсэн дуу: {Song.objects.count()}"))
