import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv


# טוען את משתני הסביבה מקובץ .env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))


def authenticate_spotify():
    """
    מבצע התחברות OAuth אמיתית לחשבון Spotify שלך ומחזיר אובייקט Spotify פעיל.
    """
    # ההרשאות שנבקש מהמשתמש (scopes)
    scope = (
    "user-read-private "
    "user-read-email "
    "playlist-read-private "
    "playlist-read-collaborative "
    "user-library-read "
    "user-read-playback-state "
    "user-modify-playback-state "
    "user-top-read "
    "ugc-image-upload "
    "playlist-modify-public "
    "playlist-modify-private"
)


    # יצירת אובייקט SpotifyOAuth
    sp_oauth = SpotifyOAuth(
        client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        redirect_uri="http://127.0.0.1:8080/callback",  # ✅ תואם לדרישה החדשה של Spotify
        scope=scope,
        cache_path=os.path.join(os.path.dirname(__file__), ".spotifycache")
    )

    print("🔗 Connecting to Spotify...")

    # בקשת גישה – פותחת דפדפן להתחברות
    token_info = sp_oauth.get_access_token(as_dict=True)

    # יצירת אובייקט Spotify פעיל
    sp = spotipy.Spotify(auth=token_info["access_token"])

    # בדיקת התחברות והצגת פרטי המשתמש
    profile = sp.current_user()
    print("\n✅ Spotify connected successfully!")
    print("🎧 Logged in as:", profile.get("display_name", "Unknown"))
    print("📀 ID:", profile.get("id"))
    print("📩 Email:", profile.get("email"))
    print("🌍 Country:", profile.get("country"))

    return sp

if __name__ == "__main__":
    try:
        authenticate_spotify()
    except Exception as e:
        print("❌ Spotify authentication failed:", e)
