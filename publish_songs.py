"""Баазад байгаа дуунуудын mp3-г repo-д нэмж, songs.json-г шинэчилнэ.

Амьд сайт (Render) руу дуу гаргах алхмыг нэг тушаал болгоно.

    python publish_songs.py --dry-run             # юу нэмэгдэхийг харна
    python publish_songs.py --limit 10            # 10 дуу нэмж commit хийнэ
    python publish_songs.py --limit 10 --push     # commit хийгээд push хүртэл
    python publish_songs.py --category korean     # зөвхөн солонгос дуу
    python publish_songs.py --newest --limit 7    # хамгийн сүүлд нэмсэн 7 дуу
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"


def git(*args, check=True):
    # encoding=utf-8 — кирилл нэртэй файлыг Windows-ийн cp1252-оор уншихад алдаа гардаг
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)} амжилтгүй:\n{r.stderr}")
    return (r.stdout or '').strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="Энэ удаад хэдэн дуу нэмэх")
    ap.add_argument("--category", default=None, help="Зөвхөн энэ ангиллын дуу: mongol / foreign / korean")
    ap.add_argument("--newest", action="store_true", help="Хуучнаас нь биш, сүүлд нэмсэн дуунаас нь эхлэх")
    ap.add_argument("--push", action="store_true", help="commit хийгээд GitHub руу push хийнэ")
    ap.add_argument("--dry-run", action="store_true", help="Юу ч өөрчлөхгүй, зөвхөн харуулна")
    opts = ap.parse_args()

    sys.path.insert(0, str(BACKEND))
    os.chdir(BACKEND)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django

    django.setup()
    from django.core.management import call_command
    from songs.models import Song

    # core.quotepath=false — кирилл нэртэй файлыг git эскейп хийхгүй, жинхэнэ нэрээр нь өгнө
    tracked = set(
        git("-c", "core.quotepath=false", "ls-files", "backend/media/songs", "backend/media/lyrics").splitlines()
    )
    songs = Song.objects.order_by("-id" if opts.newest else "id")
    if opts.category:
        songs = songs.filter(category=opts.category)
    pending = []
    for s in songs:
        if not s.audio_file:
            continue
        p = Path(s.audio_file.path)
        rel = f"backend/media/songs/{p.name}"
        if p.is_file() and rel not in tracked:
            pending.append((s, rel, p.stat().st_size))

    # "Шинэ хоолой" горимын уншлагууд — дууны файлаас тусдаа, хэмжээ нь бага
    lyrics_pending = []
    for s in Song.objects.exclude(lyrics_audio="").order_by("id"):
        p = Path(s.lyrics_audio.path)
        rel = f"backend/media/lyrics/{p.name}"
        if p.is_file() and rel not in tracked:
            lyrics_pending.append(rel)

    if not pending and not lyrics_pending:
        where = f" ({opts.category} ангилалд)" if opts.category else ""
        print(f"Нэмэх шинэ дуу алга{where} — бүгд аль хэдийн repo-д байна.")
        return

    batch = pending[: opts.limit] if opts.limit else pending
    mb = sum(sz for _, _, sz in batch) / 1048576
    print(f"Нэмэгдэх: {len(batch)} дуу ({mb:.0f} MB) | үлдэх: {len(pending) - len(batch)}\n")
    for s, rel, sz in batch:
        print(f"  {s.category:7} {s.difficulty:11} {sz/1048576:5.1f} MB  {s.artist} - {s.title}")
    if lyrics_pending:
        print(f"\n  + {len(lyrics_pending)} уншлага (Шинэ хоолой)")

    if opts.dry_run:
        print("\nТуршилт (--dry-run): юу ч өөрчлөөгүй.")
        return

    to_add = [rel for _, rel, _ in batch] + lyrics_pending
    if to_add:
        git("add", "-f", "--", *to_add)
    with (BACKEND / "songs.json").open("w", encoding="utf-8") as fh:
        call_command("dumpdata", "songs.Song", indent=2, stdout=fh)
    git("add", "backend/songs.json")

    cats = sorted({s.category for s, _, _ in batch})
    if batch:
        message = f"Дуу нэмэв: {len(batch)} ({', '.join(cats)})"
    else:
        message = f"Уншлага нэмэв: {len(lyrics_pending)} (Шинэ хоолой)"
    git("commit", "-m", message)
    print(f"\ncommit хийгдлээ — {len(batch)} дуу, {len(lyrics_pending)} уншлага.")

    if opts.push:
        print("push хийж байна...")
        git("push", "origin", "main")
        print("push дууслаа. Render 3-5 минутын дотор шинэчилнэ.")
    else:
        print("Push хийхэд:  git push origin main")


if __name__ == "__main__":
    main()
