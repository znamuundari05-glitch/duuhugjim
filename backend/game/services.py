"""Тоглоомын логик: дуу сонгох, сонголт үүсгэх, оноо тооцох."""
import random

from django.conf import settings
from django.utils import timezone

from .models import GameRound, GameSession, Song


class NotEnoughSongs(Exception):
    pass


def create_session(player_name, category=None):
    songs = Song.objects.filter(is_active=True)
    if category:
        songs = songs.filter(category=category)

    song_ids = list(songs.values_list("id", flat=True))
    if len(song_ids) < settings.GAME_OPTIONS:
        raise NotEnoughSongs(
            f"Хамгийн багадаа {settings.GAME_OPTIONS} дуу хэрэгтэй (одоо {len(song_ids)})."
        )

    session = GameSession.objects.create(player_name=player_name, category=category)
    picked = random.sample(song_ids, min(settings.GAME_ROUNDS, len(song_ids)))

    rounds = []
    for order, song_id in enumerate(picked):
        wrong = random.sample([i for i in song_ids if i != song_id], settings.GAME_OPTIONS - 1)
        options = wrong + [song_id]
        random.shuffle(options)
        rounds.append(GameRound(session=session, order=order, song_id=song_id, option_ids=options))
    GameRound.objects.bulk_create(rounds)
    return session


def get_current_round(session):
    rnd = session.rounds.filter(order=session.current_round).select_related("song").first()
    if rnd and rnd.started_at is None:
        rnd.started_at = timezone.now()
        rnd.save(update_fields=["started_at"])
    return rnd


def calculate_points(rnd):
    """Хурдан хариулах тусам их оноо: дээд онооны 100%-иас 10% хүртэл буурна."""
    elapsed = (timezone.now() - rnd.started_at).total_seconds()
    limit = settings.GAME_ROUND_SECONDS
    if elapsed > limit + 1:  # сүлжээний сааталд 1 секунд өгнө
        return 0
    ratio = 1 - (min(elapsed, limit) / limit) * 0.9
    return int(settings.GAME_MAX_POINTS * ratio)


def submit_answer(session, rnd, option_id):
    is_correct = option_id == rnd.song_id
    points = calculate_points(rnd) if is_correct else 0

    rnd.answered_song_id = option_id if option_id in rnd.option_ids else None
    rnd.is_answered = True
    rnd.is_correct = is_correct
    rnd.points = points
    rnd.save()

    session.score += points
    session.current_round += 1
    if session.current_round >= session.rounds.count():
        session.is_finished = True
    session.save()
    return rnd
