import random
from collections import defaultdict
from typing import List

class PartyAlgorithm:
    """Builds a smart shared playlist for the party based on overlapping user taste."""

    def __init__(self, spotify_client):
        self.sp = spotify_client

    # ============================================================
    # Fetch user data
    # ============================================================
    def get_top_tracks(self, user, total_limit=200):
        """Fetches a user's top tracks (long_term) — up to 200."""
        all_tracks = []
        try:
            for offset in range(0, total_limit, 50):
                results = self.sp.current_user_top_tracks(
                    limit=min(50, total_limit - offset),
                    offset=offset,
                    time_range="long_term"
                )
                items = results.get("items", [])
                all_tracks.extend([t["id"] for t in items])
                if len(items) < 50:
                    break
        except Exception as e:
            print(f"⚠️ Error fetching top tracks for {user.name}: {e}")

        print(f"🎧 Loaded {len(all_tracks)} top tracks for {user.name}")
        return all_tracks

    def get_saved_tracks(self, user, total_limit=200):
        """Fetches a user's liked/saved tracks (library)."""
        saved = []
        try:
            for offset in range(0, total_limit, 50):
                results = self.sp.current_user_saved_tracks(limit=50, offset=offset)
                items = results.get("items", [])
                saved.extend([t["track"]["id"] for t in items])
                if len(items) < 50:
                    break
        except Exception as e:
            print(f"⚠️ Error fetching saved tracks for {user.name}: {e}")

        print(f"💾 Loaded {len(saved)} saved tracks for {user.name}")
        return saved

    def build_user_profile(self, user):
        """Combine top + saved tracks for a richer profile."""
        top = self.get_top_tracks(user)
        saved = self.get_saved_tracks(user)
        return list(dict.fromkeys(top + saved))  # deduplicate while preserving order

    # ============================================================
    # Core logic — build the party queue
    # ============================================================
    def build_queue(self, users: List, selected_genres=None):
        """Builds a smart queue based on overlap and personal preference."""
        track_occurrences = defaultdict(list)

        print(f"🎉 Building queue from {len(users)} participants...")

        # 1️⃣ Collect all users' tracks
        for user in users:
            user_tracks = self.build_user_profile(user)
            for rank, track_id in enumerate(user_tracks):
                track_occurrences[track_id].append(rank)

        # 2️⃣ Compute overlap-based score
        scored_tracks = []
        for track_id, ranks in track_occurrences.items():
            overlap = len(ranks)
            avg_rank = sum(ranks) / len(ranks)
            base_score = overlap + 0.5 * (50 - avg_rank) / 50
            scored_tracks.append((track_id, base_score))

        # 3️⃣ Genre filtering (if host selected one or more)
        if selected_genres:
            selected_genres = [g.lower().replace("-", " ") for g in selected_genres]
            filtered = []
            for track_id, score in scored_tracks:
                try:
                    track = self.sp.track(track_id)
                    artist_id = track["artists"][0]["id"]
                    artist = self.sp.artist(artist_id)
                    artist_genres = [g.lower().replace("-", " ") for g in artist.get("genres", [])]

                    # Check for any partial match
                    if any(sel in ag for sel in selected_genres for ag in artist_genres):
                        score += 0.2  # genre bonus
                        filtered.append((track_id, score))
                except Exception:
                    continue
            scored_tracks = filtered
            print(f"🎚️ Filtered by genres ({selected_genres}) — kept {len(scored_tracks)} tracks")

        # 4️⃣ Sort and shuffle
        ranked = sorted(scored_tracks, key=lambda x: x[1], reverse=True)
        final_tracks = [t[0] for t in ranked[:100]]
        random.shuffle(final_tracks)

        print(f"🔁 Queue rebuilt — {len(final_tracks)} songs")
        return final_tracks
