FROM python:3.12-alpine AS build
WORKDIR /app
COPY build.py index.html game.js ./
RUN python build.py && mkdir -p dist/data

FROM nginxinc/nginx-unprivileged:stable-alpine
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 8080
