"""Жинхэнэ дууны файлуудыг баазад импортлоно.

Хамгийн энгийн хэрэглээ: media/songs/incoming/ хавтсанд mp3 хийгээд

    python manage.py import_songs

Файлын нэрийг "Дуучин - Дууны нэр.mp3" гэж өгвөл дуучин/нэрийг автоматаар салгана.
Үгүй бол mp3-ийн дотоод шошго (ID3), эцэст нь файлын нэрийг дууны нэр болгоно.

Жишээ:
    python manage.py import_songs --difficulty easy --category mongol --popular
    python manage.py import_songs --dir "C:/Music/mongol" --dry-run
    python manage.py import_songs --csv songs.csv
"""
import csv
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from songs.models import Song

AUDIO_SUFFIXES = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".opus"}
DIFFICULTIES = [c[0] for c in Song.Difficulty.choices]
CATEGORIES = [c[0] for c in Song.Category.choices]


def read_tags(path: Path):
    """mp3-ийн дотоод шошгоноос (дуучин, нэр, үргэлжлэх хугацаа) уншина."""
    try:
        from mutagen import File as MutagenFile
    except ImportError:
        return None, None, None
    try:
        audio = MutagenFile(path, easy=True)
    except Exception:
        return None, None, None
    if audio is None:
        return None, None, None
    tags = audio.tags or {}
    first = lambda key: (tags.get(key) or [None])[0] or None  # noqa: E731
    duration = getattr(getattr(audio, "info", None), "length", None)
    return first("artist"), first("title"), duration


def split_filename(stem: str):
    """'Дуучин - Дууны нэр' хэлбэрийг салгана."""
    for sep in (" - ", " – ", " — ", "-"):
        if sep in stem:
            artist, _, title = stem.partition(sep)
            artist, title = artist.strip(), title.strip()
            if artist and title:
                return artist, title
    return None, stem.strip()


