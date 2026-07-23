"""
app.py
Entry point for the obituary management platform (CAT3 - Web Dev II).

Framework: Flask
Database:  SQLite (obituary_platform.db)

Run with:
    python app.py
Then visit http://127.0.0.1:5000/
"""

from flask import Flask, redirect, url_for

from db import init_db
from submit_obituary import submit_bp
from view_obituaries import view_bp

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deploying"  # needed for flash() messages

# Register the two blueprints - keeps submission logic and retrieval logic
# in their own files instead of one giant app.py.
app.register_blueprint(submit_bp)
app.register_blueprint(view_bp)


@app.route("/")
def index():
    # No dedicated homepage was required by the brief, so just send
    # visitors straight to the obituary listing.
    return redirect(url_for("view_obituaries.view_obituaries"))


@app.errorhandler(404)
def not_found(e):
    return "Obituary not found.", 404


if __name__ == "__main__":
    init_db()  # creates obituary_platform.db + obituaries table if missing
    app.run(debug=True)
