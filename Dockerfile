FROM python:3.11-slim

# Dependências do sistema (inclui Chromium)
RUN apt-get update && apt-get install -y \
    wget gnupg ca-certificates unzip fonts-liberation libnss3 libgconf-2-4 \
    libxss1 libasound2 libatk1.0-0 libgtk-3-0 libx11-6 xvfb \
    chromium chromium-driver --no-install-recommends \
  && rm -rf /var/lib/apt/lists/*

ENV CHROME_BIN=/usr/bin/chromium
ENV PATH="/usr/bin:${PATH}"

WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

# Porta não necessária para worker, mas útil se você quiser expor algo
EXPOSE 8000

# Start (troque por `python monitor_bot.py`)
CMD ["python", "monitor_bot.py"]
