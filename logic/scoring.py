import math
from typing import Dict, List, Optional
from models import Track, EventSettings


def _gaussian_fit(x: float, target: float, sigma: float) -> float:
    """
    פונקציית התאמה גאוסית פשוטה: 1 כשהערך קרוב ליעד, יורד כשהוא רחוק.
    """
    return math.exp(-((x - target) ** 2) / (2 * sigma**2))


def score_track(
    track: Track,
    settings: EventSettings,
    context: Optional[Dict] = None,
) -> float:
    """
    חישוב ניקוד לשיר לפי בריף ה־MVP:
    Frequency, Overlap, TempoFit, Energy, Popularity, GenreFit, Recency.
    """
    context = context or {}
    w = settings.weights

    # Frequency – כרגע הערכה כללית
    frequency = float(context.get("frequency_hint", 0.6))

    # Overlap – עד כמה השיר מוכר לקהל
    overlap = float(context.get("overlap_hint", 0.4))

    # Tempo fit – התאמה ליעד BPM לפי ה-tempo_level
    base_bpm = float(context.get("target_bpm", track.bpm))
    target_bpm = base_bpm + 6 * settings.tempo_level
    tempo_fit = _gaussian_fit(track.bpm, target_bpm, sigma=15.0)

    # Energy fit – יעד אנרגיה לפי tempo_level
    target_energy = 0.6 + 0.05 * settings.tempo_level
    energy_fit = 1.0 - abs(track.energy - target_energy)
    energy_fit = max(0.0, min(1.0, energy_fit))

    # Popularity – מנורמל ל־0..1
    popularity = track.popularity / 100.0

    # Genre fit – אם יש התאמה לז’אנרים שה-Host בחר (כשמצב Genres פעיל)
    wanted_genres: List[str] = context.get("genres", [])
    if wanted_genres:
        if any(g in wanted_genres for g in track.genres):
            genre_fit = 1.0
        else:
            genre_fit = 0.3
    else:
        genre_fit = 0.5  # במצב Free style

    # Recency – בינתיים ערך קבוע (בהמשך יתווסף נתון אמיתי)
    recency = 0.5

    # שקלול סופי לפי המשקלים
    score = (
        frequency * w["frequency"]
        + overlap * w["overlap"]
        + tempo_fit * w["tempo"]
        + energy_fit * w["energy"]
        + popularity * w["popularity"]
        + genre_fit * w["genre"]
        + recency * w["recency"]
    )

    return float(score)
