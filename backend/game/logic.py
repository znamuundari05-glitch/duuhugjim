"""Тоглоомын дүрэм: хариу шалгах, оноо тооцох."""
import re
import unicodedata
from difflib import SequenceMatcher


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower().strip()
    text = re.sub(r"\(.*?\)", "", text)  # (feat. ...) гэх мэтийг хасна
    text = re.sub(r"[^\w\s]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def is_correct_guess(guess: str, answer: str, threshold: float = 0.85) -> bool:
    """Жижиг үсгийн алдааг зөвшөөрнө (85%+ төстэй бол зөв)."""
    g, a = normalize(guess), normalize(answer)
    if not g:
        return False
    return g == a or SequenceMatcher(None, g, a).ratio() >= threshold


# "Эхнээс нь" горимд эхний хэдэн секундыг алгасах (ихэнх mp3-ийн эхэнд чимээгүй/найрал байдаг)
INTRO_SKIP_SECONDS = 4
# "Шинэ хоолой" — ая биш, дууны үгийг хиймэл хоолойгоор уншиж сонсгоно.
# Дууны түвшин биш, тоглоомын горим тул Song.Difficulty-д ордоггүй.
VOICE = "voice"

# Эдгээр түвшинд дуу үргэлж энэ секундээс эхэлнэ
# (хоолойн горимд уншлага эхнээсээ явна — 0)
LEVEL_START_SECONDS = {"expert": 4, "impossible": 4, VOICE: 0}

# Оролдлого бүрт сонсох хугацаа (секунд) ба авах оноо
CLIP_DURATIONS = [0.1, 0.5, 2, 8, 15]
# Яриа 0.1 секундэд юу ч сонсогдохгүй тул хоолойн горимд уртсгана
VOICE_DURATIONS = [2, 4, 7, 11, 16]
ATTEMPT_POINTS = [1000, 600, 350, 200, 100]
DIFFICULTY_MULTIPLIER = {"easy": 1.0, "medium": 1.2, "hard": 1.5, "expert": 2.0, "impossible": 3.0, VOICE: 1.5}


def clip_durations(difficulty: str) -> list:
    """Горимд тохирох сонсох хугацаануудыг өгнө."""
    return VOICE_DURATIONS if difficulty == VOICE else CLIP_DURATIONS


def solo_points(attempt_index: int, difficulty: str) -> int:
    """attempt_index: хэд дэх оролдлогоор таасан (0-ээс эхэлнэ)."""
    return int(ATTEMPT_POINTS[attempt_index] * DIFFICULTY_MULTIPLIER.get(difficulty, 1.0))


def calculate_points(seconds_elapsed: float, round_seconds: int, max_points: int = 1000) -> int:
    """Хурдан таасан тусам их оноо."""
    remaining = max(0.0, round_seconds - seconds_elapsed)
    return max(100, int(max_points * remaining / round_seconds))
