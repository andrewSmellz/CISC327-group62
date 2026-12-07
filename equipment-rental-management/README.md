# Equipment Rental Management (ERM)

A small Flask REST API for tracking equipment, renters, and rentals. Data is
stored **in memory** (plain Python objects, no database) and is reset every
time the app restarts — this project is meant to run before you've covered
databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete equipment and renters, and
check equipment in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Equipment | `/ui/equipment` |
| Renters | `/ui/renters` |
| Rentals | `/ui/rentals` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Equipment**: `id, name, category, total_units, available_units, damage_notes`
- **Renter**: `id, name, email, membership_date`
- **Rental**: `id, equipment_id, renter_id, rental_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/equipment` | List all equipment |
| POST | `/equipment` | Add an equipment item |
| GET | `/equipment/<id>` | Get one equipment item |
| PUT | `/equipment/<id>` | Update an equipment item |
| DELETE | `/equipment/<id>` | Delete an equipment item |
| PATCH | `/equipment/<id>/damage` | Record damage on an equipment item (`description`) |
| POST | `/rentals/<id>/reminder` | Send a return reminder to the renter of an active rental |
| GET | `/renters` | List all renters |
| POST | `/renters` | Create a renter |
| GET | `/renters/<id>` | Get one renter |
| PUT | `/renters/<id>` | Update a renter |
| DELETE | `/renters/<id>` | Delete a renter |
| POST | `/rentals` | Check out equipment (`equipment_id`, `renter_id`) |
| PUT | `/rentals/<id>/return` | Return rented equipment |
| GET | `/rentals?renter_id=&equipment_id=` | Look up rentals |
| GET | `/rentals/overdue` | List overdue rentals | 

## Tests

Unit and API tests:
```bash
python -m pytest --ignore=tests/e2e --cov=app --cov-report=term-missing --cov-fail-under=90
```

## end to end tests

The E2E tests use Playwright to drive a real Chromium browser through the web
UI. They need the app running at `http://127.0.0.1:5000`, this works either 
locally or in Docker.

1. Start the app in one terminal, using **either** option:
   - locally: `python run.py`
   - if using Docker see the next section
2. In a second terminal, with the virtual environment active, run:

```bash
python -m pytest tests/e2e -v --headed
```

## Docker

The image contains the same Flask app. The container listens on
`0.0.0.0` and **exposes port 5000**.

Run these from the `equipment-rental-management/` folder:

```bash
# build the image
docker build -t cisc327-a4 .

# run the container and access at http://127.0.0.1:5000
docker run --rm -p 5000:5000 cisc327-a4
```

To stop the container, press `Ctrl+C` in the terminal where it is running, or
run `docker ps` to find its ID and then `docker stop <container id>` from another terminal.

### Pull the published image

The image is also available on Docker Hub:
https://hub.docker.com/r/andrewnaquino/cisc327-a4

```bash
docker pull andrewnaquino/cisc327-a4:latest
docker run --rm -p 5000:5000 andrewnaquino/cisc327-a4:latest
```