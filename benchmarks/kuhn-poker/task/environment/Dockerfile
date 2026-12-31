FROM python:3.13-slim AS player
WORKDIR /task
COPY --chmod=755 poker /usr/local/bin/poker

FROM python:3.13-slim
WORKDIR /task
COPY kuhn.py world.py ./
