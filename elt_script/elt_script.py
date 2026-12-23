"""Copy the source Postgres database into the destination database.

Settings come from environment variables. Any failure stops the script with a
non-zero exit code, so Docker Compose and Airflow do not carry on with dbt.
"""
import os
import subprocess
import tempfile
import time


def database_config(prefix, default_host):
    """Read the connection settings for one database, e.g. SOURCE_DB."""
    return {
        "host": os.getenv(f"{prefix}_HOST", default_host),
        "dbname": os.environ[f"{prefix}_DB"],
        "user": os.environ[f"{prefix}_USER"],
        "password": os.environ[f"{prefix}_PASSWORD"],
    }


def wait_for_postgres(host, max_retries=5, delay_seconds=5):
    """Wait until PostgreSQL accepts connections, or raise after the last try."""
    for attempt in range(1, max_retries + 1):
        if subprocess.run(["pg_isready", "-h", host]).returncode == 0:
            return
        print(f"{host} is not ready (attempt {attempt}/{max_retries})")
        time.sleep(delay_seconds)
    raise RuntimeError(f"{host} did not become ready")


def run_postgres_tool(command, config):
    """Run pg_dump or psql. The password goes through the environment, not the log."""
    subprocess.run(
        [
            *command,
            "-h", config["host"],
            "-U", config["user"],
            "-d", config["dbname"],
            "-w",  # Never prompt for a password
        ],
        env={**os.environ, "PGPASSWORD": config["password"]},
        check=True,
    )


def main():
    source = database_config("SOURCE", "source_postgres_container")
    destination = database_config("DESTINATION", "destination_postgres_container")

    for config in (source, destination):
        wait_for_postgres(config["host"])

    print(f"Copying {source['dbname']} to {destination['dbname']}")
    with tempfile.TemporaryDirectory() as folder:
        dump_file = os.path.join(folder, "data_dump.sql")

        # --clean replaces existing tables, so the script can run every day.
        # --no-owner lets the two databases use different users.
        run_postgres_tool(
            ["pg_dump", "--clean", "--if-exists", "--no-owner", "--no-privileges", "-f", dump_file],
            source,
        )
        # One transaction: a failed load leaves the previous data in place.
        run_postgres_tool(
            ["psql", "--quiet", "--single-transaction", "-v", "ON_ERROR_STOP=1", "-f", dump_file],
            destination,
        )
    print("Copy finished")


if __name__ == "__main__":
    main()
