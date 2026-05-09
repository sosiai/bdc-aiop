# Stage 0, build stage
FROM node:20-alpine AS build-stage

WORKDIR /app/frontend

# Copy package files
COPY frontend/package.json frontend/pnpm-lock.yaml ./

# Install pnpm
RUN npm install -g pnpm

# Install dependencies
RUN pnpm install --frozen-lockfile || pnpm install

# Copy source files
COPY frontend/ ./

# Build
RUN pnpm run build


# Stage 1, based on Nginx, to serve the app
FROM nginx:alpine

COPY --from=build-stage /app/dist/ /usr/share/nginx/html/

# Copy nginx config from the frontend directory in the build context
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
