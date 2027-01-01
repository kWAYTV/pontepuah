FROM node:26-alpine AS build
WORKDIR /app
RUN npm install --global pnpm@12
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
RUN pnpm build

FROM caddy:2-alpine
COPY hosting/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist /srv
USER 1000
EXPOSE 8080
