# Travel Planner API

A REST API for managing travel projects and places from the [Art Institute of Chicago](https://api.artic.edu/docs/).

## Tech Stack

- Python 3.12 + Django 5.2 + Django REST Framework
- SQLite (default)
- uv for dependency management

## Setup & Run

### Option 1 — Local (uv)

```bash
# Install dependencies
uv sync

# Apply migrations
uv run python manage.py migrate

# Create a user
uv run python manage.py createsuperuser

# Start the server
uv run python manage.py runserver
```

The API will be available at http://localhost:8000

### Option 2 — Docker

```bash
docker compose up --build
```

> The Docker image auto-applies migrations on startup. Create a superuser via:
> ```bash
> docker compose exec api uv run python manage.py createsuperuser
> ```

## Authentication

All endpoints require **HTTP Basic Authentication**.

```
Authorization: Basic base64(username:password)
```

## API Documentation

- **Swagger UI**: http://localhost:8000/api/docs/
- **OpenAPI schema**: http://localhost:8000/api/schema/

## Endpoints

### Projects

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `/api/projects/` | List all projects (paginated, filterable) |
| `POST` | `/api/projects/` | Create project (optionally with places) |
| `GET` | `/api/projects/{id}/` | Get single project with places |
| `PATCH` | `/api/projects/{id}/` | Update project info |
| `DELETE` | `/api/projects/{id}/` | Delete project (blocked if any place is visited) |

#### Query parameters for listing

| Param | Description |
|-------|-------------|
| `is_completed` | Filter by completion status (`true`/`false`) |
| `start_date_from` | Filter by start date (YYYY-MM-DD) |
| `start_date_to` | Filter by start date (YYYY-MM-DD) |
| `ordering` | Sort by `created_at`, `start_date`, `name` (prefix `-` for desc) |
| `page` | Page number |

### Places

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `/api/projects/{id}/places/` | List places in a project |
| `POST` | `/api/projects/{id}/places/` | Add a place (validated against Art Institute API) |
| `GET` | `/api/projects/{id}/places/{place_id}/` | Get single place |
| `PATCH` | `/api/projects/{id}/places/{place_id}/` | Update notes / mark as visited |

## Example Requests

### Create a project with places

```bash
curl -X POST http://localhost:8000/api/projects/ \
  -u admin:admin \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Chicago Art Tour",
    "description": "Visiting the best artworks",
    "start_date": "2025-06-01",
    "places": [
      {"external_id": 27992, "notes": "Must see!"},
      {"external_id": 129884}
    ]
  }'
```

### Add a place to an existing project

```bash
curl -X POST http://localhost:8000/api/projects/1/places/ \
  -u admin:admin \
  -H "Content-Type: application/json" \
  -d '{"external_id": 27992, "notes": "Iconic painting"}'
```

### Mark a place as visited

```bash
curl -X PATCH http://localhost:8000/api/projects/1/places/1/ \
  -u admin:admin \
  -H "Content-Type: application/json" \
  -d '{"is_visited": true}'
```

## Business Rules

- A project can have **1–10 places**
- The same artwork cannot be added to the same project twice
- A project is **automatically marked as completed** when all its places are visited
- A project **cannot be deleted** if any of its places are marked as visited
- Place data (title, artist, image) is fetched from the Art Institute of Chicago API and **cached for 1 hour**

## Finding Artwork IDs

Browse artworks at https://www.artic.edu/collection or search via:

```bash
curl "https://api.artic.edu/api/v1/artworks/search?q=sunday+seurat&fields=id,title"
```
