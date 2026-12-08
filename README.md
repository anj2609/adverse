# AdForge

AdForge puts ads **on top of the pictures inside a mobile app**, and takes them off again the moment you say stop, without
rebuilding or republishing the app.

> **Example.** A fitness app shows a photo of a breakfast bowl. In the AdForge portal you put a juice brand's ad on that
> photo. A second later, everyone who has the app open sees the photo with the juice ad in the corner. Click **Stop ad**,
> and a second later the plain photo is back.

This page explains what the project does and how to run it. Developer-level detail (API, rules, security, tests) is in
[docs/TECHNICAL.md](docs/TECHNICAL.md).

---

## The idea in 4 steps

1. **Upload the app.** You give the portal the app's project as a `.zip`. AdForge finds every picture in it: pictures
   that ship inside the app, and photos the app loads from the internet.
2. **Choose the pictures that may carry ads.** Tick them. These become the app's "pictures ready for ads".
3. **Put an ad on a picture.** Pick an ad from your ads library, drag it where you want it, set its size and rounded
   corners, and click **Show this ad**. The app's own picture stays, and the ad is drawn on top of it.
4. **Stop it whenever you want.** Stop one ad, every ad in an app, or one ad everywhere. Open apps drop it within about a
   second.

The app needs AdForge added **once**. The portal does that for you: **Download app ready for ads** returns the same project
with AdForge inside. The developer builds and publishes that version as usual. After that, every ad change happens from the
portal, with no new app release. No key or password is needed inside the app.

```mermaid
flowchart LR
  A["You, in the portal<br/>(web page)"] -- "put ad / stop ad" --> B["AdForge server<br/>(backend + database)"]
  B -- "which ad goes on which picture<br/>(within about a second)" --> C["The app on people's phones"]
  C -- "draws the ad on top of its own picture" --> C
```

---

## What's in this repository

| Folder | What it is | Built with |
|---|---|---|
| `backend/` | The server. Stores apps, pictures and ads, scans zips, and tells apps which ad to show. | Python, FastAPI, PostgreSQL |
| `dashboard/` | The portal: the web page where you do everything. | Next.js (React), TypeScript |
| `flutter_demo/` | **FocusFlow**, a small demo app with AdForge already inside. `flutter_demo/lib/adforge/` is the AdForge part that gets added to any app. | Flutter |
| `storage/` | Where uploaded ad images and picture previews are saved (empty in git). | – |
| `docs/` | The technical reference. | – |
| `prototype/` | An early first version, kept only for reference. Not needed. | Node.js |

---

## Run it on your computer

### What you need installed

- **Python 3.12**
- **Node.js 20** or newer
- **PostgreSQL 14** or newer (the database)
- **Flutter 3.x** (only to run the demo app)

### Step 1: settings file (`.env`)

The settings file is not in git, because it can hold passwords. Make your own from the template:

```bash
cp .env.example .env
```

Open `.env` and change at least these three lines:

| Setting | What to put |
|---|---|
| `DATABASE_URL` | How to reach your PostgreSQL database. For example `postgresql+psycopg://postgres@localhost:5432/adforge` if your Postgres user is `postgres` with no password. |
| `SECRET_KEY` | Any long random text (32+ characters). Make one with `openssl rand -hex 32`. |
| `ADMIN_PASSWORD` | The password you'll use to log in to the portal. |

