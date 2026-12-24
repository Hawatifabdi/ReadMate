from flask import Flask


def create_app():
    app = Flask(__name__, static_folder="static", static_url_path="/static")
    app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload/request limit

    from app.routes import bp
    app.register_blueprint(bp)

    @app.get("/")
    def home():
        return app.send_static_file("index.html")

    @app.errorhandler(413)
    def too_large(_error):
        return {"error": "The file is larger than 10 MB. / Faili ni kubwa kuliko MB 10."}, 413

    return app
