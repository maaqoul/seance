# Ghost Social App — Project Plan

## Name Recommendation

**Séance** — a séance is literally a social gathering to communicate with the dead. It's mystical, communal (mirrors the social mechanic), slightly eerie yet playful. Short enough for an app icon. Alternative names ranked:

- `Séance` (recommended)
- `Shade` — short, punchy, Greek mythology shades = spirits
- `Lurk` — eerie, modern app-feel
- `Spectr` — like Flickr/Tumblr naming style

---

## Folder Structure

```
~/Desktop/lab/
└── seance/
    ├── PLAN.md               ← this file
    ├── README.md             ← product vision + roadmap
    ├── backend/              ← Python (FastAPI)
    ├── frontend/             ← React + Next.js (web)
    ├── mobile/               ← React Native (future)
    └── docs/
        ├── architecture.md
        └── api.md
```

---

## Product Concept

Séance is a location-aware social app where users:

1. **Post sightings** — report a ghost encounter at a real location (photo, description, coordinates)
2. **Swipe/discover** — Tinder-style browse of nearby or recent sightings
3. **Match** — "I felt this too" reaction connects people who encountered the same ghost at the same spot
4. **Community** — comments, ratings, a thread of believers vs. skeptics
5. **Ghost profiles** — frequently-sighted entities accumulate a profile over time (crowd-sourced lore)

---

## Technical Architecture

```
Clients
  ├── Next.js Web App
  └── React Native App (mobile)
        │
        ▼
Python Backend (FastAPI)
  ├── Auth Service
  ├── Sightings API
  ├── Match Engine
  ├── Feed & Discovery
  └── Media Upload
        │
        ├── PostgreSQL + PostGIS  ← sightings, users, matches
        ├── Redis                 ← feed cache, swipe state
        └── S3 / R2              ← ghost photos & media
```

---

## Stack Decisions

**Backend — Python**
- **FastAPI** — async, fast, auto-generates OpenAPI docs; great for mobile APIs
- **PostgreSQL** with **PostGIS** extension for geo-queries ("sightings within 2km of me")
- **Redis** for the swipe feed cache
- **SQLAlchemy** ORM + **Alembic** migrations
- **S3-compatible storage** (Cloudflare R2 or AWS S3) for ghost photos

**Frontend — JavaScript**
- **Next.js** for the web app (SSR for SEO on public ghost profiles)
- **React Native** (Expo) for mobile — shares components and API client with web
- **Zustand** for state management (lightweight, works well with RN too)
- **Mapbox GL JS** for the ghost sightings map

**Auth**
- JWT access tokens + refresh tokens
- OAuth (Google, Apple for mobile)

---

## Phased Roadmap

### Phase 1 — Core Loop (MVP)
- [ ] User signup/login
- [ ] Post a sighting (location, photo, description)
- [ ] Browse sightings feed (list + map view)
- [ ] React to a sighting ("I felt this too")
- [ ] Basic ghost profile page (aggregated sightings at a location)

### Phase 2 — The Tinder Layer
- [ ] Swipe interface for nearby sightings
- [ ] "Match" system — two users who reported the same entity get connected
- [ ] DM between matched users
- [ ] Sighting rating and credibility score

### Phase 3 — Ghost Lore & Community
- [ ] Ghost entity pages (auto-generated from clustered sightings)
- [ ] Comment threads: believers vs. skeptics debate
- [ ] Badges (Ghost Hunter, Séance Master, etc.)
- [ ] Sighting verification by community vote

### Phase 4 — Mobile App
- [ ] React Native (Expo) app using the same FastAPI backend
- [ ] AR layer: camera view with ghost heat-map overlay
- [ ] Push notifications: "A ghost was spotted 500m from you"
