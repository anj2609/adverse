# AdForge: project history and decisions

A plain summary of how AdForge came to be: what was asked for, what was decided and why, what was built, and what is
still open. For how to run it, see [README.md](../README.md). For developer detail, see [TECHNICAL.md](TECHNICAL.md).

---

## The goal, in the owner's words

> An app is provided through the zip, and the system identifies what the assets in the complete app are. Then there is a
> section where ads are already provided by the user, and those ads need to be displayed on the assets. As soon as we say
> stop showing those ads, they must stop showing.

So the core flow is: **zip in → pictures found → ads shown on them → instant stop.** Everything else comes after.

---

## Key decisions (and why)

| Decision | Why |
|---|---|
| **The ad is drawn on top of the picture. The picture itself is never replaced.** | The owner wanted the app's own picture to stay. Drawing on top also keeps the app's layout unchanged, so any ad fits any picture. |
| **No key or password inside the app.** An app connects with its app ID alone (for example `focusflow`). | The owner: "for any app I don't want to use any key." A key can be turned back on later with `RUNTIME_REQUIRE_KEY=true`. |
| **"Download app ready for ads"** adds AdForge to the uploaded project automatically. | So developers don't have to edit code by hand. They build and publish that version once, and after that everything happens from the portal. |
| **The portal has only two pages: Apps and Ads.** | The owner asked twice to "only show things that are necessary." Campaigns, approvals, scheduling, priority, bulk actions, history and the audit log still exist in the server, but are hidden from the menu. |
| **Plain words everywhere:** "ad", "picture", "put an ad on it", "stop ad". | Not jargon like "creative", "placement", "swap" or "integration". The owner wants everyday language. |
| **Uploads by an admin are approved at once.** | Choosing an ad is approving it. This removes a step nobody needed. |
| **Ads can be dragged anywhere, resized, and given rounded corners.** | The owner asked for the ad to be "movable as per user requirement" with adjustable size and border radius. Positions are saved as shares of the picture, so the ad lands in the same place on every screen size. |
| **Changes reach open apps in about a second.** | Each open app keeps one request waiting at the server, which answers the moment something changes. "Stop" had to be instant. |
| **Safe fallback:** no ad, a failed download, ads stopped, or 6 hours without reaching the server all mean the app shows its own plain picture. | A stopped ad must never linger, even on a phone that went offline. |

---

## Timeline

### 30 October 2026: building the core
- The project started from a detailed spec for "AdForge, an application-agnostic advertising asset management platform".
- Built the server (Python/FastAPI with a PostgreSQL database), the portal (Next.js) and a demo Flutter app, **FocusFlow**.
- The owner clarified the core flow (the quote above). The design changed to: upload a zip, AdForge scans it for pictures,
  ads go on those pictures, and stop is instant.
- Scanning finds both kinds of pictures: ones shipped inside the app, and photos the app loads from the internet
  (found from the web addresses written in its code).
- The owner tested with their own app, **FitFlow**, whose pictures are all photos from the internet.
- The runtime key was explained, then **removed** at the owner's request: apps connect with their app ID only.
- Settled on **"ad on top, picture stays"** instead of swapping the picture.
- Added **"Download app ready for ads"**.
- Fixed a bug where ticking 4 pictures didn't create the ad spots.

### 2 November 2026: simpler portal, movable ads
- Cut the portal down to the two pages, **Apps** and **Ads**. The app's page became three numbered steps: upload the app,
  choose the pictures, download the app ready for ads.
- Added dragging, size and rounded corners for ads, in both the portal and the Flutter app.
- Fixed the ad only moving up and down and never reaching the corners. Photos the app may crop now show the edges that might
  be trimmed as shaded, instead of blocking them.
- Explained how to check an ad is really working: run the app next to the portal, put an ad on, watch it appear, stop it,
  and use FocusFlow's **Diagnostics** tab if nothing changes.
- The owner shared a second, larger spec ("Dynamic Advertisement Management System for Uploaded Apps"). It was compared with
  what already exists (see "Still open" below).

### 10 November 2026: GitHub and documentation
- Created the private GitHub repository **anj2609/adverse** and pushed the project. Settings files, databases, uploaded
  images and build files were left out on purpose.
- Explained the login, how teammates set up their own settings file, and what each setting does.
- Rewrote the README in plain language for newcomers. Moved the technical notes to `docs/TECHNICAL.md`.

---

## What works today

- Upload an app's zip and see every picture in it.
- Choose which pictures may carry ads, and take any of them back later.
- Upload ads into an ads library.
- Put an ad on a picture, drag it, resize it, round its corners, and see it in the open app within about a second.
- Change the ad, move it, or stop it, per picture. Stop all ads in an app, or stop one ad in every app.
- Download the app with AdForge already added.
- Ad images are checked before they show, so a damaged or swapped file never appears.
- Apps keep working offline with the last ads they had, and drop them after 6 hours without contact.
- Tested: 66 server tests and 50 Flutter app tests pass. The full flow was also tried in a browser on FocusFlow and FitFlow.

---

## Still open

These came from the second spec and are **not built yet**. Nothing has been decided about them.

| Missing | What it would mean |
|---|---|
| **Tap-through links** | Tapping an ad opens the advertiser's web page. |
| **View and tap counting** | Showing how many times each ad was seen and tapped. |
| **Targeting** | Showing different ads to different users, for example by country or device. |

Two parts of that spec **go against earlier choices**, so the owner needs to choose before they're built:
- It asks for **app credentials (a key)**. The owner chose no key.
- It asks for a fuller dashboard (campaigns, scheduling, analytics). The owner chose a simple two-page portal. Scheduling
  and campaigns already exist in the server and could be shown again.

---

## Known limits

- An app must be built **once** with AdForge inside. An app that doesn't contain it can't be changed from outside.
- Ads can't go on SVG pictures, or on photos whose web address arrives from a server at runtime instead of being written in
  the code.
- An app in the background stops listening, and catches up when it's opened again.
- Apps built before the drag and rounded-corners feature ignore those settings. Download the app again and rebuild.
- The Docker setup was written but hasn't been tried.
- The Flutter app was run on the web. The phone and desktop versions build from the same code, but weren't launched.
- The sample brands (BrewCo, Lumen) and their images are made up for testing.

---

## Useful facts

- **Repository:** https://github.com/anj2609/adverse (private; add people as collaborators to share it).
- **Default portal login** (when no settings file is used): `admin@adforge.local` / `adforge-admin`. Change it before real
  use.
- **Local addresses:** portal http://localhost:3000, server http://localhost:8000 (`/docs` lists the server's features),
  FocusFlow demo http://localhost:8080.
- **Demo app IDs:** `focusflow` (included in the repo) and `fitflow` (the owner's own test app, not in the repo).
