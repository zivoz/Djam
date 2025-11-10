from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class Track:
    id: str
    title: str
    artist: str
    bpm: float
    energy: float  # 0..1
    popularity: int  # 0..100
    genres: List[str] = field(default_factory=list)


@dataclass
class User:
    id: int
    name: str
    role: str  # "host" | "guest" | "admin"
    has_spotify: bool = False


@dataclass
class EventSettings:
    dislike_threshold_percent: int = 35
    weights: Dict[str, float] = field(
        default_factory=lambda: {
            "frequency": 0.40,
            "overlap": 0.30,
            "tempo": 0.10,
            "energy": 0.05,
            "popularity": 0.05,
            "genre": 0.05,
            "recency": 0.05,
        }
    )
    tempo_level: int = 0  # -3..+3
    smart_transitions: bool = True
    no_same_artist_window: int = 3
    max_bpm_jump: int = 12
    target_minutes: int = 180
    auto_fill_minutes: int = 30
    allow_repeats_after_full: bool = False
    birthday_song_track_id: Optional[str] = None


@dataclass
class Event:
    id: int
    code: str
    host: User
    mode: str  # "genres" | "free"
    settings: EventSettings = field(default_factory=EventSettings)
    participants: List[User] = field(default_factory=list)
    is_active: bool = True


@dataclass
class QueueItem:
    track: Track
    score: float
    source: str = "auto"  # "auto" | "suggestion"
    suggested_by_user_id: Optional[int] = None


@dataclass
class PlaybackState:
    current_track_id: Optional[str] = None
    is_playing: bool = False


@dataclass
class Suggestion:
    user_id: int
    track_title: str
    accepted: bool = False
