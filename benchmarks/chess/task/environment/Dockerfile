FROM node:22-bookworm-slim AS player
WORKDIR /task
COPY --chmod=755 chess /usr/local/bin/chess

FROM node:22-bookworm-slim
WORKDIR /task
COPY package*.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY world.js .
