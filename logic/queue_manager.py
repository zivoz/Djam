from typing import Dict, List, Optional

from models import QueueItem, Track, EventSettings
from .scoring import score_track
from spotify_mock import SpotifyMock


class QueueManager:
    """
    מנהל את התור לאירוע אחד:
    - בנייה ראשונית מהספריות של המשתתפים
    - מעבר לשיר הבא
    - הוספת שיר מהצעה
    """

    def __init__(self, settings: EventSettings) -> None:
        self.settings = settings
        self.items: List[QueueItem] = []
        self.current_index: int = 0

    @property
    def current_item(self) -> Optional[QueueItem]:
        if 0 <= self.current_index < len(self.items):
            return self.items[self.current_index]
        return None

    def build_initial_queue(
        self,
        spotify: SpotifyMock,
        participant_ids: List[int],
        context: Optional[Dict] = None,
    ) -> None:
        """
        בונה תור ראשוני על בסיס האיחוד של ספריות המשתתפים,
        מחשב ציון לכל שיר, ומסדר לפי ציון (גבוה → נמוך).
        """
        unique_tracks: Dict[str, Track] = {}
        for uid in participant_ids:
            for t in spotify.get_user_library(uid):
                unique_tracks[t.id] = t

        context = context or {}
        self.items = []
        for t in unique_tracks.values():
            score = score_track(t, self.settings, context=context)
            self.items.append(QueueItem(track=t, score=score))

        # מיון לפי ציון
        self.items.sort(key=lambda qi: qi.score, reverse=True)
        self.current_index = 0

    def print_queue(self, max_items: int = 10) -> None:
        print("\n🎵 Queue (top {}):".format(min(max_items, len(self.items))))
        for idx, item in enumerate(self.items[:max_items]):
            prefix = "▶ " if idx == self.current_index else "   "
            print(
                f"{prefix}{idx+1}. {item.track.title} – {item.track.artist} "
                f"(score={item.score:.3f}, source={item.source})"
            )
        print()

    def next_track(self) -> Optional[QueueItem]:
        """
        קופץ לשיר הבא, אם יש.
        """
        if self.current_index + 1 < len(self.items):
            self.current_index += 1
            return self.current_item
        return None

    def add_suggestion(
        self,
        track: Track,
        suggested_by_user_id: int,
        context: Optional[Dict] = None,
    ) -> QueueItem:
        """
        הוספת שיר מהצעה. כרגע – מתקבל תמיד ונכנס לתור.
        (בהמשך אפשר להוסיף את כל חוקי ה-Auto-accept).
        """
        context = context or {}
        score = score_track(track, self.settings, context=context)
        item = QueueItem(
            track=track,
            score=score,
            source="suggestion",
            suggested_by_user_id=suggested_by_user_id,
        )
        self.items.append(item)
        # מסדרים מחדש את התור
        self.items.sort(key=lambda qi: qi.score, reverse=True)
        return item
