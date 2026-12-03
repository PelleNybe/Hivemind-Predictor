# Stage 1: Build Vue 3 production frontend
FROM node:22-slim AS frontend-builder

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
# Leave VITE_API_BASE_URL empty so production frontend uses same-origin Nginx proxy
ARG VITE_API_BASE_URL=""
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm run build

# Stage 2: Production runtime (Nginx + Gunicorn/Flask-SocketIO)
FROM python:3.12-slim

RUN apt-get update \
  && apt-get install -y --no-install-recommends nginx curl \
  && rm -rf /var/lib/apt/lists/* \
  && rm -f /etc/nginx/sites-enabled/default

COPY --from=ghcr.io/astral-sh/uv:0.10.4 /uv /uvx /bin/

WORKDIR /app

# Install backend dependencies (production only)
COPY backend/pyproject.toml backend/uv.lock ./backend/
RUN cd backend && uv sync --frozen --no-dev

# Copy backend source and built frontend
COPY backend/ ./backend/
COPY --from=frontend-builder /app/frontend/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

RUN mkdir -p /app/backend/uploads

EXPOSE 80 5001

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD curl -fsS http://127.0.0.1:5001/health || exit 1

CMD ["sh", "-c", "nginx && cd /app/backend && exec uv run gunicorn --worker-class gthread --threads 8 --workers 1 --timeout 300 --bind 0.0.0.0:5001 run:app"]
