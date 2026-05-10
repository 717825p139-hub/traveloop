# Traveloop

Personalized travel planning app — Flask + MongoDB + vanilla HTML/CSS/JS.

## Setup

### 1. Prerequisites
- Python 3.10+
- MongoDB running locally (or a MongoDB Atlas URI)

### 2. Install dependencies
```bash
cd traveloop
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env and set your MONGO_URI and a strong SECRET_KEY
```

### 4. Run
```bash
python app.py
# Open http://localhost:5000
```

## Project structure

```
traveloop/
├── app.py               # App factory, extensions init
├── config.py            # Environment config
├── requirements.txt
├── .env.example
│
├── routes/
│   ├── auth.py          # Login, signup, logout
│   ├── trips.py         # Dashboard, CRUD trips, public share
│   ├── stops.py         # API: add/update/delete stops
│   ├── activities.py    # API: add/update/delete activities
│   ├── budget.py        # Budget breakdown view
│   ├── packing.py       # Packing checklist (page + API)
│   ├── notes.py         # Trip notes (page + API)
│   └── cities.py        # City search API
│
├── models/
│   └── user.py          # Flask-Login User wrapper
│
├── templates/
│   ├── base.html        # Nav, flash messages, layout
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html
│   ├── trips.html       # Trip list
│   ├── trip_detail.html # View/create/edit + itinerary builder
│   ├── budget.html      # Cost breakdown
│   ├── packing.html     # Packing checklist
│   ├── notes.html       # Trip journal
│   └── public_trip.html # Shareable read-only view
│
└── static/
    ├── css/style.css    # All styles
    └── js/main.js       # City autocomplete, alert dismiss
```

## MongoDB collections

| Collection      | Purpose                              |
|-----------------|--------------------------------------|
| `users`         | User accounts (hashed passwords)     |
| `trips`         | Trip metadata, budget, share token   |
| `stops`         | City stops per trip (ordered)        |
| `activities`    | Activities per stop (name, cost)     |
| `packing_items` | Packing checklist per trip           |
| `notes`         | Free-text notes per trip             |

## API endpoints

| Method | Path                              | Description              |
|--------|-----------------------------------|--------------------------|
| POST   | `/api/stops`                      | Add a stop to a trip     |
| PUT    | `/api/stops/<id>`                 | Update a stop            |
| DELETE | `/api/stops/<id>`                 | Delete stop + activities |
| POST   | `/api/activities`                 | Add activity to a stop   |
| PUT    | `/api/activities/<id>`            | Update activity          |
| DELETE | `/api/activities/<id>`            | Delete activity          |
| POST   | `/api/packing`                    | Add packing item         |
| POST   | `/api/packing/<id>/toggle`        | Toggle packed status     |
| DELETE | `/api/packing/<id>`               | Delete packing item      |
| POST   | `/api/notes`                      | Add note                 |
| PUT    | `/api/notes/<id>`                 | Update note              |
| DELETE | `/api/notes/<id>`                 | Delete note              |
| GET    | `/api/cities/search?q=<query>`    | City search autocomplete |

## Deployment tips

- Use `gunicorn app:create_app()` for production
- Store `SECRET_KEY` securely (never commit .env)
- Use MongoDB Atlas for cloud hosting
- Serve static files via nginx in production
