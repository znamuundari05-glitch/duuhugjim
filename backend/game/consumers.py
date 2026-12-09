"""Бодит цагийн тоглоом: тоглогчид нэг өрөөнд WebSocket-оор холбогдоно.

Client -> Server:
    {"type": "start_game"}              зөвхөн host
    {"type": "next_round"}              зөвхөн host
    {"type": "end_round"}               зөвхөн host (хугацаа дуусахад)
    {"type": "guess", "text": "..."}

Server -> Client:
    players, round_start, guess_result, correct_guess, round_end, game_over, error
"""
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.utils import timezone

from songs.models import Song

from .logic import calculate_points, is_correct_guess
from .models import Guess, Player, Room, Round


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.code = self.scope["url_route"]["kwargs"]["code"].upper()
        self.group = f"game_{self.code}"

        if not self.user.is_authenticated or not await self.is_member():
            await self.close()
            return

        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()
        await self.broadcast_players()

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        action = content.get("type")
        if action in ("start_game", "next_round", "end_round"):
            if not await self.is_host():
                await self.send_json({"type": "error", "message": "Зөвхөн өрөөний эзэн удирдана"})
                return
            if action == "end_round":
                await self.end_round()
            else:
                await self.start_round()
        elif action == "guess":
            await self.handle_guess(str(content.get("text", ""))[:200])

    # ---------- үйлдлүүд ----------
    async def start_round(self):
        data = await self.create_next_round()
        if data is None:
            await self.finish_game()
            return
        await self.group_event({"type": "round_start", **data})

    async def end_round(self):
        answer = await self.current_answer()
        if answer:
            await self.group_event({"type": "round_end", "answer": answer})

    async def handle_guess(self, text):
        result = await self.save_guess(text)
        if result is None:
            return
        await self.send_json({"type": "guess_result", "correct": result["correct"], "points": result["points"]})
        if result["correct"]:
            await self.group_event({"type": "correct_guess", "username": self.user.username, "points": result["points"]})
            await self.broadcast_players()
            if result["all_guessed"]:
                await self.group_event({"type": "round_end", "answer": result["answer"]})

    async def finish_game(self):
        players = await self.get_players(finish=True)
        await self.group_event({"type": "game_over", "players": players})

    async def broadcast_players(self):
        players = await self.get_players()
        await self.group_event({"type": "players", "players": players})

    async def group_event(self, payload):
        await self.channel_layer.group_send(self.group, {"type": "event", "payload": payload})

    async def event(self, message):
        await self.send_json(message["payload"])

    # ---------- DB ----------
    @database_sync_to_async
    def is_member(self):
        return Player.objects.filter(room__code=self.code, user=self.user).exists()

    @database_sync_to_async
    def is_host(self):
        return Room.objects.filter(code=self.code, host=self.user).exists()

    @database_sync_to_async
    def get_players(self, finish=False):
        room = Room.objects.get(code=self.code)
        if finish:
            room.status = Room.Status.FINISHED
            room.save(update_fields=["status"])
        return [
            {"username": p.user.username, "score": p.score}
            for p in room.players.select_related("user").order_by("-score")
        ]

    @database_sync_to_async
    def current_answer(self):
        rnd = Round.objects.filter(room__code=self.code).select_related("song").order_by("-number").first()
        return str(rnd.song) if rnd else None

    @database_sync_to_async
    def create_next_round(self):
        room = Room.objects.get(code=self.code)
        if room.current_round >= room.total_rounds:
            return None
        used = room.rounds.values_list("song_id", flat=True)
        song = Song.objects.exclude(id__in=used).order_by("?").first()
        if song is None:
            return None
        room.current_round += 1
        room.status = Room.Status.PLAYING
        room.save(update_fields=["current_round", "status"])
        Round.objects.create(room=room, number=room.current_round, song=song)
        return {
            "round": room.current_round,
            "total_rounds": room.total_rounds,
            "seconds": room.round_seconds,
            "audio_url": song.audio_file.url,
            "clip_start": song.clip_start,
        }

    @database_sync_to_async
    def save_guess(self, text):
        room = Room.objects.get(code=self.code)
        rnd = room.rounds.filter(number=room.current_round).select_related("song").first()
        if rnd is None:
            return None
        player = Player.objects.get(room=room, user=self.user)
        if rnd.guesses.filter(player=player, is_correct=True).exists():
            return None  # аль хэдийн таасан

        elapsed = (timezone.now() - rnd.started_at).total_seconds()
        if elapsed > room.round_seconds:
            return None  # хугацаа дууссан

        correct = is_correct_guess(text, rnd.song.title)
        points = calculate_points(elapsed, room.round_seconds) if correct else 0
        Guess.objects.create(round=rnd, player=player, text=text, is_correct=correct, points=points)
        if correct:
            player.score += points
            player.save(update_fields=["score"])

        correct_count = rnd.guesses.filter(is_correct=True).count()
        return {
            "correct": correct,
            "points": points,
            "all_guessed": correct_count >= room.players.count(),
            "answer": str(rnd.song),
        }
