import os
from pathlib import Path
import psycopg

from generate_seed_data import generate_all

TABLES_PK = [
    ("especialidades", "especialidade_id"),
    ("unidades_hospitalares", "unidade_id"),
    ("convenios", "convenio_id"),
    ("diagnosticos_cid", "cid_id"),
    ("medicos", "medico_id"),
    ("leitos", "leito_id"),
    ("pacientes", "paciente_id"),
    ("atendimentos", "atendimento_id"),
]

def main() -> None:
    conninfo = (
        f"host={os.environ['PGHOST']} "
        f"port={os.environ.get('PGPORT', '5432')} "
        f"dbname={os.environ['PGDATABASE']} "
        f"user={os.environ['PGUSER']} "
        f"password={os.environ['PGPASSWORD']}"
    )

    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            # Idempotência: se já houver atendimentos, não recarrega
            cur.execute("SELECT EXISTS (SELECT 1 FROM atendimentos LIMIT 1);")
            if cur.fetchone()[0]:
                return

            seed_dir = Path("/tmp/seed")
            generate_all(out_dir=seed_dir, n_atendimentos=10000, seed=42)

            for table, pk_col in TABLES_PK:
                csv_path = seed_dir / f"{table}.csv"
                with csv_path.open("r", encoding="utf-8") as f:
                    cols = f.readline().strip()
                    f.seek(0)
                    copy_sql = (
                        f"COPY {table} ({cols}) FROM STDIN "
                        "WITH (FORMAT csv, HEADER true, NULL '');"
                    )
                    with cur.copy(copy_sql) as copy:
                        copy.write(f.read())

                cur.execute(
                    "SELECT setval(pg_get_serial_sequence(%s, %s), "
                    f"COALESCE((SELECT MAX({pk_col}) FROM {table}), 1));",
                    (table, pk_col),
                )

        conn.commit()

if __name__ == "__main__":
    main()