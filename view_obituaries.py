"""
view_obituaries.py
Handles Task 5 (retrieval + display) and most of Task 6 (SEO/social tags),
since the per-obituary meta tags have to be generated where the data is fetched.

GET /view_obituaries          -> paginated table of all obituaries
GET /obituary/<slug>          -> single obituary page with full SEO/OG tags
GET /sitemap.xml              -> XML sitemap for search engines
"""

from flask import Blueprint, render_template, request, abort, Response, url_for

from db import get_db_connection

view_bp = Blueprint("view_obituaries", __name__)

PER_PAGE = 5  # small on purpose so pagination is actually visible while testing


@view_bp.route("/view_obituaries")
def view_obituaries():
    # Pagination: read page number from query string, default to 1
    try:
        page = int(request.args.get("page", 1))
        if page < 1:
            page = 1
    except ValueError:
        page = 1

    conn = get_db_connection()
    total = conn.execute("SELECT COUNT(*) FROM obituaries").fetchone()[0]
    total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)  # ceiling division
    page = min(page, total_pages)

    offset = (page - 1) * PER_PAGE
    obituaries = conn.execute(
        """SELECT id, name, date_of_birth, date_of_death, author, submission_date, slug
           FROM obituaries
           ORDER BY submission_date DESC
           LIMIT ? OFFSET ?""",
        (PER_PAGE, offset),
    ).fetchall()
    conn.close()

    return render_template(
        "view_obituaries.html",
        obituaries=obituaries,
        page=page,
        total_pages=total_pages,
    )


@view_bp.route("/obituary/<slug>")
def obituary_detail(slug):
    conn = get_db_connection()
    obituary = conn.execute("SELECT * FROM obituaries WHERE slug = ?", (slug,)).fetchone()
    conn.close()

    if obituary is None:
        abort(404)

    # --- Task 6: build the dynamic SEO bits for this specific obituary ---
    # Meta description: first ~155 chars of content, the length search engines
    # actually display, cut on a word boundary so it doesn't end mid-word.
    raw_description = obituary["content"].strip().replace("\n", " ")
    if len(raw_description) > 155:
        meta_description = raw_description[:155].rsplit(" ", 1)[0] + "..."
    else:
        meta_description = raw_description

    meta_title = f"{obituary['name']} ({obituary['date_of_birth']} - {obituary['date_of_death']}) | Obituary"
    canonical_url = url_for("view_obituaries.obituary_detail", slug=slug, _external=True)

    return render_template(
        "obituary_detail.html",
        obituary=obituary,
        meta_title=meta_title,
        meta_description=meta_description,
        canonical_url=canonical_url,
    )


@view_bp.route("/sitemap.xml")
def sitemap():
    """
    Task 6, last step: generate an XML sitemap listing every obituary page
    plus the main static pages, so it stays in sync with the database
    instead of being hand-maintained.
    """
    conn = get_db_connection()
    slugs = conn.execute("SELECT slug, submission_date FROM obituaries").fetchall()
    conn.close()

    pages = [
        {"loc": url_for("submit_obituary.submit_obituary", _external=True), "lastmod": None},
        {"loc": url_for("view_obituaries.view_obituaries", _external=True), "lastmod": None},
    ]
    for row in slugs:
        pages.append(
            {
                "loc": url_for("view_obituaries.obituary_detail", slug=row["slug"], _external=True),
                "lastmod": row["submission_date"],
            }
        )

    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages:
        xml_parts.append("  <url>")
        xml_parts.append(f"    <loc>{p['loc']}</loc>")
        if p["lastmod"]:
            xml_parts.append(f"    <lastmod>{str(p['lastmod'])[:10]}</lastmod>")
        xml_parts.append("  </url>")
    xml_parts.append("</urlset>")

    return Response("\n".join(xml_parts), mimetype="application/xml")
