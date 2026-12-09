from django.db.models import Count, Q
from rest_framework import permissions, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import Song
from .serializers import SongSerializer


class SongViewSet(viewsets.ModelViewSet):
    """Дуу нэмэх/засах нь зөвхөн admin."""

    queryset = Song.objects.all().order_by("-created_at")
    serializer_class = SongSerializer
    permission_classes = [permissions.IsAdminUser]


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def search(request):
    """Таах үеийн autocomplete: дууны нэр эсвэл дуучнаар хайна."""
    q = request.query_params.get("q", "").strip()
    if len(q) < 1:
        return Response([])
    songs = Song.objects.filter(Q(title__icontains=q) | Q(artist__icontains=q))
    # Тоглож буй ангиллын дуунуудаас л санал болгоно
    category = request.query_params.get("category")
    if category in Song.Category.values:
        songs = songs.filter(category=category)
    songs = songs.order_by("title")[:8]
    return Response([{"id": s.id, "title": s.title, "artist": s.artist} for s in songs])


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def stats(request):
    by_difficulty = dict(Song.objects.values_list("difficulty").annotate(c=Count("id")))
    by_category = dict(Song.objects.values_list("category").annotate(c=Count("id")))
    return Response({
        "total": Song.objects.count(),
        "popular": Song.objects.filter(is_popular=True).count(),
        "by_difficulty": by_difficulty,
        "by_category": by_category,
    })
