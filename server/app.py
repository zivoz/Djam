from flask import Flask
from flask_cors import CORS
from logic.event_manager import EventManager

global_manager = EventManager()

def create_app():
    app = Flask(__name__)
    CORS(app)

    from server.routes.event_routes import event_bp
    app.register_blueprint(event_bp, url_prefix="/api/events")

    @app.route("/")
    def home():
        return {"status": "DJam Server is running!"}

    return app


if __name__ == "__main__":
    print("🚀 Starting DJam Flask server...")
    app = create_app()
    app.run(host="0.0.0.0", port=8080, debug=True)
