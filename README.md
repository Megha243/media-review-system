# 🎬 Media Review System

A modular, CLI-first media platform where users can register, review media, discover recommendations, maintain favorites, and receive update notifications.

This project is built to demonstrate practical software engineering concepts in Python, including layered architecture, persistence, caching, concurrency, and design patterns.

---

## 🌟 What This Project Does

The application supports an end-to-end media review lifecycle:

- User onboarding (sign-up + login)
- Session token-based access control for protected operations
- Media catalog management (add/list/search)
- Review workflows (single, bulk file import, concurrent bulk)
- Top-rated ranking and collaborative recommendation
- Favorite media and favorite genre preferences
- Notification retrieval for favorite media

---

## 🧱 Architecture Overview

The codebase follows a clear separation of concerns:

- `media_review_system/cli.py`
  - Command routing, argument parsing, and orchestration of core logic.
- `media_review_system/core/`
  - Domain logic for users, media, reviews, sessions, recommendations, and notifications.
- `media_review_system/db/models.py`
  - SQLAlchemy ORM models and relationships.
- `media_review_system/db_sqlalchemy.py`
  - Engine/session initialization and table creation.
- `media_review_system/cache/redis_cache.py`
  - Optional Redis-based cache wrapper.

This keeps business logic out of the CLI layer and makes the code easier to test and evolve.

---

## 📁 Current Project Structure

```text
Media_review_system01/
├── data/
│   ├── sample_bulk_reviews.txt
│   └── test_bulk_reviews.txt
├── media_review_system/
│   ├── __init__.py
│   ├── cli.py
│   ├── db_sqlalchemy.py
│   ├── cache/
│   │   ├── __init__.py
│   │   └── redis_cache.py
│   ├── core/
│   │   ├── factory.py
│   │   ├── media.py
│   │   ├── notification.py
│   │   ├── recommendation.py
│   │   ├── review.py
│   │   ├── session.py
│   │   └── user.py
│   ├── db/
│   │   └── models.py
│   └── utils/
├── populate_fake_data.py
├── requirements.txt
├── test_media_review.py
├── tests/
├── media_review.db
├── sessions.json
├── notification_state.json
└── current_session_*.txt
```

---

## 🛠️ Tech Stack (Detailed)

### Language & Runtime
- Python 3.x

### Data Layer
- SQLite as the local persistent database (`media_review.db`)
- SQLAlchemy ORM for table mapping, querying, and transactions

### Cache Layer
- Redis (optional)
- If Redis is unavailable, cache access degrades safely (core behavior still works)

### CLI & Concurrency
- `argparse` for command parsing and UX
- `threading` for concurrent bulk review submission

### Testing & Data Generation
- `pytest` for unit testing
- `faker` for synthetic demo data generation

### Installed Dependencies (`requirements.txt`)
- `redis`
- `pytest`
- `sqlalchemy`
- `faker`

---

## 🧩 Data Model

Entities defined in `media_review_system/db/models.py`:

- **User**
  - Profile identity, onboarding metadata, favorite genre
- **Login**
  - Authentication credentials associated with user
- **Media**
  - Typed catalog entries (Movie/WebShow/Song) and descriptive metadata
- **Review**
  - User-generated rating/comment linked to media and user
- **FavoriteMedia**
  - Mapping table for user favorites

Relationships are managed via SQLAlchemy `relationship` mappings for user↔review and media↔review associations.

---

## 🧠 Design Patterns Used

### 1) Factory Pattern
Implemented in `core/media.py` to instantiate media by type (`Movie`, `WebShow`, `Song`) via `MediaFactory.create_media(...)`.

**Why it helps:**
- Centralized construction logic
- Easier extension for new media types

### 2) Observer Pattern
Implemented in `core/notification.py` using `NotificationManager` and `Observer`.

**Why it helps:**
- Favorite-media users can be notified when new reviews are added
- Decouples notification events from review creation flow

---

## 🔐 Session & Authentication Flow

Session token logic is handled in `core/session.py`:

- `generate_token()` creates secure random tokens
- `save_session(...)` persists token-to-user mapping in `sessions.json`
- `get_user_id_from_token(...)` validates token age (default 24h)

