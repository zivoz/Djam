import customtkinter as ctk
from tkinter import messagebox
import tkinter.simpledialog as sd
import io
import threading
import requests
import json
from PIL import Image, ImageTk

from logic.event_manager import EventManager
from services.google_auth_service import authenticate_google
from services.spotify_auth_service import authenticate_spotify


# ============================================================
# מסך פתיחה - Google OAuth
# ============================================================
class WelcomeScreen(ctk.CTkFrame):
    """מסך פתיחה – התחברות אמיתית עם גוגל."""

    def __init__(self, master, app, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app

        self.title_label = ctk.CTkLabel(self, text="DJam", font=("Segoe UI", 36, "bold"))
        self.title_label.pack(pady=(100, 10))

        self.subtitle_label = ctk.CTkLabel(
            self,
            text="Smart party music from your guests' taste",
            font=("Segoe UI", 14),
        )
        self.subtitle_label.pack(pady=(0, 40))

        self.user_image_label = ctk.CTkLabel(self, text="")
        self.user_image_label.pack(pady=5)

        self.google_btn = ctk.CTkButton(
            self,
            text="Continue with Google",
            width=250,
            height=40,
            command=self.start_google_login_thread,
        )
        self.google_btn.pack(pady=15)

        self.status_label = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray")
        self.status_label.pack(pady=5)

    def start_google_login_thread(self):
        self.status_label.configure(text="🔄 Signing in...")
        threading.Thread(target=self.on_google_login, daemon=True).start()

    def on_google_login(self):
        try:
            user_info = authenticate_google()
            self.app.current_user_google = user_info

            name = user_info.get("name", "Unknown User")
            pic_url = user_info.get("picture")

            def update_ui():
                self.status_label.configure(text=f"✅ Signed in as {name}")

                if pic_url:
                    try:
                        resp = requests.get(pic_url, timeout=5)
                        img = Image.open(io.BytesIO(resp.content))
                        img = img.resize((80, 80))
                        photo = ImageTk.PhotoImage(img)
                        self.user_image_label.configure(image=photo, text="")
                        self.user_image_label.image = photo
                    except Exception:
                        pass

                self.app.show_screen("mode_select")

            self.app.after(0, update_ui)
        except Exception as e:
            self.app.after(0, lambda: self.status_label.configure(text=f"❌ Error: {e}"))


# ============================================================
# מסך בחירת מצב (Create / Join)
# ============================================================
class ModeSelectScreen(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app
        self.spotify_connected = False

        title = ctk.CTkLabel(self, text="How do you want to start?", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(70, 30))

        self.spotify_btn = ctk.CTkButton(
            self,
            text="🎵 Connect Spotify",
            width=230,
            command=self.on_spotify_connect
        )
        self.spotify_btn.pack(pady=10)

        ctk.CTkButton(self, text="🎉 Create Party", width=230, command=self.on_create_party).pack(pady=10)
        ctk.CTkButton(self, text="🔑 Join Party", width=230, command=self.on_join_party).pack(pady=10)
        ctk.CTkButton(self, text="Back", width=100, command=lambda: self.app.show_screen("welcome")).pack(pady=40)

    def on_spotify_connect(self):
        try:
            self.spotify_btn.configure(text="Connecting...", state="disabled")
            sp = authenticate_spotify()
            self.app.spotify_client = sp
            user = sp.current_user()
            name = user.get("display_name", "Unknown")
            self.spotify_btn.configure(text=f"✅ Connected: {name}", state="disabled")
            self.spotify_connected = True
        except Exception as e:
            self.spotify_btn.configure(text=f"❌ Error – try again", state="normal")
            print("Spotify error:", e)

    def on_create_party(self):
        if not self.spotify_connected:
            messagebox.showinfo("Spotify Required", "Please connect your Spotify account first.")
            return
        self.app.show_screen("genre_cover")

    def on_join_party(self):
        code = sd.askstring("Join Party", "Enter 5-digit party code:")
        if not code:
            return
        try:
            user = self.app.manager.join_event("Guest", code)
            self.app.current_user = user
            self.app.event = self.app.manager.find_event_by_code(code)
            self.app.show_screen("guest_home")
        except Exception as e:
            messagebox.showerror("Error", f"Cannot join party: {e}")


# ============================================================
# מסך הגדרת מסיבה (בחירת ז'אנר אמיתי)
# ============================================================
class GenreCoverScreen(ctk.CTkFrame):
    COVERS = ["Sunset", "Neon", "Minimal", "Retro"]

    def __init__(self, master, app, **kwargs):
        
        super().__init__(master, **kwargs)
        self.app = app
        self.mode_var = ctk.StringVar(value="genres")
        self.genre_var = ctk.StringVar(value="freestyle")
        self.cover_var = ctk.StringVar(value=self.COVERS[0])

        title = ctk.CTkLabel(self, text="Set up your party", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(40, 10))

        # טעינת הז'אנרים מהקובץ
        try:
            with open("data/party_genres.json", "r", encoding="utf-8") as f:
                self.available_genres = list(json.load(f).keys())
        except Exception:
            self.available_genres = ["freestyle"]

        # מצב (ז'אנרים או חופשי)
        mode_frame = ctk.CTkFrame(self)
        mode_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(mode_frame, text="Mode", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=10, pady=(10, 5))
        ctk.CTkRadioButton(mode_frame, text="Genres Mode", variable=self.mode_var, value="genres").pack(anchor="w", padx=20, pady=2)
        ctk.CTkRadioButton(mode_frame, text="Free Style", variable=self.mode_var, value="free").pack(anchor="w", padx=20, pady=(2, 10))

        # בחירת ז'אנר אחד
        # בחירת ז'אנרים
        genres_frame = ctk.CTkFrame(self)
        genres_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(genres_frame, text="Preferred genres", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=10, pady=(10, 5))

        self.genre_vars = {}
        for g in ["Pop", "Rock", "Hip-Hop", "Dance", "Electronic", "Latin", "Mizrahi"]:
            var = ctk.BooleanVar(value=False)
            chk = ctk.CTkCheckBox(genres_frame, text=g, variable=var)
            chk.pack(anchor="w", padx=20, pady=2)
            self.genre_vars[g] = var

        # בחירת cover
        cover_frame = ctk.CTkFrame(self)
        cover_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(cover_frame, text="Party cover", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=10, pady=(10, 5))
        for c in self.COVERS:
            ctk.CTkRadioButton(cover_frame, text=c, variable=self.cover_var, value=c).pack(anchor="w", padx=20, pady=2)

        # כפתורים
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(fill="x", padx=20, pady=20)
        ctk.CTkButton(btn_frame, text="Back", width=100, command=lambda: self.app.show_screen("mode_select")).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Start Party", width=180, command=self.on_start_party).pack(side="right", padx=5)

    
    def refresh_view(self):
        """טוען מחדש את רשימת הז'אנרים בכל פעם שנכנסים למסך"""
        try:
            with open("data/party_genres.json", "r", encoding="utf-8") as f:
                genres_data = json.load(f)
                new_genres = list(genres_data.keys())

                # עדכון הרשימה בתפריט אם יש שינוי
                if new_genres != self.available_genres:
                    self.available_genres = new_genres
                    self.genre_dropdown.configure(values=self.available_genres)
                    print("🔄 Genre list refreshed:", self.available_genres)
        except Exception as e:
            print("⚠️ Failed to refresh genres:", e)


    def on_start_party(self):
        mode = self.mode_var.get()
        selected_genres = [g for g, v in self.genre_vars.items() if v.get()]
        cover = self.cover_var.get()

        if mode == "genres" and not selected_genres:
            if not messagebox.askyesno("No genres selected", "You didn't select any genres.\nContinue anyway?"):
                return

        # יצירת Host ואירוע חדש
        host = self.app.manager.create_user("Host", role="host")
        self.app.manager.connect_spotify(host)

        event = self.app.manager.create_event(host=host, mode=mode)
        event.selected_genres = selected_genres
        event.cover = cover


        # בניית תור ראשוני
        self.app.manager.rebuild_queue(event)

        # עדכון תצוגת הסטטוס עם כמות השירים
        try:
            self.app.queue_status.set(f"{len(event.queue)} songs in queue 🎵")
        except Exception:
            self.app.queue_status.set("🎵 Queue built successfully!")

        # שמירת האירוע הנוכחי באפליקציה
        self.app.event = event
        self.app.current_user = host

        # מעבר למסך הבית של המארח
        self.app.show_screen("host_home")



# ============================================================
# מסך הבית למארח
# ============================================================
class HostHomeScreen(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app

        # כותרת
        ctk.CTkLabel(self, text="Host Home", font=("Segoe UI", 22, "bold")).pack(pady=30)

        # כפתורים עיקריים
        ctk.CTkButton(self, text="👥 Participants", width=200,
                      command=lambda: self.app.show_screen("participants")).pack(pady=5)
        ctk.CTkButton(self, text="🎵 Playlist", width=200,
                      command=lambda: self.app.show_screen("playlist")).pack(pady=5)
        ctk.CTkButton(self, text="⚙️ Settings", width=200,
                      command=lambda: self.app.show_screen("settings")).pack(pady=5)

        # תווית מצב התור
        self.queue_label = ctk.CTkLabel(
            self,
            textvariable=self.app.queue_status,
            font=("Segoe UI", 14)
        )
        self.queue_label.pack(pady=(20, 10))

        # כפתור חזרה
        ctk.CTkButton(self, text="Back", width=100,
                      command=lambda: self.app.show_screen("mode_select")).pack(pady=40)

# ============================================================
# שלדים למסכים נוספים
# ============================================================
class PlaylistScreen(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="Playlist (Demo)", font=("Segoe UI", 20)).pack(pady=30)
        ctk.CTkButton(self, text="Back", command=lambda: app.show_screen("host_home")).pack(pady=20)


class SettingsScreen(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="Settings (Demo)", font=("Segoe UI", 20)).pack(pady=30)
        ctk.CTkButton(self, text="Back", command=lambda: app.show_screen("host_home")).pack(pady=20)


class ParticipantsScreen(ctk.CTkFrame):
    def __init__(self, master, app, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="Participants (Demo)", font=("Segoe UI", 20)).pack(pady=30)
        ctk.CTkButton(self, text="Back", command=lambda: app.show_screen("host_home")).pack(pady=20)


# ============================================================
# אפליקציה ראשית
# ============================================================
class DjamApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("DJam — Full Flow")
        self.geometry("420x780")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        self.manager = EventManager()
        self.event = None
        self.current_user = None
        self.current_user_google = None
        self.queue_status = ctk.StringVar(value="🎶 No songs in queue yet")

        self.selected_genre = None

        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)

        self.screens = {}
        self._init_screens()
        self.show_screen("welcome")

    def _init_screens(self):
        self.screens["welcome"] = WelcomeScreen(self.container, self)
        self.screens["mode_select"] = ModeSelectScreen(self.container, self)
        self.screens["genre_cover"] = GenreCoverScreen(self.container, self)
        self.screens["host_home"] = HostHomeScreen(self.container, self)
        self.screens["playlist"] = PlaylistScreen(self.container, self)
        self.screens["settings"] = SettingsScreen(self.container, self)
        self.screens["participants"] = ParticipantsScreen(self.container, self)

        for s in self.screens.values():
            s.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_screen(self, name: str):
        screen = self.screens.get(name)
        if not screen:
            return
        screen.tkraise()
        if hasattr(screen, "refresh_view") and callable(screen.refresh_view):
            screen.refresh_view()

    def create_host_and_event(self, mode: str, genres, cover):
        host = self.manager.create_user("Host", role="host")
        self.manager.connect_spotify(host)
        event = self.manager.create_event(host=host, mode=mode)
        setattr(event, "selected_genres", genres)
        setattr(event, "cover", cover)
        self.manager.build_initial_queue(event)
        self.event = event
        self.current_user = host


if __name__ == "__main__":
    app = DjamApp()
    app.mainloop()
