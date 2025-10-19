# =========================================
# ETL de Estatísticas de Ténis
# Autor: 26427
# Projeto TP01 - ISI
# Stack: Python + MySQL + Node-RED
# =========================================

import os
import re
import uuid
import logging
import pandas as pd
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

#  Logging (ficheiro + consola)
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

#mostrar na consola
_console = logging.StreamHandler()
_console.setLevel(logging.INFO)
_console.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%H:%M:%S"))
logging.getLogger("").addHandler(_console)

RUN_ID = uuid.uuid4().hex[:8]
logging.info(f"=== Início da execução ETL (run_id={RUN_ID}) ===")

#  Paths e .env
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.normpath(os.path.join(BASE_DIR, "../data/input"))
OUTPUT_DIR = os.path.normpath(os.path.join(BASE_DIR, "../data/output"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

load_dotenv(dotenv_path=os.path.join(BASE_DIR, ".env"))
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "tp1_db"),
}

logging.info(f"Script: {os.path.abspath(__file__)}")
logging.info(f"INPUT_DIR={INPUT_DIR} | OUTPUT_DIR={OUTPUT_DIR}")

#  Funções auxiliares
def clean_player(name):
    """Normaliza o nome do jogador: trim, collapse spaces, remove parênteses."""
    if pd.isna(name):
        return "Desconhecido"
    name = re.sub(r"\s+", " ", str(name).strip())
    name = re.sub(r"\(.*?\)", "", name)
    return name

def get_db_connection():
    """Abre ligação ao MySQL com charset UTF-8 e valida."""
    logging.info("A abrir ligação MySQL…")
    conn = mysql.connector.connect(charset="utf8mb4", use_unicode=True, **DB_CONFIG)
    cur = conn.cursor(buffered=True)
    cur.execute("SELECT 1")
    cur.fetchone()
    logging.info("Ligação MySQL OK.")
    return conn, cur

def export_all_formats(df: pd.DataFrame, outdir: str):
    """Exporta JSON, XML e YAML, com logs por formato."""
    json_path = os.path.join(outdir, "summary_all.json")
    xml_path  = os.path.join(outdir, "summary_all.xml")
    yaml_path = os.path.join(outdir, "summary_all.yaml")

    logging.info("A exportar JSON…")
    df.to_json(json_path, orient="records", force_ascii=False)
    logging.info(f"JSON gerado: {json_path}")

    logging.info("A exportar XML…")
    df.to_xml(xml_path, root_name="players", row_name="player")
    logging.info(f"XML gerado: {xml_path}")

    try:
        import yaml
        logging.info("A exportar YAML…")
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(df.to_dict(orient="records"), f, allow_unicode=True)
        logging.info(f"YAML gerado: {yaml_path}")
    except ImportError:
        logging.warning("PyYAML não instalado — YAML não gerado (opcional).")

def load_to_mysql_normalizado(df: pd.DataFrame):
    """Carrega/atualiza players e player_stats_summary (UPSERT)."""
    try:
        conn, cur = get_db_connection()
        registos = 0

        for _, row in df.iterrows():
            # Inserir/atualizar jogador
            cur.execute("""
                INSERT INTO players (player_name, gender)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE player_name=VALUES(player_name);
            """, (row["Player"], row["Gender"]))
            conn.commit()

            # Obter player_id
            cur.execute(
                "SELECT player_id FROM players WHERE player_name=%s AND gender=%s",
                (row["Player"], row["Gender"])
            )
            player_id = cur.fetchone()[0]

            # Upsert nas estatísticas agregadas
            cur.execute("""
                INSERT INTO player_stats_summary
                  (player_id, aces_mean, winrate_mean, grandslams_total, titles_total, prizemoney_total)
                VALUES
                  (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                  aces_mean=VALUES(aces_mean),
                  winrate_mean=VALUES(winrate_mean),
                  grandslams_total=VALUES(grandslams_total),
                  titles_total=VALUES(titles_total),
                  prizemoney_total=VALUES(prizemoney_total);
            """, (
                player_id,
                row["Aces_mean"], row["WinRate_mean"],
                row["GrandSlams_total"], row["Titles_total"], row["PrizeMoney_total"]
            ))
            registos += 1

        conn.commit()
        logging.info(f"LOAD MySQL concluído: {registos} linhas upsert em player_stats_summary.")
    except Error as e:
        logging.error(f"MySQL error: {e}")
        raise
    finally:
        try:
            cur.close()
            conn.close()
        except Exception:
            pass

