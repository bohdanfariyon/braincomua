FROM python:3.9
LABEL maintainer="bohdanfariyon"

ENV PYTHONUNBUFFERED=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
ARG DEBIAN_FRONTEND=noninteractive


RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    build-essential \
    wget \
    gnupg \
    unzip \
    && mkdir -p /usr/share/keyrings \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /usr/share/keyrings/google-chrome.gpg \
    && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

COPY ./requirements.txt /tmp/requirements.txt
COPY ./requirements.dev.txt /tmp/requirements.dev.txt
COPY ./braincomua_project /braincomua_project
COPY ./modules /modules

WORKDIR /braincomua_project
EXPOSE 8000
ARG DEV=false


RUN python -m venv /py && \
    /py/bin/pip install --upgrade pip && \
    /py/bin/pip install -r /tmp/requirements.txt && \
    if [ "$DEV" = "true" ]; then \
        /py/bin/pip install -r /tmp/requirements.dev.txt ; \
    fi


RUN mkdir -p $PLAYWRIGHT_BROWSERS_PATH && \
    /py/bin/playwright install chromium && \
    /py/bin/playwright install-deps chromium


RUN adduser --disabled-password django-user && \
    mkdir -p /home/django-user/.cache && \
    mkdir -p /home/django-user/.wdm && \
    chown -R django-user:django-user $PLAYWRIGHT_BROWSERS_PATH && \
    chown -R django-user:django-user /home/django-user/ && \
    chown -R django-user:django-user /py && \
    chmod -R 755 $PLAYWRIGHT_BROWSERS_PATH

ENV PATH="/py/bin:$PATH"


ENV WDM_LOCAL=1
ENV WDM_LOG_LEVEL=0

USER django-user