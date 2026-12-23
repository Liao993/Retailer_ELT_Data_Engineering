# Dockerized ELT Pipeline with Postgres and dbt

A small, complete ELT setup in containers. It copies data from one Postgres database to another, then uses dbt to turn the raw tables into a report-ready one. I built it to learn how the pieces of a data platform connect.

**Stack:** Docker Compose · PostgreSQL · Python · dbt · Airflow (in progress) · pgAdmin

The repository name says "retailer", but the sample data is about films, actors and film categories.

## How it works

```mermaid
flowchart LR
    A[(Source<br/>Postgres)] -->|pg_dump| B[Python script]
    B -->|psql| C[(Destination<br/>Postgres)]
    C --> D[dbt models]
    D --> E[film_ratings table]
```

1. The source database starts with sample data from `source_db_init/init.sql`.
2. A Python script waits for Postgres, dumps the source and loads it into the destination.
3. dbt builds five models. The main one, `film_ratings`, gives each film a rating category and a list of its actors.

pgAdmin runs alongside so you can look at both databases in a browser.

## Decisions worth explaining

- **Wait for the database, then start.** Containers start in order but are not always ready in order. The script retries up to five times before giving up.
- **Keep credentials out of the code.** Database settings come from an `.env` file that Git ignores.
- **Put reusable logic in a macro.** The rating rules live in one dbt macro and not in a single model.
- **Keep the two databases separate.** The transformation never touches the source system.

## Run it

You need Docker, and a dbt profile named `custom_postgres_dbt` in `~/.dbt/profiles.yml` that points to the destination database. Name that database `destination_db`, which the dbt sources expect.

Create an `.env` file with the `SOURCE_*`, `DESTINATION_*` and `PGADMIN_*` values used in `docker-compose.yaml`, then run:

```bash
docker compose up -d source_postgres destination_postgres pgadmin
docker compose run --rm elt_script python /elt_script.py
docker compose run --rm dbt_server
```

pgAdmin is at `localhost:5050`.

## Status and next steps

The database copy and dbt steps are the core of the project. Airflow is not finished:

- The DAG calls the copy script while Airflow is reading the file, not when the task runs.
- The scheduler container needs its volume and port settings corrected.

Two smaller fixes are also on the list: some dbt tests refer to columns that do not exist in the models, and the script should stop printing database passwords to its log.

## Credit

The project follows the structure of the [freeCodeCamp Data Engineering Course for Beginners](https://www.freecodecamp.org/news/learn-the-essentials-of-data-engineering) by Justin Chau.

---

Built by **Henry Liao**, data and analytics engineer. More projects on my [GitHub profile](https://github.com/Liao993), and I write about data and AI engineering on [Medium](https://medium.com/@lhungen).
