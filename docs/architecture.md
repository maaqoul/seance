# Séance — Architecture

## Overview

Séance is built as a monorepo with a Python FastAPI backend and a JavaScript frontend (Next.js for web, React Native for mobile). The backend exposes a single REST API consumed by both clients.

---

## System Diagram

```
┌─────────────────────────────────────────────────┐
│                     Clients                      │
│  ┌──────────────────┐  ┌──────────────────────┐ │
│  │  Next.js Web App │  │ React Native (Expo)  │ │
│  └────────┬─────────┘  └──────────┬───────────┘ │
└───────────┼────────────────────────┼─────────────┘
            │          HTTPS / REST  │
            ▼                        ▼
┌───────────────────────────────────────────────────┐
│              Python Backend (FastAPI)              │
│                                                   │
│  /auth        JWT login, OAuth, refresh tokens    │
│  /sightings   CRUD for ghost sightings            │
│  /feed        Personalized + geo feed             │
│  /match       Swipe events, match creation        │
│  /entities    Ghost entity pages                  │
│  /media       Photo upload (presigned S3 URLs)    │
└──────┬──────────────┬──────────────────┬──────────┘
       │              │                  │
       ▼              ▼                  ▼
 PostgreSQL        Redis             S3 / R2
 + PostGIS      (Feed cache,       (Ghost photos,
 (Users,         swipe state,       media assets)
  sightings,     rate limiting)
  matches,
  entities)
```

---

## Data Models

### User
```
id              UUID  PK
username        TEXT  unique
email           TEXT  unique
password_hash   TEXT
avatar_url      TEXT
bio             TEXT
created_at      TIMESTAMP
```

### Sighting
```
id              UUID  PK
user_id         UUID  FK → User
title           TEXT
description     TEXT
photo_urls      TEXT[]
location        GEOGRAPHY(Point, 4326)   ← PostGIS
address         TEXT
occurred_at     TIMESTAMP
entity_id       UUID  FK → GhostEntity (nullable)
credibility     INT   (0–100, updated by community votes)
created_at      TIMESTAMP
```

### GhostEntity
```
id              UUID  PK
name            TEXT
description     TEXT  (crowd-sourced, updated over time)
location        GEOGRAPHY(Point, 4326)  ← centroid of sightings
sighting_count  INT
cover_photo_url TEXT
created_at      TIMESTAMP
```

### Match
```
id              UUID  PK
user_a_id       UUID  FK → User
user_b_id       UUID  FK → User
sighting_id     UUID  FK → Sighting
entity_id       UUID  FK → GhostEntity
created_at      TIMESTAMP
```

### Reaction
```
id              UUID  PK
user_id         UUID  FK → User
sighting_id     UUID  FK → Sighting
type            ENUM  ('felt_this', 'skeptic', 'spooked')
created_at      TIMESTAMP
```

### Comment
```
id              UUID  PK
user_id         UUID  FK → User
sighting_id     UUID  FK → Sighting
body            TEXT
flair           ENUM  ('believer', 'skeptic')
created_at      TIMESTAMP
```

---

## API Design

### Auth
| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Get JWT tokens |
| POST | `/auth/refresh` | Refresh access token |
| GET | `/auth/me` | Current user profile |

### Sightings
| Method | Path | Description |
|---|---|---|
| GET | `/sightings` | Feed (paginated, geo-filtered) |
| POST | `/sightings` | Create a sighting |
| GET | `/sightings/{id}` | Single sighting |
| DELETE | `/sightings/{id}` | Delete own sighting |
| POST | `/sightings/{id}/react` | Add reaction |

### Feed & Discovery
| Method | Path | Description |
|---|---|---|
| GET | `/feed/swipe` | Card stack for swiping (nearby) |
| POST | `/feed/swipe/{id}/pass` | Skip a sighting |
| POST | `/feed/swipe/{id}/felt` | "I felt this too" → triggers match check |

### Ghost Entities
| Method | Path | Description |
|---|---|---|
| GET | `/entities` | List entities near location |
| GET | `/entities/{id}` | Entity lore page |
| GET | `/entities/{id}/sightings` | All sightings for this entity |

### Matches
| Method | Path | Description |
|---|---|---|
| GET | `/matches` | My matches |
| GET | `/matches/{id}/messages` | DM thread |
| POST | `/matches/{id}/messages` | Send a message |

### Media
| Method | Path | Description |
|---|---|---|
| POST | `/media/upload-url` | Get presigned S3 upload URL |

---

## Key Technical Decisions

### Geo-queries with PostGIS
Sightings are stored as `GEOGRAPHY(Point, 4326)` columns. Nearby queries use:
```sql
SELECT * FROM sightings
WHERE ST_DWithin(location, ST_MakePoint(:lng, :lat)::geography, :radius_meters)
ORDER BY ST_Distance(location, ST_MakePoint(:lng, :lat)::geography);
```

### Ghost Entity Clustering
When a new sighting is posted, the backend checks for existing entities within 100m using PostGIS. If one exists, the sighting is linked to it and the entity's centroid and description are updated. Otherwise a new entity is created.

### Swipe Feed (Redis)
Each user gets a Redis set of already-seen sighting IDs. The `/feed/swipe` endpoint fetches a fresh batch of nearby sightings, filters out seen ones, and returns the next N cards. This avoids hitting PostgreSQL on every swipe.

### Match Trigger
When user A "feels" a sighting that user B previously "felt", the backend checks for a mutual reaction. If found, a `Match` row is created and both users are notified via push.

### Media Upload Flow
1. Client requests a presigned S3 URL from `/media/upload-url`
2. Client uploads directly to S3 (no proxy through backend)
3. Client sends the resulting S3 URL in the sighting payload

### Auth
- Access tokens: 15 min expiry (JWT, HS256)
- Refresh tokens: 30 days, stored in `httpOnly` cookie for web, secure storage for mobile
- OAuth via Google and Apple handled server-side with token exchange

---

## Environment Variables

```
# Backend
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/seance
REDIS_URL=redis://localhost:6379
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
S3_BUCKET=seance-media
S3_REGION=auto
JWT_SECRET=
JWT_ALGORITHM=HS256

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAPBOX_TOKEN=
```

---

## Local Development

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker (for PostgreSQL + Redis)

### Spin up services
```bash
docker run -d --name seance-db \
  -e POSTGRES_DB=seance \
  -e POSTGRES_PASSWORD=secret \
  -p 5432:5432 postgis/postgis:16-3.4

docker run -d --name seance-redis \
  -p 6379:6379 redis:7-alpine
```

### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload
# API docs at http://localhost:8000/docs
```

### Frontend
```bash
cd frontend
npm install
npm run dev
# App at http://localhost:3000
```
