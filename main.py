from logic.event_manager import EventManager


def main():
    manager = EventManager()

    # יצירת Host
    host = manager.create_user("Roi", role="host")
    manager.connect_spotify(host)

    # יצירת אירוע
    event = manager.create_event(host=host, mode="genres")

    # הצטרפות אורחים
    guest1 = manager.join_event("Dana", event.code)
    manager.connect_spotify(guest1)

    guest2 = manager.join_event("Itay", event.code)
    manager.connect_spotify(guest2)

    # בניית תור ראשוני
    manager.build_initial_queue(event)
    manager.show_queue(event)

    # הצעת שיר מצד אורח
    manager.add_suggestion(event, guest1, "Blinding")
    manager.show_queue(event)

    # דיסלייקים → דילוג אוטומטי
    print("\n--- Dislike demo ---")
    manager.toggle_dislike(event, guest1)
    manager.toggle_dislike(event, guest2)  # סביר שיעבור את ה-35%

    # סיום אירוע
    manager.end_event(event)


if __name__ == "__main__":
    main()

