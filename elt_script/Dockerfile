FROM python:3.12-slim-trixie

# pg_dump, psql and pg_isready, in the same major version as the databases
RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client-17 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY elt_script.py .

CMD ["python", "elt_script.py"]
