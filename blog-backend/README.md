# NULLSECT Blog Backend

Django + Django REST Framework API serving everything the `blog-ui` frontend needs.
The frontend (`blog-ui/`) is untouched; this backend mirrors its data contract exactly.

## Data contract (mirrors `blog-ui/src/data/posts.jsx`)

- **Post** — `slug`, `title`, `tag`, `date`, `read_time`, `excerpt`, plus `body`
  (array of blocks `{t: h2|p|ul|pre|quote|hr}` rendered by `PostPage.jsx`).
  `read_time` is **computed automatically** from `body` on every save
  (see [Reading time](#reading-time)) and cannot be set by hand.
- **Tag** — `slug` + `label` (powers the filter bar in `Posts.jsx` and the
  `tagLabel` map).

## Setup

```powershell
cd blog-backend
pip install -r requirements.txt
copy .env.example .env               # then edit .env and set SECRET_KEY
python manage.py migrate
python manage.py seed_posts          # imports the 6 posts from the frontend
python manage.py createsuperuser     # optional, for /admin/
python manage.py runserver           # http://127.0.0.1:8000
```

Generate a secret key with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Configuration (.env)

Everything environment-specific lives in `.env`, which is gitignored. `.env.example`
is the committed template. Settings read it via `python-dotenv` at startup.

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Django signing key. **Required** — startup fails without it. | none |
| `DEBUG` | Debug mode (`True`/`False`) | `False` |
| `ALLOWED_HOSTS` | Comma-separated hostnames | `localhost,127.0.0.1` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated origins allowed to call the API | `http://localhost:5173,http://127.0.0.1:5173` |
| `DB_ENGINE` | Database backend; blank = SQLite | SQLite |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | Database connection | `db.sqlite3` |

Never commit `.env`, `db.sqlite3`, or `__pycache__/` — all are in `.gitignore`.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/posts/` | Published posts, newest first. Filter: `?tag=<slug>`. Paginated (20/page). |
| GET | `/api/posts/{slug}/` | Full post incl. `body` blocks. |
| GET | `/api/posts/home/` | `{featured, latest[3], total}` — one-shot payload for Home.jsx. |
| GET | `/api/tags/` | All tags (filter bar). |
| GET | `/api/tags/{slug}/` | One tag. |
| GET | `/api/tags/{slug}/posts/` | Posts of a tag. |
| GET/POST/PATCH/DELETE | `/admin/` | Django admin content management (via superuser). |

List responses deliberately omit `body` (cards don't need it):

```json
[{"slug": "arch-linux-ricing-first-week", "title": "...", "tag": "linux",
  "date": "2026-11-28", "read_time": "2 min", "excerpt": "..."}]
```

## Reading time

`Post.read_time` is derived, never entered. `blog_api/reading_time.py` counts
the body and `Post.save()` writes the result, so it stays correct for the
admin, the API, the shell, fixtures and `seed_posts`.

- Prose (`p`, `quote`, `h2`, list items) is read at **200 wpm**.
- Code (`pre` blocks) is read at **120 wpm**, because people read code line by
  line rather than in a flow.
- Headings and rules carry almost no load; images and unknown blocks are
  ignored.
- The total is rounded **up** to a whole minute, with a floor of 1.

It accepts either form, so it works before and after the markdown editor
converts a draft:

```python
from blog_api.reading_time import format_read_time, word_counts

format_read_time([{"t": "p", "v": "..."}])   # block array -> "4 min"
format_read_time("## Heading\n\nsome text")  # markdown    -> "1 min"
word_counts(body)  # {"prose_words": 214, "code_words": 29, "minutes": 2}
```

`read_time` is excluded from `PostAdminForm` and marked read-only in
`PostDetailSerializer`, so a client cannot overwrite it.

## Frontend mapping (for the future wiring)

- `Home.jsx` → `GET /api/posts/home/` (featured, latest, count)
- `Posts.jsx` → `GET /api/posts/?tag=...` + `GET /api/tags/`
- `PostPage.jsx` → `GET /api/posts/{slug}/`
- Field rename at wiring time: API `read_time` → frontend `readTime`
  (or add a serializer rename when the switch happens).

## Management

- `python manage.py seed_posts` is idempotent — safe to re-run.
- New posts: add via `/admin/` or extend `seed_posts.py`.

In production, static files (the admin theme, body-editor JS) are served by
`whitenoise` with hashed, compressed storage. Run `python manage.py collectstatic`
after deploying. See `../deploy/README.md` for the full server setup.