### Important Runtime Behavior
The current CLI (`cli.py`) uses `CLI_SESSION_ID` environment variable to build terminal session file names (`current_session_<CLI_SESSION_ID>.txt`).

That means `--whoami` depends on `CLI_SESSION_ID` being present in your shell environment for the current invocation.

---

## ⚙️ Setup & Installation

1. Create a virtual environment:

```bash
python -m venv .venv
```

2. Activate virtual environment (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. (Optional) Start Redis locally for active caching.

---

## 🚀 CLI Usage Guide

Show command help:

```bash
python -m media_review_system.cli -h
```

### User Commands

Sign up:

```bash
python -m media_review_system.cli --sign-up "Name" "email@example.com" "password" "profile_pic" "bio"
```

Login:

```bash
python -m media_review_system.cli --login "email@example.com" "password"
```

Who am I:

```bash
python -m media_review_system.cli --whoami
```

Logout:

```bash
python -m media_review_system.cli --logout
```

List users:

```bash
python -m media_review_system.cli --list-users
```

### Media Commands

Add media:

```bash
python -m media_review_system.cli --add-media Movie "Movie Name" 2024 Action "Actor1,Actor2" "Director" English 120 "Description" "http://poster.url"
```

List media:

```bash
python -m media_review_system.cli --list
```

Search media:

```bash
python -m media_review_system.cli --search "Movie Name"
```

Show all reviews for one media:

```bash
python -m media_review_system.cli --show-reviews MEDIA_ID
```

### Review Commands (Protected)

Add review:

```bash
python -m media_review_system.cli --review MEDIA_ID USER_ID RATING "Comment" --token SESSION_TOKEN
```

Bulk review import:

```bash
python -m media_review_system.cli --bulk-review data/sample_bulk_reviews.txt USER_ID --token SESSION_TOKEN
```

Concurrent bulk import:

```bash
python -m media_review_system.cli --concurrent-bulk-review data/sample_bulk_reviews.txt USER_ID --token SESSION_TOKEN
```

### Discovery Commands

Top-rated media:

```bash
python -m media_review_system.cli --top-rated
```

Recommendations:

```bash
python -m media_review_system.cli --recommend USER_ID --token SESSION_TOKEN
```

Notifications:

```bash
python -m media_review_system.cli --notification USER_ID --token SESSION_TOKEN
```

### Favorites Commands

```bash
python -m media_review_system.cli --add-favorite USER_ID MEDIA_ID --token SESSION_TOKEN
python -m media_review_system.cli --list-favorite USER_ID --token SESSION_TOKEN
python -m media_review_system.cli --set-favorite-genre USER_ID GENRE --token SESSION_TOKEN
```

---

## 🧪 Testing

Run unit tests:

```bash
pytest test_media_review.py
```

Current tests cover:

- registration and login
- media creation via factory path
- duplicate-review prevention
- bulk review ingestion behavior
- cache-assisted review display path
- observer notification trigger behavior
- concurrent review safety expectations

---

## 🗂️ Runtime Artifacts Explained

- `media_review.db`
  - Primary persisted data (users, media, reviews, favorites, login records)
- `sessions.json`
  - Token store with creation timestamps
- `notification_state.json`
  - Tracks read/unread notification state by user/media
- `current_session_*.txt`
  - Session marker files used by CLI session context logic

---

## 🧯 Troubleshooting

### 1) `--whoami` says no user logged in
- Ensure login succeeded first.
- Confirm your shell has `CLI_SESSION_ID` set for the command invocation.
- Verify matching `current_session_*.txt` exists in project root.

### 2) Token-protected command fails
- Confirm token is copied exactly from login output.
- Check token age (default 24-hour validity window).

### 3) Cache behavior not visible
- If Redis is not running, the app still works, but cache hits may not occur.

---

## ✅ Quick Start Example

```bash
python -m media_review_system.cli --sign-up "Demo User" "demo@example.com" "demo123" "pic" "bio"
python -m media_review_system.cli --login "demo@example.com" "demo123"
python -m media_review_system.cli --list
python -m media_review_system.cli --whoami
```

---

## 📌 Final Note

This project is a strong base for extending into APIs, richer ranking algorithms, stronger auth (hashed passwords), and a frontend. The current module boundaries already support that growth with minimal refactor friction.
