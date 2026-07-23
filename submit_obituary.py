"""
submit_obituary.py
Handles Task 3 (form) and Task 4 (backend submission logic).

GET  /submit_obituary  -> renders obituary_form.html
POST /submit_obituary  -> validates + inserts a new obituary row
"""

import re
import sqlite3
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash

from db import get_db_connection

submit_bp = Blueprint("submit_obituary", __name__)


def slugify(name, obituary_id=None):
    """
    Turns a name into a URL-friendly slug, e.g. 'John K. Mwangi' -> 'john-k-mwangi'.
    If obituary_id is given, it's appended so two people with the same name
    never collide on the UNIQUE slug constraint (e.g. 'john-mwangi-14').
    """
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)   # strip punctuation
    slug = re.sub(r"[\s-]+", "-", slug)        # collapse whitespace/dashes
    slug = slug.strip("-")
    if obituary_id is not None:
        slug = f"{slug}-{obituary_id}"
    return slug


def validate_submission(form):
    """
    Server-side validation. The form already has JS validation (Task 3),
    but that can be bypassed (disabled JS, curl, Postman, etc.), so the
    real checks have to live here too.
    Returns a list of error strings - empty list means the data is clean.
    """
    errors = []

    name = form.get("name", "").strip()
    dob = form.get("date_of_birth", "").strip()
    dod = form.get("date_of_death", "").strip()
    content = form.get("content", "").strip()
    author = form.get("author", "").strip()

    if not name or len(name) > 100:
        errors.append("Name is required and must be under 100 characters.")

    if not author or len(author) > 100:
        errors.append("Author name is required and must be under 100 characters.")

    if len(content) < 20:
        errors.append("Obituary content must be at least 20 characters long.")

    # Date parsing / logic checks
    try:
        dob_parsed = datetime.strptime(dob, "%Y-%m-%d").date()
        dod_parsed = datetime.strptime(dod, "%Y-%m-%d").date()

        if dob_parsed > dod_parsed:
            errors.append("Date of birth cannot be after date of death.")
        if dod_parsed > datetime.today().date():
            errors.append("Date of death cannot be in the future.")
    except ValueError:
        errors.append("Dates must be valid and in YYYY-MM-DD format.")

    return errors


@submit_bp.route("/submit_obituary", methods=["GET", "POST"])
def submit_obituary():
    if request.method == "GET":
        return render_template("obituary_form.html")

    # --- POST: process the submitted form ---
    errors = validate_submission(request.form)
    if errors:
        # Re-render the form with the errors and whatever the user typed,
        # so they don't have to start over from scratch.
        return render_template("obituary_form.html", errors=errors, form_data=request.form)

    name = request.form["name"].strip()
    dob = request.form["date_of_birth"].strip()
    dod = request.form["date_of_death"].strip()
    content = request.form["content"].strip()
    author = request.form["author"].strip()

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Insert first with a temporary slug so we get the auto-increment id,
        # then patch the slug to include that id and re-save. Guarantees
        # uniqueness even for two obituaries submitted with an identical name.
        temp_slug = slugify(name) + "-tmp"
        cursor.execute(
            """INSERT INTO obituaries (name, date_of_birth, date_of_death, content, author, slug)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, dob, dod, content, author, temp_slug),
        )
        new_id = cursor.lastrowid
        final_slug = slugify(name, new_id)
        cursor.execute("UPDATE obituaries SET slug = ? WHERE id = ?", (final_slug, new_id))

        conn.commit()

    except sqlite3.IntegrityError as e:
        # e.g. UNIQUE constraint somehow still violated
        return render_template(
            "obituary_form.html",
            errors=[f"Could not save obituary due to a data conflict: {e}"],
            form_data=request.form,
        )
    except sqlite3.Error as e:
        # Any other DB-level failure (locked db, disk issue, etc.)
        return render_template(
            "obituary_form.html",
            errors=[f"A database error occurred: {e}. Please try again."],
            form_data=request.form,
        )
    finally:
        if conn:
            conn.close()

    flash(f"Obituary for {name} was submitted successfully.")
    return redirect(url_for("view_obituaries.obituary_detail", slug=final_slug))
