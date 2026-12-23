# This image already includes pg_dump and psql 17, which the copy script needs.
# Keep the postgres version in docker-compose.yaml on the same major version.
FROM apache/airflow:2.10.5-python3.12

# dbt gets its own environment, so its packages cannot clash with Airflow's
RUN python -m venv /home/airflow/dbt-venv \
    && /home/airflow/dbt-venv/bin/pip install --no-cache-dir dbt-core==1.9.1 dbt-postgres==1.9.0