#  Main ETL
def main():
    try:
        # Ler CSVs
        men_path = os.path.join(INPUT_DIR, "tennis_stats_men.csv")
        women_path = os.path.join(INPUT_DIR, "tennis_stats_women.csv")

        if not os.path.exists(men_path):
            raise FileNotFoundError(f"Não encontrei: {men_path}")
        if not os.path.exists(women_path):
            raise FileNotFoundError(f"Não encontrei: {women_path}")

        logging.info("A ler CSV (men)…")
        df_men = pd.read_csv(men_path)
        logging.info(f"Homens: {df_men.shape[0]} registos.")

        logging.info("A ler CSV (women)…")
        df_women = pd.read_csv(women_path)
        logging.info(f"Mulheres: {df_women.shape[0]} registos.")

        # Limpeza de nomes
        logging.info("A normalizar nomes (regex)…")
        for df in (df_men, df_women):
            df["Player"] = df["Player"].map(clean_player)

        # Agregações por jogador
        logging.info("A agregar estatísticas (M)…")
        summary_men = df_men.groupby("Player").agg(
            Aces_mean=("Aces", "mean"),
            WinRate_mean=("WinRate", "mean"),
            GrandSlams_total=("GrandSlams", "max"),
            Titles_total=("Titles", "sum"),
            PrizeMoney_total=("PrizeMoney", "sum"),
        ).reset_index()
        summary_men["Gender"] = "M"

        logging.info("A agregar estatísticas (F)…")
        summary_women = df_women.groupby("Player").agg(
            Aces_mean=("Aces", "mean"),
            WinRate_mean=("WinRate", "mean"),
            GrandSlams_total=("GrandSlams", "max"),
            Titles_total=("Titles", "sum"),
            PrizeMoney_total=("PrizeMoney", "sum"),
        ).reset_index()
        summary_women["Gender"] = "F"

        # Guardar resultados intermédios
        men_csv = os.path.join(OUTPUT_DIR, "summary_men.csv")
        women_csv = os.path.join(OUTPUT_DIR, "summary_women.csv")
        summary_men.to_csv(men_csv, index=False)
        summary_women.to_csv(women_csv, index=False)
        logging.info(f"CSV intermédios gravados: {men_csv} | {women_csv}")

        # Unificar + coerções
        logging.info("A unificar M/F e a coerir tipos…")
        for df in (summary_men, summary_women):
            for col in ["Aces_mean", "WinRate_mean", "GrandSlams_total", "Titles_total", "PrizeMoney_total"]:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

        summary_all = pd.concat([summary_men, summary_women], ignore_index=True)
        summary_all["Aces_mean"] = summary_all["Aces_mean"].round(2)
        summary_all["WinRate_mean"] = summary_all["WinRate_mean"].round(2)
        logging.info(f"Dataset final: {summary_all.shape[0]} linhas.")

        # Exportações
        export_all_formats(summary_all, OUTPUT_DIR)

        # LOAD para MySQL
        load_to_mysql_normalizado(summary_all)

        logging.info("🏁 ETL concluído com sucesso.")
        logging.info("Saídas: summary_men.csv | summary_women.csv | summary_all.(json|xml|yaml)")
        logging.info("Tabelas: players + player_stats_summary")

    except Exception as e:
        logging.error(f"Falha na execução do ETL: {e}")
        raise
    finally:
        logging.info(f"=== Fim da execução ETL (run_id={RUN_ID}) ===")

if __name__ == "__main__":
    main()
