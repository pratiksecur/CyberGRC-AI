# ============================================================
# Stage 1 — Frontend build
# ============================================================
FROM node:22-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# Relative by default: the app talks to /api on its own origin,
# which nginx proxies to the backend. Override only to point the
# browser at a different host.
ARG VITE_API_URL=/api/v1
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build


# ============================================================
# Stage 2 — Nginx runtime
# ============================================================
FROM nginx:alpine

# Extra origin for the CSP connect-src. Empty when the API is
# same-origin, which it now is by default.
ARG VITE_API_ORIGIN=

# Remove default server configuration
RUN rm -f /etc/nginx/conf.d/default.conf

# Copy production Nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Inject API origin
RUN sed -i "s|__API_ORIGIN__|${VITE_API_ORIGIN}|g" /etc/nginx/nginx.conf

# Copy built frontend
COPY --from=builder /app/dist /usr/share/nginx/html

# Prepare directories for the unprivileged nginx user (UID 101)
RUN mkdir -p \
        /tmp/nginx/client_temp \
        /tmp/nginx/proxy_temp \
        /tmp/nginx/fastcgi_temp \
        /tmp/nginx/uwsgi_temp \
        /tmp/nginx/scgi_temp \
    && chown -R 101:101 /tmp/nginx \
    && chown -R 101:101 /usr/share/nginx/html \
    && chmod -R 755 /usr/share/nginx/html

EXPOSE 80

# Run the container as the nginx user.
USER 101:101

CMD ["nginx", "-g", "daemon off;"]