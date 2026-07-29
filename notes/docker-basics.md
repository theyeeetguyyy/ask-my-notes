---
tags: [devops, containers]
---
# Docker basics

Containers package an app with its dependencies so it runs the same everywhere.

## Images and containers

An image is a read-only template. A container is a running instance of an image. `docker run -it ubuntu bash` starts an interactive shell in a fresh container.

List running containers with `docker ps`, and add `-a` to include stopped ones. Remove a container with `docker rm <id>`.

## Cleaning up

`docker system prune` removes stopped containers, unused networks and dangling images. Add `--volumes` only if you are sure, it deletes unused volumes too and that data is gone for good.

## Port mapping

Use `-p 8080:80` to expose port 80 inside the container on port 8080 of the host. If the page does not load, check that the app listens on `0.0.0.0` and not only on `127.0.0.1`.

## Dockerfile tips

Put the lines that change rarely (installing dependencies) before the lines that change often (copying source), so the build cache stays useful. Prefer small base images such as `python:3.12-slim`.
