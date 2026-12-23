# Dockerized ELT Pipeline with Postgres, dbt and Airflow

A complete ELT setup that runs on one laptop. Every day it copies a source database into a separate analytics database, turns the raw tables into a report-ready one, and tests the result. If the copy or a test fails, the run stops and Airflow shows where.

**Stack:** Docker Compose · PostgreSQL · Python · dbt · Airflow · pgAdmin

The repository name says "retailer", but the sample data is about films, actors and film categories.

## The problem

Reports that query a live application database slow it down and break when its tables change. This setup keeps the two apart: the application keeps its database, and analysts get their own copy with clean, tested tables.

## How it works

```mermaid
flowchart LR
    A[(Source<br/>Postgres)] -->|pg_dump| B[Python script]
    B -->|psql| C[(Destination<br/>raw copy)]
    C --> D[dbt models<br/>and tests]
    D --> E[film_ratings<br/>in the analytics schema]
```

1. The source database starts with sample data from `source_db_init/init.sql`.
2. A Python script waits for both databases, dumps the source and loads it into the destination.
3. dbt builds five models and runs 21 tests on them. The main model, `film_ratings`, gives each film a rating category and a list of its actors.
4. Airflow runs both steps once a day and retries a failed step.

## Decisions worth explaining

- **Fail loudly.** The script stops with an error if the dump or the load fails, so dbt never builds on half-copied data.
- **All or nothing.** The load runs in one transaction. If it breaks halfway, the previous copy stays in place.
- **Safe to rerun.** Each run replaces the raw tables, so running it twice gives the same result as running it once.
- **Wait until ready, not just started.** Health checks hold back each step until the databases accept connections.
- **Keep dbt away from Airflow's packages.** dbt has its own Python environment inside the Airflow image, which avoids dependency conflicts.
- **Keep raw and modelled data apart.** The copy lands in `public`, and dbt writes to `analytics`.
- **Keep credentials out of the code.** Settings come from an `.env` file that Git ignores, and passwords are never written to the log.

## Run it

You need Docker.

```bash
git clone https://github.com/Liao993/Retailer_ELT_Data_Engineering.git
cd Retailer_ELT_Data_Engineering
cp .env.example .env      # then change the passwords

# Run the pipeline once
docker compose up -d source_postgres destination_postgres pgadmin
docker compose run --rm dbt

# Or schedule it with Airflow
docker compose --profile airflow up -d
```

Airflow is at `localhost:8080`, where you can switch on the `elt_and_dbt` DAG. pgAdmin is at `localhost:5050`.

---

Built by **Henry Liao**, data and analytics engineer. More projects on my [GitHub profile](https://github.com/Liao993), and I write about data and AI engineering on [Medium](https://medium.com/@lhungen).
