import json

def filter_by_genre(sp, tracks, selected_genre):
    """
    מסנן רשימת שירים לפי ז'אנר נבחר על בסיס הז'אנרים של האמנים.
    אם נבחר 'freestyle', מוחזר כל המידע ללא סינון.
    """
    if selected_genre == "freestyle":
        return tracks

    with open("data/party_genres.json", "r", encoding="utf-8") as f:
        genre_map = json.load(f)

    allowed = genre_map.get(selected_genre, [])
    filtered = []

    for t in tracks:
        try:
            artist_id = t["artists"][0]["id"]
            artist_info = sp.artist(artist_id)
            artist_genres = [g.lower() for g in artist_info.get("genres", [])]

            # בדיקה אם אחד מהז'אנרים המורשים נמצא בז'אנרים של האמן
            if any(a in g for a in allowed for g in artist_genres):
                filtered.append(t)
        except Exception:
            continue

    return filtered
