# Séance — API Reference

The FastAPI backend auto-generates interactive API docs at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

This file documents conventions and non-obvious details not captured by OpenAPI.

---

## Authentication

All protected endpoints require a Bearer token in the `Authorization` header:

```
Authorization: Bearer <access_token>
```

Access tokens expire after 15 minutes. Use `POST /auth/refresh` with the refresh token to get a new access token.

---

## Pagination

List endpoints accept `limit` (default 20, max 100) and `offset` query params.

---

## Geo Parameters

Endpoints that return location-aware results require:

| Param | Type | Description |
|---|---|---|
| `lat` | float | Latitude (WGS84) |
| `lng` | float | Longitude (WGS84) |
| `radius_m` | int | Search radius in meters (default varies) |

---

## Error Format

```json
{
  "detail": "Human-readable error message"
}
```

---

## Endpoints Summary

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /auth/register | — | Create account |
| POST | /auth/login | — | Get tokens |
| POST | /auth/refresh | — | Refresh access token |
| GET | /auth/me | ✓ | Current user |
| GET | /sightings | — | Geo-filtered sightings feed |
| POST | /sightings | ✓ | Post a sighting |
| GET | /sightings/{id} | — | Single sighting |
| DELETE | /sightings/{id} | ✓ | Delete own sighting |
| POST | /sightings/{id}/react | ✓ | React to a sighting |
| GET | /feed/swipe | ✓ | Swipe card batch |
| POST | /feed/swipe/{id}/pass | ✓ | Skip a card |
| POST | /feed/swipe/{id}/felt | ✓ | "I felt this" + match check |
| GET | /entities | — | Ghost entities near location |
| GET | /entities/{id} | — | Entity lore page |
| GET | /entities/{id}/sightings | — | All sightings for entity |
| GET | /matches | ✓ | My matches |
| GET | /matches/{id}/messages | ✓ | DM thread |
| POST | /matches/{id}/messages | ✓ | Send a message |
| POST | /media/upload-url | ✓ | Get presigned S3 upload URL |
| GET | /health | — | Health check |
