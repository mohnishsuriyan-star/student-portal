# SaraConnect — AI Powered Freshers Portal

A modern Flask + Bootstrap portal for Saranathan College of Engineering freshers. It includes a responsive glassmorphism UI, student registration, event registration, dashboard, admin event management, searchable directories, a timetable, dark mode, and a Gemini-ready AI assistant.

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and update values.
4. Run: `python app.py`
5. Visit `http://127.0.0.1:5000`.

The default local database is SQLite for a zero-config start. Tables and sample portal data are created automatically on first run.

## MySQL

Create the database with `mysql -u root -p < schema.sql`, then set:

`DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost/saraconnect`

## Gemini

Add `GEMINI_API_KEY` to `.env`. The `POST /api/chat` route uses `google-genai` and `gemini-2.0-flash` by default. Without a key, the portal provides a helpful local fallback response. Never expose the API key in frontend JavaScript.

## Admin

Navigate to `/admin/login`. Local development defaults are `admin` / `admin123`; set `ADMIN_USERNAME` and `ADMIN_PASSWORD` as environment variables before deployment. The panel can publish and delete events, and view students and registrations.

## Deploy on Render

1. Push this folder to GitHub.
2. Create a **Web Service** on Render and connect the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add `SECRET_KEY`, `DATABASE_URL`, `GEMINI_API_KEY`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` under Environment.
6. Use a managed MySQL database and set its connection URL in `DATABASE_URL`.

## Content note

The portal’s department/facility terminology and institutional framing draw from the public Saranathan College website. Sample events, faculty entries, clubs, testimonials and statistics are demonstration content and should be replaced by administrators with verified campus data.
