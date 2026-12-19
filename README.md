# NULLSECT

<p align="center">
  <a href="https://nullsect.netlify.app">nullsect.netlify.app</a>
</p>

<p align="center">
  <a href="https://app.netlify.com/projects/nullsect/deploys"><img src="https://api.netlify.com/api/v1/badges/a78f1ab0-4eda-47ea-ba08-892f4beb5e5e/deploy-status" alt="Netlify Status"></a>
  <img src="https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/Python_3-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React">
  <img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/Netlify-00C7B7?style=for-the-badge&logo=netlify&logoColor=white" alt="Netlify">
</p>

A personal blog: Django + DRF API on a VPS, React + Vite SPA on Netlify.
Posts are written in markdown in a custom admin and rendered as structured
blocks by the frontend.

## Features

- Custom markdown body editor in the admin: write `## headings`, `- lists`,
  fenced code, `> quotes` and `---` rules in a plain textarea; a live preview
  renders the blocks side by side, and on save the markdown is converted to a
  block array the API serves and the frontend renders. No WYSIWYG bloat.
- Custom dark admin theme over Django's own: restyled sidebar, header and
  forms, with the editor embedded as a form widget.
- Read-only public API behind a shared key (`X-API-Key`) with an origin
  check; the key never reaches the browser. A Netlify proxy function injects
  it server-side.
- Automatic read time: `read_time` is computed on save from prose and code
  word counts (200/120 wpm) — no manual field to maintain.
- Tag filtering, a `/posts/home/` bundle endpoint (featured + latest +
  count) and pagination out of the box.

<p align="center">
  <img src="docs/admin-body-editor.png" alt="Markdown body editor in the admin" width="820">
</p>

## Run locally

### Backend

```bash
cd blog-backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # set SECRET_KEY and BLOG_API_KEY, keep DEBUG=True

python manage.py migrate
python manage.py seed_posts        # optional sample content
python manage.py runserver         # API at http://127.0.0.1:8000/api/
```

### Frontend

```bash
cd blog-ui
npm install
cp .env.example .env               # API_PROXY_TARGET=http://127.0.0.1:8000, same BLOG_API_KEY

npm run dev                        # http://127.0.0.1:5173
```

Vite proxies `/api/*` to the backend and injects the key, so the browser
never sees it.

### Admin

With the backend running, open `http://127.0.0.1:8000/admin/` (after
`python manage.py createsuperuser`). The post editor has the markdown body
editor from the screenshot above.

## License

[MIT](LICENSE)
