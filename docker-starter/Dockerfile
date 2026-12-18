# PGCP-ITISS-007 Docker starter (Week 1, Mohit)
# STARTER ONLY: adjust APP_ENTRY and requirements when Charvi's repo
# structure and the real Streamlit entry point are confirmed.
# Not build-tested in the Week 1 environment (Docker was not available).
FROM python:3.12-slim-bookworm

# Node.js LTS + npm (copied from the official Node image)
COPY --from=node:22-bookworm-slim /usr/local/bin/node /usr/local/bin/node
COPY --from=node:22-bookworm-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

# SQLite command-line tool (Python's sqlite3 module is already included)
RUN apt-get update \
 && apt-get install -y --no-install-recommends sqlite3 ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# pip 22.2+ is required by the SRS; upgrade pip explicitly
RUN python -m pip install --no-cache-dir --upgrade "pip>=22.2"

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY . .

ENV APP_ENTRY=app.py \
    PYTHONUNBUFFERED=1
EXPOSE 8501

# Clear error instead of pretending a placeholder is the team project
CMD ["sh", "-c", "if [ ! -f \"$APP_ENTRY\" ]; then echo \"ERROR: $APP_ENTRY not found. Set APP_ENTRY to the real Streamlit entry point.\"; exit 1; fi; exec streamlit run \"$APP_ENTRY\" --server.address=0.0.0.0 --server.port=8501"]
