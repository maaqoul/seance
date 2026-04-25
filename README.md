# Séance

> *A location-aware social app for ghost encounters. Report sightings, swipe through the unknown, and match with others who felt the same presence.*

---

## The Name

**Séance** — a social gathering to communicate with the dead. It's mystical and communal by definition, which mirrors exactly what the app does: bring people together around shared paranormal experiences. Slightly eerie, slightly playful, short enough for an app icon.

---

## What It Is

Séance is the Tinder meets Reddit for ghost sightings:

- **Post a sighting** — drop a pin, upload a photo, describe what you encountered
- **Swipe & discover** — browse nearby sightings in a Tinder-style card stack
- **Match** — "I felt this too" connects two users who reported the same entity at the same spot
- **Community threads** — believers vs. skeptics debate every sighting
- **Ghost profiles** — entities that get reported repeatedly accumulate a crowd-sourced lore page

---

## Stack


| Layer            | Technology                  |
| ---------------- | --------------------------- |
| Backend API      | Python / FastAPI            |
| Database         | PostgreSQL + PostGIS        |
| Cache            | Redis                       |
| Media Storage    | S3 / Cloudflare R2          |
| Web Frontend     | Next.js (React)             |
| Mobile           | React Native (Expo)         |
| State Management | Zustand                     |
| Maps             | Mapbox GL JS                |
| Auth             | JWT + OAuth (Google, Apple) |


---

## Project Structure

```
seance/
├── backend/              Python FastAPI backend
│   ├── main.py
│   ├── requirements.txt
│   ├── routes/           API route handlers
│   ├── models/           SQLAlchemy models
│   ├── services/         Business logic
│   └── core/             Config, auth, DB session
├── frontend/             Next.js web app
│   ├── app/              App Router pages
│   ├── components/       Reusable UI components
│   ├── lib/              API client, utils
│   └── public/
├── mobile/               React Native (Expo) — Phase 4
└── docs/
    ├── architecture.md   Full architecture breakdown
    └── api.md            API reference
```

---

## Roadmap

### Phase 1 — Core Loop (MVP)

- User signup / login
- Post a sighting (location, photo, description)
- Browse sightings feed (list + map view)
- React to a sighting ("I felt this too")
- Basic ghost entity page (aggregated sightings at a location)

### Phase 2 — The Tinder Layer

- Swipe card interface for nearby sightings
- Match system — users who reported the same entity get connected
- DM between matched users
- Sighting credibility score

### Phase 3 — Ghost Lore & Community

- Ghost entity pages auto-generated from clustered sightings
- Comment threads with believer / skeptic flair
- Badges: Ghost Hunter, Séance Master, etc.
- Community sighting verification vote

### Phase 4 — Mobile App

- React Native (Expo) app on the same FastAPI backend
- AR layer: camera view with ghost heat-map overlay
- Push notifications: "A ghost was spotted 500m from you"

---

## Getting Started

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

See `[docs/architecture.md](docs/architecture.md)` for the full technical breakdown.