class Command(BaseCommand):
    help = "media/songs/incoming/ (эсвэл --dir) доторх дууны файлуудыг баазад нэмнэ."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=None, help="Дуу хайх хавтас (анхдагч: media/songs/incoming)")
        parser.add_argument("--csv", default=None, help="file,title,artist,difficulty,category,popular,clip_start баганатай CSV")
        parser.add_argument("--difficulty", default="easy", choices=DIFFICULTIES, help="Анхдагч хэцүүгийн зэрэг")
        parser.add_argument("--category", default="mongol", choices=CATEGORIES, help="Ангилал: монгол/гадаад/солонгос")
        parser.add_argument("--popular", action="store_true", help="'Алдартай' сан руу оруулах")
        parser.add_argument("--clip-start", type=int, default=None, help="Хэдэн секундээс эхлэх (анхдагч: 0 = эхнээс нь)")
        parser.add_argument("--clip-start-auto", action="store_true", help="Дууны 1/3 дээрээс эхлүүлэх (найрал алгасах)")
        parser.add_argument("--update", action="store_true", help="Давхардсан дууг алгасахын оронд шинэчлэх")
        parser.add_argument("--move", action="store_true", help="Хуулахын оронд зөөх (эх файлыг устгана)")
        parser.add_argument("--dry-run", action="store_true", help="Юу болохыг харуулна, баазад хадгалахгүй")

    def handle(self, *args, **opts):
        rows = self._collect(opts)
        if not rows:
            raise CommandError("Дууны файл олдсонгүй. Файлаа хавтсанд хийсэн эсэхээ шалгана уу.")

        dest_dir = Path(settings.MEDIA_ROOT) / "songs"
        dest_dir.mkdir(parents=True, exist_ok=True)
        added = updated = skipped = 0

        for row in rows:
            src = row["path"]
            existing = Song.objects.filter(title__iexact=row["title"], artist__iexact=row["artist"]).first()
            if existing and not opts["update"]:
                self.stdout.write(f"  ⏭  {row['artist']} - {row['title']}  (аль хэдийн байна, алгасав)")
                skipped += 1
                continue

            action = "шинэчилнэ" if existing else "нэмнэ"
            self.stdout.write(
                f"  {'✓' if not opts['dry_run'] else '·'}  {row['artist']} - {row['title']}"
                f"  [{row['category']}, {row['difficulty']}{', алдартай' if row['is_popular'] else ''},"
                f" {row['clip_start']}с-ээс]  {action}"
            )
            if opts["dry_run"]:
                continue

            dest = dest_dir / src.name
            n = 1
            while dest.exists() and dest.resolve() != src.resolve():
                dest = dest_dir / f"{src.stem}_{n}{src.suffix}"
                n += 1
            if dest.resolve() != src.resolve():
                (shutil.move if opts["move"] else shutil.copy2)(str(src), str(dest))

            song = existing or Song()
            song.title = row["title"]
            song.artist = row["artist"]
            song.difficulty = row["difficulty"]
            song.category = row["category"]
            song.is_popular = row["is_popular"]
            song.clip_start = row["clip_start"]
            song.audio_file.name = f"songs/{dest.name}"
            song.save()
            updated += bool(existing)
            added += not existing

        self.stdout.write("")
        if opts["dry_run"]:
            self.stdout.write(self.style.WARNING(f"Туршилт (--dry-run): {len(rows)} файл боловсруулагдах байсан. Баазад юу ч хадгалаагүй."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Дууслаа — шинээр {added}, шинэчилсэн {updated}, алгассан {skipped}. Нийт дуу: {Song.objects.count()}"))

    # --- дотоод туслахууд ---

    def _collect(self, opts):
        if opts["csv"]:
            return self._from_csv(Path(opts["csv"]), opts)
        folder = Path(opts["dir"]) if opts["dir"] else Path(settings.MEDIA_ROOT) / "songs" / "incoming"
        if not folder.is_dir():
            raise CommandError(f"Хавтас олдсонгүй: {folder}")
        self.stdout.write(f"Хавтас: {folder}\n")
        files = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_SUFFIXES)
        return [self._describe(p, opts) for p in files]

    def _from_csv(self, csv_path, opts):
        if not csv_path.is_file():
            raise CommandError(f"CSV олдсонгүй: {csv_path}")
        rows = []
        with csv_path.open(encoding="utf-8-sig", newline="") as fh:
            for line in csv.DictReader(fh):
                src = Path(line["file"])
                if not src.is_absolute():
                    src = csv_path.parent / src
                if not src.is_file():
                    self.stderr.write(self.style.WARNING(f"  ⚠  файл олдсонгүй, алгасав: {src}"))
                    continue
                row = self._describe(src, opts)
                if line.get("title"):
                    row["title"] = line["title"].strip()
                if line.get("artist"):
                    row["artist"] = line["artist"].strip()
                if line.get("difficulty"):
                    row["difficulty"] = line["difficulty"].strip().lower()
                if line.get("category"):
                    row["category"] = line["category"].strip().lower()
                if line.get("popular"):
                    row["is_popular"] = line["popular"].strip().lower() in ("1", "true", "yes", "тийм")
                if line.get("clip_start"):
                    row["clip_start"] = int(line["clip_start"])
                rows.append(row)
        return rows

    def _describe(self, path: Path, opts):
        tag_artist, tag_title, duration = read_tags(path)
        name_artist, name_title = split_filename(path.stem)
        artist = name_artist or tag_artist or "Тодорхойгүй"
        title = tag_title if (not name_artist and tag_title) else name_title
        if opts["clip_start"] is not None:
            clip_start = opts["clip_start"]
        elif opts["clip_start_auto"] and duration and duration > 40:
            clip_start = int(duration / 3)  # дунд орчим — ихэвчлэн найрал эхэлсэн байдаг
        else:
            clip_start = 0  # эхнээс нь
        return {
            "path": path,
            "title": title.strip(),
            "artist": artist.strip(),
            "difficulty": opts["difficulty"],
            "category": opts["category"],
            "is_popular": opts["popular"],
            "clip_start": clip_start,
        }
