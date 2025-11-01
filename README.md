# uv-practice

Django project prepared for development inside Docker. This repository demonstrates running a Django 5 app with a Docker container and includes notes on using uv (a project/tool wrapper) or switching to uvicorn (ASGI) for production.

## What this repo contains

- A minimal Django project (apps under `department/`, core settings in `core/`).
- `Dockerfile` and `docker-compose.yml` for development container setup.
- `pyproject.toml` defines the Python project and dependencies.

## Goals

- Run the Django app inside Docker for local development.
- Show how to run management commands, migrations, and collect static files inside the container.
- Tips for switching from the current development server to an ASGI server (uvicorn) for production.

---

## Prerequisites

- Docker (20.10+) and docker-compose (or Docker Compose v2) installed on your machine.
- Recommended: a UNIX-like environment (Linux/macOS)

## Quick start — Development (docker-compose)

The repository includes a `docker-compose.yml` service named `web` (container name: `django-dev`). It mounts the project directory into the container so Python code edits are reflected immediately.

1. Build and start the container (detached):

```bash
docker-compose up --build -d
```

2. Watch logs:

```bash
docker-compose logs -f web
```

3. Run migrations (after the container is running):

```bash
docker-compose exec django-dev python manage.py migrate
```

4. Create a superuser (optional):

```bash
docker-compose exec django-dev python manage.py createsuperuser
```

5. Collect static files (if you add static assets):

```bash
docker-compose exec django-dev python manage.py collectstatic --noinput
```

6. Run ad-hoc management commands:

```bash
docker-compose exec django-dev python manage.py <command>
# or one-off run without the long-lived container
docker-compose run --rm web python manage.py <command>
```

The app will be available at http://localhost:8000 (mapped by `ports: "8000:8000"` in `docker-compose.yml`).

### Notes about persistence

- The compose configuration mounts the repository into `/app` inside the container. This means the `db.sqlite3` file (if created) lives in your project directory on the host and will persist between container restarts.

---

## About the Dockerfile in this repo

The current `Dockerfile` uses a wrapper/tool named `uv` (installed in the image) to install dependencies from `pyproject.toml` with a command like `uv pip install --system -r pyproject.toml`.

If you prefer a simpler approach with pip and a `requirements.txt`, you can replace the dependency-install lines with:

```dockerfile
# Example replacement using pip + requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
```

Or install `uvicorn`/`uv`-specific tooling explicitly if you want to keep using it.

Currently the Dockerfile and compose command start Django using the development server:

```text
CMD ["python", "-u", "manage.py", "runserver", "0.0.0.0:8000"]
```

This is fine for development but is not suitable for production. See the ASGI / uvicorn section below for production hints.

---

## Running with ASGI / uvicorn (recommended for production)

To run Django with an ASGI server use `uvicorn` and point it at the project's ASGI application (typically `core.asgi:application`). Example command:

```bash
uvicorn core.asgi:application --host 0.0.0.0 --port 8000 --workers 4
```

To use `uvicorn` inside Docker, modify `Dockerfile` CMD and add `uvicorn` to your dependencies (e.g., in `pyproject.toml` or `requirements.txt`). Example `CMD` to put in your Dockerfile for production:

```dockerfile
CMD ["uvicorn", "core.asgi:application", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

For a more production-ready deployment consider using a process manager (systemd, docker swarm/k8s) and a reverse proxy (Nginx) in front of uvicorn/gunicorn.

---

## Environment variables and production considerations

- Never keep `DEBUG = True` or the hard-coded `SECRET_KEY` in production. Use environment variables or a secrets manager.
- The current `core/settings.py` has DEBUG=True and a hard-coded SECRET_KEY — change these for production.
- Use the `env_file:` or `environment:` section in `docker-compose.yml` to pass `DEBUG`, `SECRET_KEY`, and `ALLOWED_HOSTS` safely during development.

Example `.env` usage in `docker-compose.yml`:

```yaml
services:
	web:
		env_file: .env
```

Example `.env` contents:

```env
DEBUG=0
SECRET_KEY=replace-with-secure-secret
ALLOWED_HOSTS=localhost,127.0.0.1
```

---

## Troubleshooting

- Port already in use: stop services using port 8000 or change the mapped port in `docker-compose.yml`.
- Migrations not applied: remember to run `python manage.py migrate` inside the container after starting it.
- Static files missing: run `collectstatic` and verify `STATIC_URL`/`STATIC_ROOT` are configured if serving static files in production.
- Permission issues writing files: check the ownership of bind-mounted files on the host.

---

## Recommended next steps / improvements

- Use a multi-stage Dockerfile to produce a smaller production image and avoid shipping build dependencies.
- Add a non-root user in the Dockerfile and set appropriate file ownership.
- Replace SQLite with PostgreSQL (add a `db` service to `docker-compose.yml`) for production-like testing.
- Add healthchecks and a production `docker-compose.prod.yml` or Kubernetes manifests for deployment.
- Add CI to build and test containers.

---

If you'd like, I can:

- Update the `Dockerfile` to use `uvicorn` and a multi-stage build.
- Add a `docker-compose.prod.yml` that uses a different CMD and env settings.
- Convert the installation steps to use a `requirements.txt` instead of the `uv` tool.

Tell me which of the above you'd like next and I'll implement it.

---

Happy hacking — your app should be reachable at http://localhost:8000 after starting the compose service.


