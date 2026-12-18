# Docker Starter — Week 1 (Mohit)

This is a starter, not the finished team project. There is no placeholder app
pretending to be the auditor: if the real entry point is missing, the container
prints a clear error and stops.

## What it gives

Python 3.12 (SRS needs 3.11+), pip 22.2+, Node.js 22 LTS with npm, SQLite,
and Streamlit/Plotly from the placeholder `requirements.txt` (unpinned placeholders). No secrets are included.

## Honest status

Docker was **not available** in the environment where Week 1 was prepared, so
this was **not build-tested**. Only the shell script syntax was checked
(`bash -n run.sh`). First real test, from this folder:

```bash
docker build -t pgcp-itiss-007 .
docker run --rm pgcp-itiss-007 python --version
docker run --rm pgcp-itiss-007 node --version
docker run --rm pgcp-itiss-007 npm --version
docker run --rm pgcp-itiss-007 sqlite3 --version
```

## One command

- Ubuntu: `./run.sh` (first time: `chmod +x run.sh`)
- Windows 10/11: start Docker Desktop, then run `run.bat`
- Then open http://localhost:8501

## Must be adjusted when the repo is ready

1. Confirm Charvi's repository folder structure, then move/copy the Dockerfile,
   `.dockerignore`, run scripts and the real `requirements.txt` to the repository
   root. The build context must contain the app: `COPY . .` only copies the
   folder the build is run from, so leaving these in `docker-starter/` would
   never include an app that lives elsewhere.
2. Set `APP_ENTRY` to the real Streamlit file (default `app.py`); `run.sh`/`run.bat` now pass it through, e.g. `APP_ENTRY=dashboard/app.py ./run.sh`.
3. Replace placeholder `requirements.txt` with real pinned team requirements.
4. Decide the SQLite cache location and add a volume if it must survive `--rm` (currently it would be lost). Also decide CLI use, pytest (dev vs runtime), pinned versions, and non-root user.
5. Build-test on Windows and Ubuntu, and record the result.
