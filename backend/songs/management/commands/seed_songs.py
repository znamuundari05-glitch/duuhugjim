"""Дууны сан хоосон бол fixture-ээс нэг удаа ачаална (Render дээр deploy бүрт ажиллана).

Бааз аль хэдийн дуутай бол юу ч хийхгүй — ингэснээр админаар хийсэн
гар засваруудыг deploy бүрт дарж бичихгүй.

Гар аргаар дахин ачаалах бол:  python manage.py seed_songs --force
"""
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

from songs.models import Song

FIXTURE = "songs.json"


class Command(BaseCommand):
    help = "Бааз хоосон бол songs.json-оос дууг ачаална."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Дуу байсан ч дарж ачаална")

    def handle(self, *args, **opts):
        path = Path(settings.BASE_DIR) / FIXTURE
        if not path.is_file():
            self.stdout.write(f"{FIXTURE} олдсонгүй — алгасав.")
            return

        count = Song.objects.count()
        if count and not opts["force"]:
            self.stdout.write(f"Баазад {count} дуу байна — алгасав. (Дарж ачаалах бол --force)")
            return

        call_command("loaddata", str(path), verbosity=0)
        self.stdout.write(self.style.SUCCESS(f"{FIXTURE} ачаалагдлаа. Нийт дуу: {Song.objects.count()}"))
