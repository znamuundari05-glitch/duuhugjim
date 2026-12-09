"""Ганцаарчилсан горим: дууны хэсэг сонсоод 5 оролдлогоор таана."""
import math
import mimetypes
import os
from datetime import timedelta
from pathlib import Path

from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.db.models import Count, Q, Sum
from django.http import FileResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from songs.models import Song

from .logic import VOICE, clip_durations, solo_points
from .models import GameSession


class _DropAuthOnRedirect(HTTPRedirectHandler):
    """Өөр хост руу чиглүүлэхэд Authorization толгойг хаяна.

    GitHub нь файлыг S3 руу чиглүүлдэг бөгөөд S3 нь танихгүй Authorization
    толгойг хүлээж авалгүй 400 буцаадаг.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urlparse(newurl).hostname != req.host:
            new.headers = {k: v for k, v in new.headers.items() if k.lower() != "authorization"}
        return new


_opener = build_opener(_DropAuthOnRedirect)


def has_audio(song):
    """Тоглуулах эх сурвалж (гадаад URL эсвэл дискэн дээрх файл) байгаа эсэх."""
    return song.has_audio


def pick_song(songs, recent, playable=has_audio):
    """Тоглуулах боломжтой дууг санамсаргүй сонгоно. Саяхан гарсныг эхэлж алгасна."""
    for qs in (songs.exclude(id__in=recent), songs):
        for song in qs.order_by("?")[:50]:
            if playable(song):
                return song
    return None


def visible_lyrics(session, durations):
    """Сонсох эрх нээгдсэн хугацаанд багтах үгийн мөрүүд.

    Мөр бүрийг уншлагын урт дээр тэнцүү хуваана. Дуусаагүй тоглоомд цааш нь
    илгээхгүй — ингэснээр хариуг урьдчилж харах боломжгүй.
    """
    song = session.song
    lines = song.lyrics_lines
    if not lines:
        return []
    finished = session.status != GameSession.Status.PLAYING
    if finished:
        return lines
    allowed = durations[min(session.attempts_used, len(durations) - 1)]
    total = song.lyrics_duration or durations[-1]
    shown = math.ceil(len(lines) * min(1.0, allowed / total))
    return lines[: max(1, shown)]


def session_data(session):
    durations = clip_durations(session.difficulty)
    data = {
        "id": str(session.id),
        "difficulty": session.difficulty,
        "category": session.category,
        "popular_only": session.popular_only,
        "from_start": session.from_start,
        "clip_start": session.clip_start,
        "durations": durations,
        "max_attempts": len(durations),
        "history": session.history,
        "status": session.status,
        "points": session.points,
    }
    if session.difficulty == VOICE:
        data["lyrics"] = visible_lyrics(session, durations)
    if session.status != GameSession.Status.PLAYING:
        song = session.song
        data["answer"] = {
            "id": song.id,
            "title": song.title,
            "artist": song.artist,
            "year": song.year,
            "cover": song.cover.url if song.cover else None,
        }
    return data


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def start(request):
    difficulty = request.data.get("difficulty", "easy")
    if difficulty not in Song.Difficulty.values and difficulty != VOICE:
        return Response({"detail": "Буруу түвшин"}, status=status.HTTP_400_BAD_REQUEST)
    category = request.data.get("category", Song.Category.MONGOL)
    if category not in Song.Category.values:
        return Response({"detail": "Буруу ангилал"}, status=status.HTTP_400_BAD_REQUEST)
    popular_only = bool(request.data.get("popular_only", False))
    from_start = bool(request.data.get("from_start", True))
    recent = request.data.get("exclude", [])

    if difficulty == VOICE:
        # Хоолойн горим: зөвхөн монгол дуу, амархан түвшнээс, үг нь бичигдсэн нь
        if category != Song.Category.MONGOL:
            return Response(
                {"detail": "Шинэ хоолой горим зөвхөн Монгол дуунд ажиллана"}, status=status.HTTP_400_BAD_REQUEST
            )
        songs = Song.objects.filter(
            category=Song.Category.MONGOL, difficulty=Song.Difficulty.EASY
        ).exclude(lyrics="")
        song = pick_song(songs, recent, playable=lambda s: s.has_lyrics_audio)
        if song is None:
            return Response(
                {"detail": "Үг нь уншуулсан дуу одоогоор алга байна"}, status=status.HTTP_404_NOT_FOUND
            )
    else:
        songs = Song.objects.filter(difficulty=difficulty, category=category)
        if popular_only:
            songs = songs.filter(is_popular=True)
        # Саяхан тоглосон дуунуудыг давтахгүй байхыг хичээнэ
        song = pick_song(songs, recent)
        if song is None:
            label = dict(Song.Category.choices)[category]
            return Response(
                {"detail": f"{label} ангилалд энэ түвшний дуу алга байна"}, status=status.HTTP_404_NOT_FOUND
            )

    user = request.user if request.user.is_authenticated else None
    session = GameSession.objects.create(
        user=user,
        song=song,
        difficulty=difficulty,
        category=category,
        popular_only=popular_only,
        from_start=from_start,
    )
    return Response(session_data(session), status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def detail(request, session_id):
    return Response(session_data(get_object_or_404(GameSession, id=session_id)))


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def audio(request, session_id):
    """Файлын нэрээр хариу ил гарахгүйн тулд аудиог session-ээр дамжуулна."""
    session = get_object_or_404(GameSession.objects.select_related("song"), id=session_id)
    song = session.song

    # Хоолойн горимд ая биш, үгийн уншлагыг өгнө
    if session.difficulty == VOICE:
        if not song.has_lyrics_audio:
            return Response({"detail": "Уншлагын файл олдсонгүй"}, status=status.HTTP_404_NOT_FOUND)
        try:
            handle = song.lyrics_audio.open("rb")
        except (FileNotFoundError, ValueError):
            return Response({"detail": "Уншлагын файл олдсонгүй"}, status=status.HTTP_404_NOT_FOUND)
        return FileResponse(handle, content_type="audio/mpeg", filename="clip.mp3")

    # Гадаад холбоостой бол сервер дамжуулж өгнө. Redirect хийвэл хөтчийн
    # Network самбарт URL (= дууны нэр) харагдаж, хариу задарна.
    if song.audio_url:
        if urlparse(song.audio_url).scheme not in ("http", "https"):
            return Response({"detail": "Дууны холбоос буруу"}, status=status.HTTP_404_NOT_FOUND)
        headers = {"User-Agent": "ayalguu-game"}
        # Private repo-гийн GitHub Release файл нэвтрэлт шаарддаг.
        if urlparse(song.audio_url).hostname == "api.github.com":
            token = os.environ.get("GITHUB_TOKEN")
            if not token:
                return Response({"detail": "GITHUB_TOKEN тохируулаагүй байна"}, status=status.HTTP_502_BAD_GATEWAY)
            headers["Authorization"] = f"Bearer {token}"
            headers["Accept"] = "application/octet-stream"
        try:
            remote = _opener.open(Request(song.audio_url, headers=headers), timeout=20)
        except (URLError, HTTPError, OSError):
            return Response({"detail": "Дууг татаж чадсангүй"}, status=status.HTTP_502_BAD_GATEWAY)
        content_type = remote.headers.get("Content-Type") or mimetypes.guess_type(song.audio_url)[0] or "audio/mpeg"

        def stream(handle=remote, chunk=64 * 1024):
            with handle:
                while data := handle.read(chunk):
                    yield data

        response = StreamingHttpResponse(stream(), content_type=content_type)
        if remote.headers.get("Content-Length"):
            response["Content-Length"] = remote.headers["Content-Length"]
        response["Content-Disposition"] = 'inline; filename="clip.mp3"'
        return response

    name = song.audio_file.name
    content_type = mimetypes.guess_type(name)[0] or "audio/mpeg"
    try:
        handle = song.audio_file.open("rb")
    except (FileNotFoundError, ValueError):
        # Файл дискнээс алга болсон бол 500 биш, ойлгомжтой 404 буцаана.
        return Response({"detail": "Дууны файл олдсонгүй"}, status=status.HTTP_404_NOT_FOUND)
    # Жинхэнэ файлын нэрийг Content-Disposition-оор задруулахгүй (дууны нэр нь хариу!).
    return FileResponse(handle, content_type=content_type, filename=f"clip{Path(name).suffix or '.mp3'}")


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def guess(request, session_id):
    session = get_object_or_404(GameSession.objects.select_related("song"), id=session_id)
    if session.status != GameSession.Status.PLAYING:
        return Response(session_data(session))

    attempt = session.attempts_used
    if request.data.get("skip"):
        session.history.append({"type": "skip"})
    else:
        song_id = request.data.get("song_id")
        picked = Song.objects.filter(id=song_id).first()
        if picked is None:
            return Response({"detail": "Жагсаалтаас дуугаа сонгоно уу"}, status=status.HTTP_400_BAD_REQUEST)
        # Ижил нэртэй, ижил дуучны өөр бичлэгийг ч зөвд тооцно
        correct = picked.id == session.song_id or (
            picked.title.lower() == session.song.title.lower() and picked.artist.lower() == session.song.artist.lower()
        )
        session.history.append({"type": "guess", "text": str(picked), "correct": correct})
        if correct:
            session.status = GameSession.Status.WON
            session.points = solo_points(attempt, session.difficulty)

    if session.status == GameSession.Status.PLAYING and session.attempts_used >= len(clip_durations(session.difficulty)):
        session.status = GameSession.Status.LOST
    if session.status != GameSession.Status.PLAYING:
        session.finished_at = timezone.now()
    session.save()
    return Response(session_data(session))


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def leaderboard(request):
    period = request.query_params.get("period", "all")
    difficulty = request.query_params.get("difficulty")

    qs = GameSession.objects.filter(user__isnull=False).exclude(status=GameSession.Status.PLAYING)
    if period == "today":
        start_of_day = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
        qs = qs.filter(finished_at__gte=start_of_day)
    elif period == "week":
        qs = qs.filter(finished_at__gte=timezone.now() - timedelta(days=7))
    if difficulty in Song.Difficulty.values:
        qs = qs.filter(difficulty=difficulty)

    rows = (
        qs.values("user__username")
        .annotate(score=Sum("points"), games=Count("id"), wins=Count("id", filter=Q(status=GameSession.Status.WON)))
        .order_by("-score")[:50]
    )
    return Response([
        {"username": r["user__username"], "score": r["score"], "games": r["games"], "wins": r["wins"]}
        for r in rows
    ])
