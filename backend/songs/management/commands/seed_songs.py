"""songs.json доторх дуунуудыг баазад ачаална (Render дээр deploy бүрт ажиллана).

- Бааз хоосон бол: бүх дууг fixture-ээс шууд ачаална.
- Бааз дуутай бол: зөвхөн БАЙХГҮЙ дууг нэмнэ. Аль хэдийн байгаа дууг
  хөндөхгүй тул админаар хийсэн гар засварууд хэвээр үлдэнэ.

Гар аргаар бүгдийг дарж ачаалах бол:  python manage.py seed_songs --force
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

from songs.models import Song

FIXTURE = "songs.json"
# Fixture доторх талбараас баазад шууд хуулж болохгүй/хэрэггүйг нь хасна
SKIP_FIELDS = {"created_at"}


class Command(BaseCommand):
    help = "songs.json-оос дууг ачаална. Байгаа дууг хөндөхгүй, шинийг нь нэмнэ."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Бүх дууг дарж ачаална (засваруудыг устгана)")
        parser.add_argument("--dry-run", action="store_true", help="Юу нэмэгдэхийг харуулна, хадгалахгүй")

    def handle(self, *args, **opts):
        path = Path(settings.BASE_DIR) / FIXTURE
        if not path.is_file():
            self.stdout.write(f"{FIXTURE} олдсонгүй — алгасав.")
            return

        count = Song.objects.count()

        # Хоосон бааз, эсвэл --force: fixture-ийг бүтнээр нь ачаална
        if opts["force"] or not count:
            if opts["dry_run"]:
                self.stdout.write("Туршилт: бүх fixture ачаалагдах байсан.")
                return
            call_command("loaddata", str(path), verbosity=0)
            self.stdout.write(self.style.SUCCESS(f"{FIXTURE} ачаалагдлаа. Нийт дуу: {Song.objects.count()}"))
            return

        # Дуутай бааз: зөвхөн шинэ дууг нэмнэ
        records = json.loads(path.read_text(encoding="utf-8"))
        existing = {
            (a.strip().casefold(), t.strip().casefold())
            for a, t in Song.objects.values_list("artist", "title")
        }

        by_key = {
            (s.artist.strip().casefold(), s.title.strip().casefold()): s
            for s in Song.objects.all()
        }

        added = filled = 0
        for rec in records:
            if rec.get("model") != "songs.song":
                continue
            fields = rec.get("fields", {})
            key = (fields.get("artist", "").strip().casefold(), fields.get("title", "").strip().casefold())
            if key in existing:
                # Байгаа дуунд ЗӨВХӨН хоосон талбарыг нөхнө (засварыг дарж бичихгүй).
                # "Шинэ хоолой"-н үг нь байгаа дуун дээр нэмэгддэг тул энэ хэрэгтэй.
                filled += self._fill_blanks(by_key.get(key), fields, opts["dry_run"])
                continue
            existing.add(key)
            added += 1
            self.stdout.write(
                f"  + {fields.get('artist')} - {fields.get('title')}"
                f"  [{fields.get('category')}, {fields.get('difficulty')}]"
            )
            if not opts["dry_run"]:
                # pk-г дамжуулахгүй — амьд баазын дугаартай мөргөлдөхөөс сэргийлнэ
                Song.objects.create(**{k: v for k, v in fields.items() if k not in SKIP_FIELDS})

        if filled:
            self.stdout.write(f"  ~ {filled} дууны хоосон талбар нөхөгдлөө (үг г.м)")

        if not added and not filled:
            self.stdout.write(f"Баазад {count} дуу байна — нэмэх шинэ зүйл алга.")
        elif opts["dry_run"]:
            self.stdout.write(self.style.WARNING(f"Туршилт (--dry-run): {added} дуу нэмэгдэх байсан."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Шинээр {added} дуу нэмэгдлээ. Нийт дуу: {Song.objects.count()}"))

    # Байгаа дуун дээр нөхөж болох талбарууд: хоосон байвал л бичнэ
    FILLABLE = ("lyrics", "lyrics_audio", "lyrics_duration")

    def _fill_blanks(self, song, fields, dry_run=False):
        """Байгаа дууны хоосон талбарыг fixture-ээс нөхнө. Нөхсөн бол 1 буцаана."""
        if song is None:
            return 0
        changed = []
        for name in self.FILLABLE:
            new = fields.get(name)
            if not new:
                continue
            if not getattr(song, name, None):
                setattr(song, name, new)
                changed.append(name)
        if not changed:
            return 0
        if not dry_run:
            song.save(update_fields=changed)
        return 1
