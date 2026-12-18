FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium xvfb xauth zenity xdotool python3 python3-venv
