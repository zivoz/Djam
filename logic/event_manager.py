import random
import string
from dataclasses import dataclass, field
from typing import List, Optional

from logic.party_algorithm import PartyAlgorithm
from services.spotify_auth_service import authenticate_spotify


# ============================================================
# 📀 Data classes
# ============================================================
@dataclass
class User:
    name: str
    role: str = "guest"
    spotify_client: Optional[object] = None


@dataclass
class Event:
    host: User
    mode: str
    code: str
    participants: List[User] = field(default_factory=list)
    selected_genres: Optional[List[str]] = None
    queue: List[str] = field(default_factory=list)
    cover: Optional[str] = None


# ============================================================
# 🎛️ EventManager
# ============================================================
class EventManager:
    def __init__(self):
        self.events = []
        self.spotify_client = None

    # ------------------------------------------------------------
    # 🔹 Spotify handling
    # ------------------------------------------------------------
    def connect_spotify(self, user: User):
        """Authenticate a Spotify client for the given user."""
        print(f"🔗 Connecting Spotify for {user.name}...")
        user.spotify_client = authenticate_spotify()
        print(f"✅ Connected Spotify for {user.name} ({user.spotify_client.current_user()['id']})")

    # ------------------------------------------------------------
    # 🔹 User and Event Management
    # ------------------------------------------------------------
    def create_user(self, name: str, role: str = "guest") -> User:
        """Create a new user object."""
        return User(name=name, role=role)

    def create_event(self, host: User, mode: str) -> Event:
        """Create a new event and register it."""
        code = self._generate_event_code()
        event = Event(host=host, mode=mode, code=code)
        event.participants.append(host)
        self.events.append(event)
        print(f"🎉 Event created with code: {code}")
        return event

    def find_event_by_code(self, code: str) -> Optional[Event]:
        """Find an event by its unique code."""
        return next((e for e in self.events if e.code == code), None)

    def join_event(self, username: str, code: str) -> User:
        """Join an existing event by code."""
        event = self.find_event_by_code(code)
        if not event:
            raise ValueError("Event not found.")

        user = self.create_user(username, role="guest")
        self.connect_spotify(user)
        event.participants.append(user)
        print(f"👤 {username} joined event {code}.")

        # Rebuild queue after new participant joins
        self.rebuild_queue(event)
        return user

    # ------------------------------------------------------------
    # 🔹 Queue Management
    # ------------------------------------------------------------
    def build_initial_queue(self, event: Event):
        """Build initial queue for a new event."""
        print(f"🔗 Fetching tracks for {event.host.name}...")
        algo = PartyAlgorithm(event.host.spotify_client)
        queue = algo.build_queue([event.host], selected_genres=event.selected_genres)
        event.queue = queue
        print(f"🔁 Queue rebuilt — {len(queue)} songs")

    def rebuild_queue(self, event: Event):
        """Rebuild queue dynamically when new users join."""
        print(f"🔁 Rebuilding queue for event {event.code} ({len(event.participants)} participants)...")

        # נשתמש ב-Spotify client של ההוסט (או של משתתף ראשון אם אין)
        base_client = event.host.spotify_client or (
            event.participants[0].spotify_client if event.participants else None
        )
        if not base_client:
            print("⚠️ No Spotify client available to rebuild queue.")
            return

        algo = PartyAlgorithm(base_client)
        queue = algo.build_queue(event.participants, selected_genres=event.selected_genres)
        event.queue = queue

        print(f"🎧 Collected {len(queue)} tracks from {len(event.participants)} users")
        print(f"🔁 Queue rebuilt — {len(event.queue)} songs")

        # 🖨️ הדפסת רשימת השירים הנוכחית
        print("\n🎵 Current queue (top 20):")
        for idx, track_id in enumerate(event.queue[:20], start=1):
            try:
                track = base_client.track(track_id)
                name = track["name"]
                artist = track["artists"][0]["name"]
                print(f"{idx}. {name} — {artist}")
            except Exception:
                print(f"{idx}. [Unknown track] ({track_id})")
        print("-" * 40 + "\n")


    # ------------------------------------------------------------
    # 🔹 Utility
    # ------------------------------------------------------------
    def _generate_event_code(self, length: int = 5) -> str:
        """Generate a random 5-digit numeric code."""
        return "".join(random.choices(string.digits, k=length))
