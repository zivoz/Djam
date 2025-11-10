import time
from spotipy.exceptions import SpotifyException
from services.spotify_auth_service import authenticate_spotify


def build_party_playlist():
    """
    גרסה יציבה יותר: שואבת פיצ'רים לכל שיר בנפרד (למניעת שגיאות 403).
    בונה פלייליסט חדש לפי energy / danceability / valence / tempo.
    """
    print("🔗 Connecting to Spotify...")
    sp = authenticate_spotify()

    user = sp.current_user()
    user_id = user["id"]
    print(f"\n✅ Connected as {user.get('display_name')} ({user_id})")

    # שלב 1: קריאת הפלייליסטים
    print("\n📀 Fetching your playlists...")
    playlists = sp.current_user_playlists(limit=10)
    all_tracks = []

    for p in playlists["items"]:
        print(f"➡️  {p['name']} ({p['tracks']['total']} tracks)")
        try:
            tracks = sp.playlist_tracks(p["id"], limit=50)["items"]
            for t in tracks:
                track = t.get("track")
                if track and track.get("id"):
                    all_tracks.append(track)
        except SpotifyException as e:
            print(f"⚠️  Could not fetch tracks for playlist {p['name']}: {e}")
        time.sleep(0.1)

    print(f"\n🎵 Found {len(all_tracks)} tracks total.")
    if not all_tracks:
        print("❌ No tracks found — aborting.")
        return

    # שלב 2: ניתוח הפיצ'רים - אחד אחד
    print("🔍 Analyzing audio features (per track)...")
    features = []
    valid_tracks = []
    errors = 0

    for idx, t in enumerate(all_tracks):
        tid = t.get("id")
        if not tid:
            continue
        try:
            feat = sp.audio_features([tid])[0]
            if feat:
                features.append(feat)
                valid_tracks.append(t)
            else:
                print(f"⚠️  No features for {t['name']}")
        except SpotifyException as e:
            if "403" in str(e):
                errors += 1
                print(f"🚫 Skipping {t['name']} (403 Forbidden)")
                continue
            else:
                print(f"⚠️  SpotifyException for {t['name']}: {e}")
                continue
        except Exception as e:
            print(f"⚠️  Error for {t['name']}: {e}")
            continue

        if idx % 25 == 0 and idx > 0:
            print(f"   Processed {idx}/{len(all_tracks)} tracks...")
        time.sleep(0.1)

    if not features:
        print("❌ No audio features retrieved — cannot build playlist.")
        return

    print(f"✅ Got features for {len(features)} tracks ({errors} skipped).")

    # שלב 3: דירוג לפי אלגוריתם DJam
    scored_tracks = []
    for t, f in zip(valid_tracks, features):
        if not f:
            continue
        energy = f.get("energy", 0)
        dance = f.get("danceability", 0)
        valence = f.get("valence", 0)
        tempo = f.get("tempo", 120) / 200  # נורמליזציה
        score = (0.4 * energy) + (0.3 * dance) + (0.2 * valence) + (0.1 * tempo)
        scored_tracks.append((score, t["name"], t["artists"][0]["name"], t["id"]))

    scored_tracks.sort(reverse=True, key=lambda x: x[0])

    print("\n🔥 Top 10 tracks for your party:")
    for s in scored_tracks[:10]:
        print(f"   {s[1]} – {s[2]} (score={s[0]:.2f})")

    # שלב 4: יצירת הפלייליסט
    print("\n🎉 Creating 'DJam Auto Party Mix' playlist...")
    new_playlist = sp.user_playlist_create(
        user_id,
        name="DJam Auto Party Mix",
        public=False,
        description="Automatically generated party playlist by DJam 🎶"
    )

    top_uris = [f"spotify:track:{s[3]}" for s in scored_tracks[:30]]
    try:
        sp.playlist_add_items(new_playlist["id"], top_uris)
        print(f"✅ Playlist created successfully!")
        print(f"🔗 Link: {new_playlist['external_urls']['spotify']}")
    except Exception as e:
        print(f"⚠️  Failed to add tracks: {e}")

    print("\n🎊 DJam party playlist generation complete!")


if __name__ == "__main__":
    build_party_playlist()
