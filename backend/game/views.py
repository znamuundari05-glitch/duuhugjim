from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import Player, Room
from .serializers import RoomSerializer


class RoomListCreateView(generics.ListCreateAPIView):
    serializer_class = RoomSerializer

    def get_queryset(self):
        return Room.objects.filter(status=Room.Status.WAITING).order_by("-created_at")

    def perform_create(self, serializer):
        room = serializer.save(host=self.request.user)
        Player.objects.create(room=room, user=self.request.user)


class RoomDetailView(generics.RetrieveAPIView):
    serializer_class = RoomSerializer
    queryset = Room.objects.all()
    lookup_field = "code"


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def join_room(request, code):
    room = get_object_or_404(Room, code=code.upper())
    if room.status != Room.Status.WAITING:
        return Response({"detail": "Тоглоом аль хэдийн эхэлсэн"}, status=status.HTTP_400_BAD_REQUEST)
    Player.objects.get_or_create(room=room, user=request.user)
    return Response(RoomSerializer(room).data)
