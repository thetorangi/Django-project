# Docker Setup for IA Django Project

This Docker setup is updated specifically for your Django authentication + market + weather platform. fileciteturn0file0

---

# Dockerfile

Create a file named:

```text
Dockerfile
```

Add:

```dockerfile
FROM python:3.12-slim

# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Upgrade pip and install dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy project files
COPY . .

# Create static directory
RUN mkdir -p /app/staticfiles

# Expose port
EXPOSE 8000

# Start command
CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --noinput && python manage.py runserver 0.0.0.0:8000"]
```

---

# .dockerignore

Create:

```text
.dockerignore
```

Add:

```dockerignore
__pycache__/
*.pyc
*.pyo
*.pyd
.env
venv/
.venv/
db.sqlite3
staticfiles/
media/
.git/
*.log
```

---

# requirements.txt

If not already generated:

```bash
pip freeze > requirements.txt
```

---

# Build Docker Image

Run from project root:

```bash
docker build -t ia-django-app .
```

---

# Run Docker Container

```bash
docker run -p 8000:8000 ia-django-app
```

---

# Open Project

```text
http://localhost:8000
```

---

# Useful Commands

## Stop Container

```bash
docker ps

docker stop <container_id>
```

## Remove Container

```bash
docker rm <container_id>
```

## Remove Image

```bash
docker rmi ia-django-app
```

---

# Recommended Production Upgrade

For production:

* Replace `runserver` with `gunicorn`
* Use PostgreSQL container
* Add Redis if Celery is used
* Use Docker Compose
* Serve static files using Nginx

Example production command:

```dockerfile
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

---

# Common Docker Errors

## Docker daemon not running

Start:

* Docker Desktop on Mac

Then verify:

```bash
docker ps
```

---

# Optional .env Example

```env
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=*

SOCIAL_AUTH_GOOGLE_OAUTH2_KEY=
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET=
SOCIAL_AUTH_FACEBOOK_KEY=
SOCIAL_AUTH_FACEBOOK_SECRET=
```
