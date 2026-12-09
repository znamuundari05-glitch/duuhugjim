from django.conf import settings
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services
from .models import Category, GameSession, Song
from .serializers import (
    AnswerSerializer,
    CategorySerializer,
    LeaderboardSerializer,
    StartGameSerializer,
)


@api_view(["GET"])
def category_list(request):
    categories = Category.objects.annotate(
        song_count=Count("songs", filter=Q(songs__is_active=True))
    )
    return Response(CategorySerializer(categories, many=True, context={"request": request}).data)


@api_view(["POST"])
def start_game(request):
    serializer = StartGameSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    category = None
    slug = serializer.validated_data.get("category")
    if slug:
        category = get_object_or_404(Category, slug=slug)

    try:
        session = services.create_session(serializer.validated_data["player_name"], category)
    except services.NotEnoughSongs as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    return Response(
        {"id": session.id, "total_rounds": session.rounds.count()},
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def current_round(request, session_id):
    session = get_object_or_404(GameSession, id=session_id)
    if session.is_finished:
        return Response({"finished": True, "score": session.score})

    rnd = services.get_current_round(session)
    songs = {s.id: s for s in Song.objects.filter(id__in=rnd.option_ids)}
    return Response(
        {
            "finished": False,
            "round": rnd.order + 1,
            "total_rounds": session.rounds.count(),
            "score": session.score,
            "audio_url": request.build_absolute_uri(rnd.song.audio.url),
            "start_time": rnd.song.start_time,
            "seconds": settings.GAME_ROUND_SECONDS,
            "options": [
                {"id": sid, "title": songs[sid].title, "artist": songs[sid].artist}
                for sid in rnd.option_ids
                if sid in songs
            ],
        }
    )


@api_view(["POST"])
def answer(request, session_id):
    session = get_object_or_404(GameSession, id=session_id)
    if session.is_finished:
        return Response({"detail": "Тоглоом дууссан."}, status=status.HTTP_400_BAD_REQUEST)

    serializer = AnswerSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    rnd = services.get_current_round(session)
    rnd = services.submit_answer(session, rnd, serializer.validated_data.get("option_id"))
    return Response(
        {
            "correct": rnd.is_correct,
            "points": rnd.points,
            "score": session.score,
            "finished": session.is_finished,
            "answer": {"id": rnd.song.id, "title": rnd.song.title, "artist": rnd.song.artist},
        }
    )


@api_view(["GET"])
def leaderboard(request):
    qs = GameSession.objects.filter(is_finished=True).select_related("category")
    slug = request.query_params.get("category")
    if slug:
        qs = qs.filter(category__slug=slug)
    qs = qs.order_by("-score", "created_at")[:20]
    return Response(LeaderboardSerializer(qs, many=True).data)
