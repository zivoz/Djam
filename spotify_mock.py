import random
from typing import Dict, List

from models import Track


class SpotifyMock:
    """
    סימולציה קטנה של Spotify:
    - קטלוג גלובלי של שירים
    - לכל משתמש ספרייה (נבנית רנדומלית על בסיס הקטלוג)
    """

    def __init__(self) -> None:
        self.global_catalog: List[Track] = []
        self.user_libraries: Dict[int, List[Track]] = {}
        self._load_sample_catalog()

    def _load_sample_catalog(self) -> None:
        # ב-MVP אמיתי זה יגיע מ-Spotify API.
        self.global_catalog = [
            Track(
                id="trk_1",
                title="Blinding Lights",
                artist="The Weeknd",
                bpm=171.0,
                energy=0.9,
                popularity=95,
                genres=["pop", "dance"],
            ),
            Track(
                id="trk_2",
                title="Levitating",
                artist="Dua Lipa",
                bpm=103.0,
                energy=0.82,
                popularity=92,
                genres=["pop"],
            ),
            Track(
                id="trk_3",
                title="One Kiss",
                artist="Calvin Harris",
                bpm=124.0,
                energy=0.88,
                popularity=90,
                genres=["dance", "electronic"],
            ),
            Track(
                id="trk_4",
                title="Shape of You",
                artist="Ed Sheeran",
                bpm=96.0,
                energy=0.76,
                popularity=99,
                genres=["pop"],
            ),
            Track(
                id="trk_5",
                title="Don't Start Now",
                artist="Dua Lipa",
                bpm=124.0,
                energy=0.84,
                popularity=93,
                genres=["pop", "dance"],
            ),
            Track(
                id="trk_6",
                title="Uptown Funk",
                artist="Mark Ronson",
                bpm=115.0,
                energy=0.9,
                popularity=94,
                genres=["funk", "pop"],
            ),
        ]

    def get_user_library(self, user_id: int) -> List[Track]:
        """
        אם אין ספרייה למשתמש – יוצרים לו רנדום מהקטלוג.
        """
        if user_id not in self.user_libraries:
            size = random.randint(3, min(6, len(self.global_catalog)))
            self.user_libraries[user_id] = random.sample(self.global_catalog, size)
        return self.user_libraries[user_id]

    def get_union_library(self, user_ids: List[int]) -> List[Track]:
        track_map: Dict[str, Track] = {}
        for uid in user_ids:
            for t in self.get_user_library(uid):
                track_map[t.id] = t
        return list(track_map.values())

    def search_track(self, query: str) -> Track:
        """
        חיפוש פשוט: מחזיר שיר מהקטלוג שהכותרת שלו מכילה את הטקסט.
        אם לא נמצא – מחזיר שיר רנדומלי.
        """
        query_lower = query.lower()
        for t in self.global_catalog:
            if query_lower in t.title.lower():
                return t
        return random.choice(self.global_catalog)
