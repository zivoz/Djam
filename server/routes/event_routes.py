from flask import Blueprint, request, jsonify
from logic.event_manager import EventManager

# יוצרים Blueprint בשם event_bp
event_bp = Blueprint("event_bp", __name__)

# מנהל אירועים חדש (אפשר בהמשך לשתף אותו עם ה-GUI)
manager = EventManager()


@event_bp.route("/create", methods=["POST"])
def create_event():
    """יוצר אירוע חדש"""
    data = request.get_json() or {}
    host_name = data.get("host_name", "Host")
    mode = data.get("mode", "genres")

    host = manager.create_user(host_name, role="host")
    event = manager.create_event(host, mode=mode)
    return jsonify({"code": event.code, "host": host.name})


@event_bp.route("/join", methods=["POST"])
def join_event():
    """משתתף מצטרף לאירוע"""
    data = request.get_json() or {}
    user_name = data.get("user_name")
    code = str(data.get("code"))

    if not user_name or not code:
        return jsonify({"error": "Missing name or code"}), 400

    try:
        user = manager.join_event(user_name, code)
        event = manager.find_event_by_code(code)
        manager.rebuild_queue(event)
        return jsonify({
            "status": "joined",
            "user": user.name,
            "code": code,
            "queue_length": len(event.queue)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400
