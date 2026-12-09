"""Дууны файлуудыг GitHub Release рүү байршуулж, Song.audio_url-ийг бөглөнө.

Ингэснээр 263 MB mp3-г git repo-д оруулахгүйгээр Render дээр тоглоом ажиллана
(Render-ийн диск restart бүрт цэвэрлэгддэг).

Бэлтгэл — GitHub token үүсгэнэ (Settings > Developer settings >
Personal access tokens > Fine-grained, тухайн repo-д "Contents: Read and write"):

    export GITHUB_TOKEN=ghp_xxx        # Windows PowerShell: $env:GITHUB_TOKEN="ghp_xxx"

Ажиллуулах:

    python manage.py upload_to_release --repo znamuundari05-glitch/duuhugjim --dry-run
    python manage.py upload_to_release --repo znamuundari05-glitch/duuhugjim
"""
import json
import mimetypes
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from songs.models import Song

API = "https://api.github.com"


def call(url, token, method="GET", data=None, content_type="application/json"):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ayalguu-uploader",
    }
    if data is not None:
        headers["Content-Type"] = content_type
    req = Request(url, data=data, headers=headers, method=method)
    with urlopen(req, timeout=120) as resp:
        body = resp.read()
    return json.loads(body) if body else {}


class Command(BaseCommand):
    help = "Дууны файлуудыг GitHub Release рүү байршуулж audio_url-ийг бөглөнө."

    def add_arguments(self, parser):
        parser.add_argument("--repo", required=True, help="эзэмшигч/repo, ж: znamuundari05-glitch/duuhugjim")
        parser.add_argument("--tag", default="songs-v1", help="Release-ийн шошго (анхдагч: songs-v1)")
        parser.add_argument("--token", default=None, help="GitHub token (анхдагч: GITHUB_TOKEN орчны хувьсагч)")
        parser.add_argument("--dry-run", action="store_true", help="Юу болохыг харуулна, юу ч байршуулахгүй")
        parser.add_argument("--force", action="store_true", help="audio_url аль хэдийн байсан ч дахин байршуулна")
        parser.add_argument("--limit", type=int, default=None, help="Энэ удаад хэдхэн дуу байршуулах (ж: --limit 10)")

    def handle(self, *args, **opts):
        token = opts["token"] or os.environ.get("GITHUB_TOKEN")
        if not token and not opts["dry_run"]:
            raise CommandError("GITHUB_TOKEN алга. Орчны хувьсагчаар эсвэл --token-оор өгнө үү.")
        repo, tag = opts["repo"], opts["tag"]

        songs = [s for s in Song.objects.order_by("id") if s.audio_file]
        todo = [s for s in songs if opts["force"] or not s.audio_url]
        remaining = len(todo)
        if opts["limit"]:
            todo = todo[: opts["limit"]]
        mb = sum(Path(s.audio_file.path).stat().st_size for s in todo if Path(s.audio_file.path).is_file()) / 1048576
        self.stdout.write("Нийт %d дуу | байршуулах %d (%.0f MB) | үлдэх %d" % (len(songs), len(todo), mb, remaining - len(todo)))
        if not todo:
            self.stdout.write(self.style.SUCCESS("Бүх дуу аль хэдийн audio_url-тэй. Хийх зүйл алга."))
            return

        if opts["dry_run"]:
            for s in todo:
                path = Path(s.audio_file.path)
                mark = "✓" if path.is_file() else "✗ ФАЙЛ АЛГА"
                self.stdout.write(f"  ·  song-{s.id}{path.suffix}  <- {path.name}  {mark}")
            self.stdout.write(self.style.WARNING("\nТуршилт (--dry-run): юу ч байршуулаагүй."))
            return

        try:
            info = call(f"{API}/repos/{repo}", token)
        except HTTPError as e:
            hint = {
                401: "Token буруу эсвэл хүчингүй. backend/.env дэх GITHUB_TOKEN-ээ шалгана уу "
                     "(тэнцүүгийн тэмдэг хоёр болоогүй эсэх, хашилтгүй байх).",
                403: "Token-д энэ repo-гийн эрх алга. Contents: Read and write эрхийг өгнө үү.",
                404: f"{repo} олдсонгүй, эсвэл token-д хандах эрх алга.",
            }.get(e.code, "")
            raise CommandError(f"GitHub API {e.code} {e.reason}. {hint}")
        private = info.get("private", False)
        self.stdout.write("Repo: " + ("PRIVATE — Render-т GITHUB_TOKEN хэрэгтэй" if private else "нийтийн"))
        release = self._release(repo, tag, token)
        existing = {a["name"]: a for a in call(release["url"] + "/assets", token)}
        upload_base = release["upload_url"].split("{")[0]
        done = failed = 0

        for s in todo:
            path = Path(s.audio_file.path)
            if not path.is_file():
                self.stderr.write(self.style.WARNING(f"  ⚠  файл алга, алгасав: {path.name}"))
                failed += 1
                continue
            # Нэрэнд дууны нэр оруулахгүй — URL-ээр хариу задрахаас сэргийлнэ.
            asset_name = f"song-{s.id}{path.suffix.lower()}"

            if asset_name in existing:
                if not opts["force"]:
                    url = self._asset_url(existing[asset_name], private)
                    Song.objects.filter(pk=s.pk).update(audio_url=url)
                    self.stdout.write(f"  =  {asset_name}  (аль хэдийн байна, холбоосыг нь бичив)")
                    done += 1
                    continue
                call(existing[asset_name]["url"], token, method="DELETE")

            data = path.read_bytes()
            ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            try:
                asset = call(f"{upload_base}?name={asset_name}", token, "POST", data, ctype)
            except HTTPError as e:
                self.stderr.write(self.style.ERROR(f"  ✗  {asset_name}: {e.code} {e.reason}"))
                failed += 1
                continue
            Song.objects.filter(pk=s.pk).update(audio_url=self._asset_url(asset, private))
            self.stdout.write(f"  ✓  {asset_name}  ({len(data) / 1048576:.1f} MB)  {s.artist} - {s.title}")
            done += 1

        self.stdout.write("")
        style = self.style.SUCCESS if not failed else self.style.WARNING
        self.stdout.write(style(f"Дууслаа — байршуулсан {done}, алдаа {failed}."))
        left = Song.objects.filter(audio_url="").exclude(audio_file="").count()
        if left:
            self.stdout.write("Үлдсэн %d дууг дараа нь мөн энэ тушаалаар нэмнэ (нэмэгдсэнийг нь алгасна)." % left)

        self._write_fixture()

    @staticmethod
    def _asset_url(asset, private):
        """Private repo-гийн файлыг зөвхөн API холбоосоор, token-той татна."""
        return asset["url"] if private else asset["browser_download_url"]

    def _write_fixture(self):
        """Render дээр ачаалагдах songs.json-г шинэчилнэ (deploy үед seed_songs уншина)."""
        from django.conf import settings

        path = Path(settings.BASE_DIR) / "songs.json"
        with path.open("w", encoding="utf-8") as fh:
            call_command("dumpdata", "songs.Song", indent=2, stdout=fh)
        with_url = Song.objects.exclude(audio_url="").count()
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(f"songs.json шинэчлэгдлээ — {with_url} дуу audio_url-тэй."))
        if with_url < Song.objects.count():
            self.stdout.write(
                self.style.WARNING(
                    f"АНХААР: {Song.objects.count() - with_url} дуу audio_url-гүй байна. "
                    "Эдгээр нь Render дээр тоглохгүй."
                )
            )
        self.stdout.write("Дараа нь: git add backend/songs.json && git commit && git push")

    def _release(self, repo, tag, token):
        try:
            release = call(f"{API}/repos/{repo}/releases/tags/{tag}", token)
            self.stdout.write(f"Release олдлоо: {tag}\n")
            return release
        except HTTPError as e:
            if e.code != 404:
                raise CommandError(f"GitHub API алдаа: {e.code} {e.reason}")
        body = json.dumps({
            "tag_name": tag,
            "name": "Дууны сан",
            "body": "Тоглоомын аудио файлууд. Автоматаар байршуулсан.",
        }).encode()
        release = call(f"{API}/repos/{repo}/releases", token, "POST", body)
        self.stdout.write(f"Release үүсгэв: {tag}\n")
        return release
