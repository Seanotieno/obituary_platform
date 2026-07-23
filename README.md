# Obituary Management Platform

CAT3 - Web Development II project. A small Flask web app that lets people
submit obituaries, browse a list of them, and view an individual obituary
page that's optimized for search engines and social sharing.

## Tech stack

- **Framework:** Flask (Python)
- **Database:** SQLite (`obituary_platform.db`)
- **Frontend:** Server-rendered HTML (Jinja2), vanilla CSS and JavaScript

I picked Flask over Django because the brief only needed a handful of
routes and one table - Django's project scaffolding (settings.py, apps,
migrations framework) felt like overkill for something this size, and
Flask makes it easier to see the whole request/response flow in one place.

## Project structure

```
obituary_platform/
├── app.py                  # entry point, registers blueprints, starts the server
├── db.py                   # SQLite connection helper + init_db()
├── schema.sql               # CREATE TABLE statement for `obituaries`
├── submit_obituary.py       # Task 3/4: form route + validation + insert logic
├── view_obituaries.py       # Task 5/6: listing, pagination, detail page, sitemap
├── requirements.txt
├── templates/
│   ├── base.html             # shared layout + SEO meta tag blocks
│   ├── obituary_form.html
│   ├── view_obituaries.html
│   └── obituary_detail.html
└── static/
    ├── css/style.css
    └── js/validate.js
```

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app (this also creates `obituary_platform.db` and the
   `obituaries` table automatically on first run, via `init_db()`):
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000/` in a browser.

If you'd rather create the database by hand instead of letting `init_db()`
do it:
```bash
sqlite3 obituary_platform.db < schema.sql
```

## Routes

| Route | Method | Purpose |
|---|---|---|
| `/` | GET | redirects to `/view_obituaries` |
| `/submit_obituary` | GET | shows the submission form |
| `/submit_obituary` | POST | validates and inserts a new obituary |
| `/view_obituaries` | GET | paginated table of all obituaries |
| `/obituary/<slug>` | GET | single obituary page with full SEO tags |
| `/sitemap.xml` | GET | auto-generated XML sitemap |

## Design decisions worth explaining

- **Slugs:** generated from the name (`john-mwangi`) and, if that would
  collide, the row's own `id` gets appended (`john-mwangi-14`). The row
  is inserted first so I have the auto-increment id available, then the
  slug column gets updated in a second query.
- **Validation happens twice.** JavaScript (`validate.js`) catches
  mistakes immediately in the browser so the user doesn't have to
  round-trip to the server for something like a missing field. But
  `submit_obituary.py` re-validates everything server-side too, because
  JS can be disabled or the form can be bypassed entirely (Postman,
  curl, etc.) - the database has to be protected either way.
- **SEO tags are built where the data is fetched**, in
  `view_obituaries.obituary_detail()`, and passed into the template as
  variables (`meta_title`, `meta_description`, `canonical_url`) rather
  than hard-coded in the HTML, since each obituary needs its own title,
  description, and Open Graph tags.
- **Meta description** is truncated to ~155 characters on a word
  boundary, matching roughly what Google actually displays in search
  results.
- **Sitemap is generated from the database on every request** instead
  of being a static file, so it can never go stale as new obituaries
  get added.

## Testing performed (Task 7)

- Submitted several sample obituaries through the form and confirmed
  each row appeared correctly in `obituary_platform.db`.
- Confirmed `/view_obituaries` displays the inserted rows and that
  pagination correctly moves between pages once more than 5 obituaries
  exist.
- Edge cases tried: empty required fields, date of death before date
  of birth, date of death in the future, obituary content under 20
  characters, and submitting the same name twice (to check the slug
  collision handling).
- Checked page source on an obituary detail page to confirm the title
  tag, meta description, Open Graph tags, canonical link, and the
  schema.org JSON-LD block all render with the correct per-obituary
  values.
- Tested in Chrome and Firefox to check for cross-browser layout
  differences; none found.

## Known limitations / possible next steps

- No authentication - anyone can submit an obituary. A real deployment
  would need at minimum a moderation step before an obituary goes live.
- No image upload for a photo of the deceased, which would strengthen
  the Open Graph preview (`og:image`).
- `app.secret_key` is a placeholder and must be replaced with a real
  secret before any kind of deployment.
