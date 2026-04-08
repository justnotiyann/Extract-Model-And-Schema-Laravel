#!/usr/bin/env python3

import re
import pymysql
from pathlib import Path
from dotenv import dotenv_values
import click

# ======================
# UTIL
# ======================

def guess_table_name(model_name):
    name = re.sub(r'(?<!^)(?=[A-Z])', '_', model_name).lower()
    return name + "s"

def extract_table_name_from_model(file_path):
    content = Path(file_path).read_text(encoding="utf-8", errors="ignore")

    # cek explicit table name
    match = re.search(r"protected\s+\$table\s*=\s*['\"](.*?)['\"]", content)
    if match:
        return match.group(1)

    # fallback ke nama class
    class_match = re.search(r"class\s+(\w+)", content)
    if class_match:
        return guess_table_name(class_match.group(1))

    return None

def get_all_models(path):
    return list(Path(path).rglob("*.php"))

def fetch_table_schema(connection, table_name):
    with connection.cursor() as cursor:
        cursor.execute(f"DESCRIBE `{table_name}`")
        return cursor.fetchall()

def format_markdown(table_name, columns):
    md = f"## Table: `{table_name}`\n\n"
    md += "| Column | Type | Null | Key | Default | Extra |\n"
    md += "|--------|------|------|-----|---------|-------|\n"

    for col in columns:
        md += f"| {col['Field']} | {col['Type']} | {col['Null']} | {col['Key']} | {col['Default']} | {col['Extra']} |\n"

    return md + "\n\n"

# ======================
# ENV LOADER
# ======================

def load_laravel_env():
    env_path = Path(".env")

    if not env_path.exists():
        raise Exception("❌ .env tidak ditemukan. Jalankan script di root Laravel project.")

    return dotenv_values(env_path)

# ======================
# DATABASE HELPER
# ======================

def build_db_config(env, database):
    return {
        "host": env.get("DB_HOST", "127.0.0.1"),
        "user": env.get("DB_USERNAME", "root"),
        "password": env.get("DB_PASSWORD", ""),
        "database": database,
        "cursorclass": pymysql.cursors.DictCursor
    }

def choose_database(connection):
    with connection.cursor() as cursor:
        cursor.execute("SHOW DATABASES")
        dbs = [row[f"Database"] for row in cursor.fetchall()]

    click.echo("\nDaftar database:")
    for i, db in enumerate(dbs, 1):
        click.echo(f"{i}. {db}")

    choice = click.prompt("Pilih nomor database", type=int)

    if choice < 1 or choice > len(dbs):
        raise Exception("Pilihan tidak valid")

    return dbs[choice - 1]

# ======================
# CLI
# ======================

@click.command()
@click.option("--database", required=False, help="Nama database")
@click.option("--output", default="schema_dump.md", help="File output")
@click.option("--models-path", default="app/Models", help="Path model Laravel")
def run(database, output, models_path):

    env = load_laravel_env()

    # STEP 1: Tentukan database
    if not database:
        database = env.get("DB_DATABASE")

    # kalau masih kosong → kasih pilihan
    if not database:
        temp_config = build_db_config(env, None)
        temp_config.pop("database", None)

        connection = pymysql.connect(**temp_config)
        database = choose_database(connection)
        connection.close()
    else:
        # tetap kasih opsi override manual
        click.echo(f"Database terpilih: {database}")

    # STEP 2: connect DB
    db_config = build_db_config(env, database)

    try:
        connection = pymysql.connect(**db_config)
    except Exception as e:
        raise Exception(f"Gagal konek ke database: {e}")

    # STEP 3: ambil model
    models = get_all_models(models_path)

    if not models:
        raise Exception(f"Tidak ada model ditemukan di: {models_path}")

    output_md = "# Laravel Model Schema Dump\n\n"

    # STEP 4: loop model
    for model_file in models:
        table_name = extract_table_name_from_model(model_file)

        if not table_name:
            print(f"[SKIP] {model_file}")
            continue

        try:
            columns = fetch_table_schema(connection, table_name)
            output_md += format_markdown(table_name, columns)
            print(f"[OK] {table_name}")
        except Exception as e:
            print(f"[ERROR] {table_name}: {e}")

    connection.close()

    # STEP 5: write file
    Path(output).write_text(output_md, encoding="utf-8")

    print(f"\nDone. Output: {output}")

# ======================
# ENTRY
# ======================

if __name__ == "__main__":
    run()