Leave `STORAGE_PATH=../storage` as it is. The server runs from inside `backend/`, so this points to the project's `storage/`
folder. Every setting is explained in [What the settings do](#what-the-settings-do) below.

### Step 2: database

```bash
createdb adforge
```

### Step 3: backend (the server), at http://localhost:8000

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/alembic upgrade head        # creates the database tables
.venv/bin/python -m app.seed          # creates your portal login (from ADMIN_EMAIL / ADMIN_PASSWORD)
.venv/bin/uvicorn app.main:app --port 8000
```

Leave it running. http://localhost:8000/docs lists everything the server can do.

### Step 4: the portal, at http://localhost:3000

In a second terminal:

```bash
cd dashboard
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Open http://localhost:3000 and log in:

- **Email:** `admin@adforge.local` (or the `ADMIN_EMAIL` you set)
- **Password:** the `ADMIN_PASSWORD` from your `.env`

The login is created only once, at `python -m app.seed`. Changing `.env` later does not change it.
If you have no `.env` at all, the password is `adforge-admin`.

### Step 5 (optional): the demo app FocusFlow

This adds FocusFlow to the portal, with a few sample ads, then starts it in Chrome:

```bash
cd backend
.venv/bin/python scripts/register_demo_app.py --password 'YOUR_ADMIN_PASSWORD'
cd ../flutter_demo
flutter run -d chrome --dart-define-from-file=dart_defines.json
```

`flutter_demo/dart_defines.json` tells the app where the server is and which app it is:

```json
{
  "ADFORGE_URL": "http://localhost:8000",
  "ADFORGE_APP_ID": "focusflow"
}
```

On an Android emulator, use `http://10.0.2.2:8000` as `ADFORGE_URL`. That is how the emulator reaches your computer.

### Or: everything with Docker

```bash
cp .env.example .env      # set SECRET_KEY and ADMIN_PASSWORD
docker compose up --build
```

This starts the database, server and portal together, creates the tables and the login, and serves the portal at
http://localhost:3000. (The Docker files were written but not yet tried.)

---

## Using the portal

The portal has two pages: **Apps** and **Ads**.

**1. Add your ads.** **Ads → Upload an ad**: choose a picture (PNG, JPEG or WebP) and give it a name.

**2. Add an app.** **Apps → Add app**: type the app's name. Its **app ID** is made from the name (for example `focusflow`).
The app uses this ID to get its ads.

**3. On the app's page, follow the three steps:**
   1. **Upload the app.** The project as a `.zip` (its `pubspec.yaml`, `lib/` and `assets/` are enough).
   2. **Choose the pictures that get ads.** Tick them, then click **Use N pictures for ads**. *Remove* takes one back.
   3. **Download app ready for ads.** You get the same project with AdForge added. Build and publish it as usual, once.
      `ADFORGE.txt` inside lists what was changed.

**4. Put ads on pictures.** On the app's page, click **Put ads on pictures**. On a picture's card:
   - **Put an ad on it**: pick an ad, drag it, set **Size** and **Rounded corners**, then click **Show this ad**.
   - **Move or resize**: change where the ad sits later.
   - **Change ad**: swap it for another ad.
   - **Stop ad**: take it off. The app shows its plain picture again.

**5. Stop everything.** **Stop all ads** at the top of the page removes every ad from that app at once.
**Turn ads back on** brings them back as they were. Under **Ads**, **Stop this ad everywhere** takes one ad off every app.

### How to check it's working

1. Open the app (for example FocusFlow at http://localhost:8080 or from `flutter run`) next to the portal. Keep both
   visible: an app in the background stops listening until it's opened again.
2. Put an ad on a picture the app is showing. Within about a second the app shows it on top of that picture.
3. Click **Stop ad**. The plain picture comes back.
4. If nothing happens, open FocusFlow's **Diagnostics** tab. It shows whether the app reached the server and which ad it
   has for each picture. **Refresh** makes it check right away.

---

## How it works

- **The server keeps the list.** For each app, the server remembers which ad goes on which picture, and where.
- **The app asks for the list.** An open app keeps one request waiting at the server, at
  `GET /api/v1/runtime/<app ID>/config`. When you change something in the portal, the server answers right away. That is
  why changes arrive in about a second.
- **The app draws the ad itself.** It downloads the ad image, checks it isn't damaged or changed, and draws it on top of
  its own picture. The picture keeps its size, so the app's layout never moves.
- **Safe by default.** If there's no ad, the download fails, ads are stopped, or the app can't reach the server for 6 hours,
  the app shows its own plain picture.
- **The app never runs new code from AdForge.** Only pictures and their positions are sent.

**What it can't do:**
- Change an app that doesn't have AdForge inside yet. It must be built once with AdForge.
- Put ads on SVG pictures, or on photos whose web address comes from a server at runtime instead of being written in the code.
- Count views or taps, or open a link when an ad is tapped. These aren't built yet.

---

## What the settings do

These live in `.env`. Anything you leave out uses the built-in default (in `backend/app/config.py`).

| Setting | What it does |
|---|---|
| `DATABASE_URL` | Where the server keeps its records (apps, pictures, ads, which ad is where). |
| `SECRET_KEY` | A hidden key that proves a portal login is real. Keep it secret. If it leaks, change it. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | The first portal login, created by `python -m app.seed`. |
| `CORS_ORIGINS` | Which web address may use the portal (`http://localhost:3000`). Other websites are blocked. |
| `STORAGE_BACKEND`, `STORAGE_PATH` | Where uploaded images are saved (`local` disk, in the `storage/` folder). |
| `PUBLIC_BASE_URL` | The server's public address, used in image links. Leave empty when running locally. |
| `MAX_UPLOAD_BYTES` | Largest ad image accepted (8 MB). |
| `MAX_SCAN_BYTES` | Largest app zip accepted (300 MB). |
| `RATE_LIMIT_LOGIN_PER_MIN` | Login attempts allowed per minute (10), to slow down password guessing. |
| `RATE_LIMIT_RUNTIME_PER_MIN` | How often one app may ask for its ads per minute (120). |
| `RUNTIME_REQUIRE_KEY` | `false`: an app only needs its app ID. `true`: each app also needs a secret key. |
| `RUNTIME_LONG_POLL_SECONDS` | How long an open app's request waits at the server for a change (25 s). This makes changes instant. |
| `RUNTIME_TTL_SECONDS` | How long an app may reuse the list before checking again (60 s). |
| `RUNTIME_MAX_STALE_SECONDS` | If an app can't reach the server this long (6 h), it stops showing ads, so a stopped ad can't linger. |
| `NEXT_PUBLIC_API_URL` | Where the portal finds the server (`http://localhost:8000`). |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Only used by Docker, to create its database. |

**Sharing settings with a teammate:** don't put `.env` on GitHub (it's already ignored). Each person makes their own from
`.env.example`. If someone really needs your values, send them privately, for example with a password manager.

---

## Running the tests

```bash
cd backend && .venv/bin/python -m pytest -q      # server tests (needs PostgreSQL; uses a database called adforge_test)
cd flutter_demo && flutter test                 # app tests
cd dashboard && npx tsc --noEmit && npm run build   # portal type check and build
```

---

## Common problems

| Problem | Fix |
|---|---|
| Can't log in | Use the email and password from `.env` **at the time you ran** `python -m app.seed`. No `.env`: `admin@adforge.local` / `adforge-admin`. |
| Portal says it can't reach the server | Is the backend running on port 8000? Is `NEXT_PUBLIC_API_URL` set to `http://localhost:8000`? |
| The app doesn't show the ad | Is the app in front, not in the background? Is the picture ticked in step 2? Are ads turned on for the app? Check FocusFlow's **Diagnostics** tab. |
| A dragged position or rounded corners don't show in an app | The app was built before that feature existed. Download it again (step 3) and rebuild. |
| `createdb: command not found` | PostgreSQL isn't installed, or isn't on your PATH. |
