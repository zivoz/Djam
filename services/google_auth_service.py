import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2 import id_token
from google.auth.transport import requests

# ההרשאות שנבקש מהמשתמש
SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile"
]

def authenticate_google():
    """
    הפעלת התחברות OAuth של גוגל (Sign in with Google)
    ומחזירה את פרטי המשתמש המחובר.
    """
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    CLIENT_SECRET = os.path.join(BASE_DIR, "secrets", "google_oauth.json")

    if not os.path.exists(CLIENT_SECRET):
        raise FileNotFoundError(f"❌ לא נמצא הקובץ: {CLIENT_SECRET}")

    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
    creds = flow.run_local_server(port=0)

    # מפענחים את ה-ID Token (שהוא מחרוזת JWT)
    request = requests.Request()
    idinfo = id_token.verify_oauth2_token(creds.id_token, request)

    print("\n✅ Logged in successfully!")
    print("📧 Email:", idinfo.get("email"))
    print("👤 Name:", idinfo.get("name"))
    print("🖼️ Picture:", idinfo.get("picture"))

    return idinfo


if __name__ == "__main__":
    authenticate_google()
