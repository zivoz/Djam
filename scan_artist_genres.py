from services.spotify_auth_service import authenticate_spotify
from collections import Counter
import json
import time

sp = authenticate_spotify()

print("\n🎧 Collecting artist genres from your playlists...")

artist_ids = set()

# ניקח עד 10 פלייליסטים שלך
playlists = sp.current_user_playlists(limit=10)["items"]
for p in playlists:
    pid = p["id"]
    name = p["name"]
    print(f"➡️ Scanning playlist: {name}")
    tracks = sp.playlist_items(pid, limit=50)["items"]
    for item in tracks:
        track = item.get("track")
        if not track or not track.get("artists"):
            continue
        for artist in track["artists"]:
            artist_ids.add(artist["id"])

print(f"\n🎶 Found {len(artist_ids)} unique artists.")
genres_counter = Counter()

for idx, a_id in enumerate(artist_ids):
    try:
        artist = sp.artist(a_id)
        genres = artist.get("genres", [])
        for g in genres:
            genres_counter[g.lower()] += 1
        time.sleep(0.1)
    except Exception:
        pass

# מיון לפי שכיחות
top_genres = genres_counter.most_common(50)

print("\n🔥 Top Genres Detected:\n")
for genre, count in top_genres:
    print(f"{genre}: {count}")

# שמירה לקובץ JSON
with open("data/detected_genres.json", "w", encoding="utf-8") as f:
    json.dump(dict(genres_counter), f, ensure_ascii=False, indent=2)

print("\n✅ Saved all detected genres to data/detected_genres.json")
