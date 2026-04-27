# Voyager Journal — AI Travel Planner

## Original Problem Statement
Create an AI travel planner web app. The opening flow asks for destination + calendar (with suggestions) and food preferences. The next page shows flight availability, places to visit with map directions, and a full day-by-day travel guide (where to visit, where to eat lunch and dinner, with descriptions of why each place is a must-visit) — using image and map APIs. Provide a `.env` for API keys and the full file list.

## Architecture
- **Backend**: FastAPI on `:8001`, MongoDB via `motor`, AI via **Groq** (`llama-3.3-70b-versatile`).
- **Frontend**: React 19 + React Router 7, Tailwind, shadcn/ui (Calendar, Popover), `sonner` for toasts, `lucide-react` icons.
- **Maps**: Google Maps Embed (when `REACT_APP_GOOGLE_MAPS_KEY` is set) → falls back to OpenStreetMap.
- **Images**: Unsplash API (when `UNSPLASH_ACCESS_KEY` is set) → falls back to `source.unsplash.com`.

## File Inventory
**Backend (`/app/backend/`)**
- `server.py` – API + Groq + Mongo + Unsplash
- `.env` – `MONGO_URL`, `DB_NAME`, `CORS_ORIGINS`, `GROQ_API_KEY`, `GROQ_MODEL`, `UNSPLASH_ACCESS_KEY`, `GOOGLE_MAPS_API_KEY`, `AMADEUS_API_KEY`, `AMADEUS_API_SECRET`
- `requirements.txt` – pinned with `groq` SDK

**Frontend (`/app/frontend/src/`)**
- `App.js`, `App.css`, `index.css`
- `pages/Landing.jsx`, `pages/Planner.jsx`, `pages/Results.jsx`
- `components/PlaceCard.jsx`, `components/FlightCard.jsx`, `components/ItineraryDay.jsx`, `components/MapView.jsx`
- `lib/api.js` – axios wrapper

## Endpoints
- `GET  /api/` healthcheck
- `GET  /api/destinations/suggest?q=` curated suggestions
- `POST /api/plan` AI day-by-day itinerary (Groq)
- `POST /api/flights/search` AI flight options + mock fallback
- `POST /api/place-image` Unsplash image lookup
- `POST /api/plans` save plan / `GET /api/plans` list plans

## What's Implemented (Feb 2026)
- Editorial Scandinavian-journal UI (Playfair Display + Work Sans + IBM Plex Mono)
- 3-step planner (destination + suggestions, date-range calendar, food taste tags)
- Cover + flights bento + places-with-map + day-by-day journal + tips
- Graceful empty-key behavior on every external integration

## P1 Backlog
- Save & shareable trip URLs (`/results/:id`)
- Print/PDF export of the journal
- Real flight integration via Amadeus when keys provided
- Multi-trip dashboard

## P2 Backlog
- Login + saved travel history
- Google Maps directions polylines between consecutive itinerary stops
- Email a journal to yourself (Resend)
