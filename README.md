# 🎬 Videoflix Backend API

## 📌 Description
Videoflix is a video streaming backend built with Django and Django REST
Framework. Users register with email confirmation, log in and watch videos
in 480p, 720p or 1080p. Videos are uploaded in the Django admin; a background
worker automatically creates a thumbnail and converts every video into HLS
streams with FFmpeg. The whole backend runs in Docker containers together
with PostgreSQL and Redis.

**Note:** This repository contains the backend only. The matching frontend is
provided by the Developer Akademie separately here:
[Developer-Akademie-Backendkurs/project.Videoflix](https://github.com/Developer-Akademie-Backendkurs/project.Videoflix).
Clone and run it independently (see the CORS note below for connecting them).

---

## ⚙️ Tech Stack
- Python 3.12 (Docker image `python:3.12-alpine`)
- Django 6.1.3
- Django REST Framework 3.18.3
- djangorestframework-simplejwt 5.5.1 (JWT in HttpOnly cookies)
- django-cors-headers 4.9.0
- Django-RQ 4.2.0 / RQ 3.0.0 (background tasks)
- django-redis 7.0.0 (Redis cache)
- psycopg2-binary 2.9.13 (PostgreSQL)
- argon2-cffi 25.1.0 (Argon2id password hashing)
- FFmpeg (video conversion to HLS)
- Gunicorn 27.0.1 (server inside the container)
- WhiteNoise 6.12.0 (static files)
- python-dotenv 1.2.4
- django-debug-toolbar 8.0.0 (development only)
- django-import-export 4.4.6
- PostgreSQL, Redis
- Docker / Docker Compose

---

## 📋 Requirements
These programs must be installed on your system:

- **Docker Desktop** – runs the backend, PostgreSQL, Redis and the RQ worker.
  On Windows use the WSL 2 backend (default during installation):
  [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
- **Git**

Python, PostgreSQL, Redis and FFmpeg do **not** need to be installed
locally. They are part of the Docker setup.

Check the installation with:
```bash
docker --version
docker compose version
```

---

## 🚀 Quickstart Instructions

- Clone the repository:
```bash
git clone https://github.com/PatrickSchuette/Videoflix.git
cd Videoflix
```

- Create the `.env` file from the template:
```bash
# Windows (CMD)
copy .env.template .env

# macOS/Linux/Git Bash
cp .env.template .env
```

- Open the `.env` file and replace at least the database placeholders,
  see [Environment Variables](#-environment-variables) below

- Start Docker Desktop and wait until it shows "Engine running"

- Build and start the containers:
```bash
docker compose up --build
```

  The first start takes a few minutes. The entrypoint script waits for
  PostgreSQL, collects the static files, runs the migrations, creates the
  superuser and starts Gunicorn together with the RQ worker. The backend is
  ready when the log shows:
```
Listening at: http://0.0.0.0:8000
*** Listening on default...
```

- Open the admin panel at `http://127.0.0.1:8000/admin/` and log in with
  `DJANGO_SUPERUSER_USERNAME` and `DJANGO_SUPERUSER_PASSWORD` from your
  `.env`

- Upload a video under **Video App → Videos → Add video** (see
  [Uploading Videos](#-uploading-videos))

- Stop the containers with `Ctrl+C` or:
```bash
docker compose down
```

---

## 🔑 Environment Variables

All secret and local settings are loaded from a `.env` file in the project
root (next to `manage.py`). This file is **not** included in this
repository. Copy `.env.template` and adjust the values.

- Minimum changes for a local setup:
```bash
DB_NAME=videoflix_db
DB_USER=videoflix_user
DB_PASSWORD=choose-a-password
```

  The PostgreSQL container creates the database and the user with exactly
  these values on its first start.

| Variable | Required | Description |
|---|---|---|
| `DJANGO_SUPERUSER_USERNAME` | yes | Username of the admin account that is created automatically on startup |
| `DJANGO_SUPERUSER_PASSWORD` | yes | Password of the admin account |
| `DJANGO_SUPERUSER_EMAIL` | yes | Email of the admin account |
| `SECRET_KEY` | yes | Django secret key, used for signing the JWT tokens and the email links |
| `DEBUG` | yes | `True` for local development, `False` in production |
| `ALLOWED_HOSTS` | yes | Comma-separated list of host names the backend answers to |
| `CSRF_TRUSTED_ORIGINS` | yes | Comma-separated list of trusted origins (scheme + host + port) |
| `DB_NAME` | yes | Name of the PostgreSQL database |
| `DB_USER` | yes | PostgreSQL user |
| `DB_PASSWORD` | yes | PostgreSQL password |
| `DB_HOST` | yes | Host of the database container: `db` |
| `DB_PORT` | yes | `5432` |
| `REDIS_HOST` | yes | Host of the Redis container: `redis` |
| `REDIS_LOCATION` | yes | Redis URL for the cache: `redis://redis:6379/1` |
| `REDIS_PORT` | yes | `6379` |
| `REDIS_DB` | yes | Redis database for the task queue: `0` |
| `EMAIL_BACKEND` | no | `django.core.mail.backends.smtp.EmailBackend` sends real emails (default), `django.core.mail.backends.console.EmailBackend` only prints them to the container log |
| `EMAIL_HOST` | SMTP only | SMTP server, e.g. `smtp.gmail.com` |
| `EMAIL_PORT` | SMTP only | SMTP port, usually `587` |
| `EMAIL_HOST_USER` | SMTP only | Login for the SMTP server |
| `EMAIL_HOST_PASSWORD` | SMTP only | Password for the SMTP server |
| `EMAIL_USE_TLS` | SMTP only | `True` for port 587 |
| `EMAIL_USE_SSL` | SMTP only | `True` for port 465 (never together with TLS) |
| `DEFAULT_FROM_EMAIL` | yes | Sender address of all emails – must be the same address as `EMAIL_HOST_USER`, otherwise most providers reject the email |
| `FRONTEND_URL` | no | Base URL of the frontend, used for the links in the emails. Default: `http://127.0.0.1:5500` |
| `CORS_ALLOWED_ORIGINS` | no | Comma-separated list of frontend origins that may call the API with cookies. Default: `http://localhost:5500,http://127.0.0.1:5500` |

Write all lists **without spaces** after the commas.

### Sending emails
Registration and password reset send real emails via SMTP. Enter the data
of your email account in the `.env` file

If the password contains `$` or `#`, put it in single quotes, otherwise
  Docker Compose changes the value:
  `EMAIL_HOST_PASSWORD='pa$$word#1'`

Check the settings with a single test email:
```bash
docker compose exec web python manage.py sendtestemail your-address@example.com
```

### Testing without an email account
To develop without sending real emails, switch to the console backend.
The emails are then printed to the container log instead, and the links
can be copied from there (`=3D` stands for `=`, a `=` at the end of a line
means the line continues):
```bash
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

Restart the containers after changing the `.env`, because Docker only reads
it on startup.

### Create a `SECRET_KEY`
```bash
docker compose exec web python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Note:** Never commit the `.env` file. It is already listed in
`.gitignore`. Use a new `SECRET_KEY` and `DEBUG=False` for any production
deployment.

---

## 🎞️ Uploading Videos

Videos are uploaded in the admin panel under **Video App → Videos → Add
video**. Title, description, category and the video file are required, the
thumbnail is optional.

After saving, a background job in the RQ worker automatically:
1. creates a **thumbnail** from a frame one second into the video (skipped
   if a thumbnail was uploaded manually)
2. converts the video into **HLS in 480p, 720p and 1080p**

The progress is shown in the container log (`Job OK`) and in the admin
panel under **Django-RQ**. Depending on the length of the video this takes
a while. Deleting a video in the admin also deletes all of its files.

---

# 📡 API Overview

## 🔐 Authentication
- `POST /api/register/` → register a new user (inactive) and send the
  activation email
- `GET /api/activate/{uidb64}/{token}/` → activate the account with the link
  from the email
- `POST /api/login/` → login user, sets `access_token` and `refresh_token`
  as HttpOnly cookies
- `POST /api/logout/` → logout user, blacklists the refresh token and
  deletes both cookies
- `POST /api/token/refresh/` → creates a new access token from the refresh
  token cookie
- `POST /api/password_reset/` → sends a password reset email (always
  returns `200`)
- `POST /api/password_confirm/{uidb64}/{token}/` → sets a new password with
  the link from the email

## 🎬 Videos
- `GET /api/video/` → list all videos, newest first (logged-in users only)
- `GET /api/video/{movie_id}/{resolution}/index.m3u8` → HLS playlist of a
  video in `480p`, `720p` or `1080p`
- `GET /api/video/{movie_id}/{resolution}/{segment}` → single HLS video
  segment, e.g. `000.ts`

---

## ⚠️ Notes

- Authentication uses JWT stored in **HttpOnly cookies**. The frontend never
  sees the token; the browser sends the cookies automatically with every
  request. No `Authorization` header is needed. The custom class
  `CookieJWTAuthentication` reads the token from the `access_token` cookie.
- The access token is valid for 30 minutes, the refresh token for 1 day.
  After logout the refresh token is put on a blacklist and can not be used
  again.
- Activation and password reset links are valid for 3 days. The tokens are
  not stored in the database; Django calculates them from the user data and
  the `SECRET_KEY`. A reset link becomes invalid as soon as the password has
  been changed, so every link can only be used once.
- Error messages for registration, login and password reset are
  intentionally generic (`"Please check your input and try again."`), so
  nobody can find out which email addresses are registered.
- The allowed frontend origins are set with `CORS_ALLOWED_ORIGINS` in the
  `.env` file. Locally, open the frontend via `127.0.0.1`, not `localhost`,
  otherwise the browser does not send the cookies.
- The segment URL has no trailing slash on purpose: the playlist only
  contains file names like `000.ts`, and the video player builds the URL
  itself.
- The conversion is based on the HLS command from the course
  (`ffmpeg -i input.mp4 -codec: copy -start_number 0 -hls_time 10 -hls_list_size 0 -f hls output.m3u8`).
  `-codec: copy` can not change the resolution, so the video is re-encoded
  for each of the three resolutions. All other HLS options are kept.
- The response of `GET /api/video/` is cached in Redis for up to 15 minutes.
  Signals clear the cache whenever a video is created, changed or deleted.
- `gunicorn.conf.py` runs Gunicorn with 4 threads (`gthread` worker).
  Gunicorn reads this file automatically from the project folder. With the
  single sync worker of the default setup, an idle browser connection
  blocked all other requests and caused CORS errors in the frontend.
- Emails are sent by the RQ worker in the background. If an email does not
  arrive, the frontend still shows a success message; check the container
  log or **Django-RQ → Failed jobs** in the admin panel.
- The Docker files (`docker-compose.yml`, `backend.Dockerfile`,
  `backend.entrypoint.sh`) are provided by the Developer Akademie and were
  not changed. The `.gitattributes` file keeps `backend.entrypoint.sh` with
  LF line endings, otherwise the container does not start on Windows.
- The RQ worker runs inside the Linux container, so the Windows workarounds
  for RQ (`rq-win`) are not needed.
- After changing code that runs in the RQ worker (e.g. `utils.py`), restart
  the backend with `docker compose restart web`. Gunicorn reloads code
  automatically, the RQ worker does not.

---

# ✨ Extras

## 🔒 Argon2id Password Hashing
Passwords are hashed with **Argon2id** instead of Django's default PBKDF2.
Argon2id won the Password Hashing Competition and is recommended by the
Django documentation. It is **memory-hard** (about 100 MB per hash), which
makes brute-force attacks with GPUs much more expensive. Every hash has its
own random **salt**, so two users with the same password never get the same
hash. Existing PBKDF2 hashes keep working and are upgraded to Argon2id
automatically at the next login or password change.

## 🔁 Repeated Registration for Inactive Accounts
If a user missed the activation email or the link has expired, they can
simply register again with the same email address. The existing inactive
account gets the new password and a new activation email; all earlier
activation links become invalid. Registering with the email of an active
account still fails.

## 🧹 Automatic Cleanup of Expired JWT Tokens
Every login and logout adds entries to the token tables of simplejwt. Once a
day, the first login queues a background job that runs `flushexpiredtokens`.
A 24-hour lock in Redis (`cache.add`) makes sure the job runs at most once
per day, without an additional scheduler process.

## ✉️ Plain-Text Emails
Every email has an HTML version and a hand-written plain-text version with 
the full link, so the account can also be activated in email clients without 
HTML support.

## 🛠️ Django Debug Toolbar
With `DEBUG=True` the toolbar appears on every HTML page: in the admin panel
and in the browsable API (e.g. `http://127.0.0.1:8000/api/video/` while
logged in). The **SQL** and **Cache** panels show the effect of the Redis
cache. Inside Docker the requests do not come from `127.0.0.1`, so the
toolbar is shown via `SHOW_TOOLBAR_CALLBACK` whenever `DEBUG` is on. It is
never loaded while running the tests.

## 📤 django-import-export
The video list in the admin panel has **Import** and **Export** buttons
(CSV, XLSX, JSON, …). Imports run in a database transaction
(`IMPORT_EXPORT_USE_TRANSACTIONS = True`): either all rows are saved or
none. Only the data is exported and imported, not the video files, so
imports are meant for editing **existing** videos (matched by `id`). New
videos are uploaded via **Add video**.

---

# 🧪 Testing

## Automated Test Suite
The project includes automated tests for both apps. Emails are collected in
Django's test outbox, FFmpeg is replaced by a mock, and the tests use an
in-memory cache and a temporary media folder, so your development data
stays untouched.
```bash
docker compose exec web python manage.py test auth_app.tests video_app.tests
```

## Postman Collection
A Postman Collection and Environment file covering both happy-path and
unhappy-path scenarios across all endpoints:

- [Videoflix.postman_collection.json](./postmanJson/Videoflix.postman_collection.json)
- [Videoflix.postman_environment.json](./postmanJson/Videoflix.postman_environment.json)

To use them:
1. Upload at least one video in the admin panel and wait until the
   conversion is finished (`Job OK` in the container log)
2. Import both files into Postman
3. Select the "Videoflix" environment
4. Run the full collection top-to-bottom via the Collection Runner (later
   requests depend on emails/IDs/tokens set by earlier ones)
5. The account is activated without opening the email: the register
   response contains the activation token, and the `uidb64` is calculated
   from the user id in a pre-request script
6. Without a converted video, the streaming requests are skipped
7. The reset token is only sent by email, so the happy path of
   `/api/password_confirm/` has to be tested manually with the link from the
   container log
