# src/etl.py
import os
import pandas as pd
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

print("A correr:", os.path.abspath(__file__))

# === Paths ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.normpath(os.path.join(BASE_DIR, "../data/input"))
OUTPUT_DIR = os.path.normpath(os.path.join(BASE_DIR, "../data/output"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

# === .env ===
load_dotenv(dotenv_path=os.path.join(BASE_DIR, ".env"))
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "tp1_db"),
}

# === Ler CSVs ===
men_path = os.path.join(INPUT_DIR, "tennis_stats_men.csv")
women_path = os.path.join(INPUT_DIR, "tennis_stats_women.csv")
if not os.path.exists(men_path):
    raise FileNotFoundError(f"Não encontrei: {men_path}")
if not os.path.exists(women_path):
    raise FileNotFoundError(f"Não encontrei: {women_path}")

df_men = pd.read_csv(men_path)
df_women = pd.read_csv(women_path)
print(f"Homens: {df_men.shape[0]} | Mulheres: {df_women.shape[0]}")

# === Transformações (summaries por jogador) ===
summary_men = df_men.groupby("Player").agg(
    Aces_mean=("Aces", "mean"),
    WinRate_mean=("WinRate", "mean"),
    GrandSlams_total=("GrandSlams", "sum"),
    Titles_total=("Titles", "sum"),
    PrizeMoney_total=("PrizeMoney", "sum"),
).reset_index()
summary_men["Gender"] = "M"

summary_women = df_women.groupby("Player").agg(
    Aces_mean=("Aces", "mean"),
    WinRate_mean=("WinRate", "mean"),
    GrandSlams_total=("GrandSlams", "sum"),
    Titles_total=("Titles", "sum"),
    PrizeMoney_total=("PrizeMoney", "sum"),
).reset_index()
summary_women["Gender"] = "F"

# Guardar também em ficheiro (continua a cumprir o enunciado)
summary_men.to_csv(os.path.join(OUTPUT_DIR, "summary_men.csv"), index=False)
summary_women.to_csv(os.path.join(OUTPUT_DIR, "summary_women.csv"), index=False)

# === Unificar para carregar na BD ===
# (Recomendado) garantir tipos numéricos para evitar warnings/erros no MySQL
for df in (summary_men, summary_women):
    for col in ["Aces_mean", "WinRate_mean", "GrandSlams_total", "Titles_total", "PrizeMoney_total"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

summary_all = pd.concat([summary_men, summary_women], ignore_index=True)
# arredondar para não encher de casas decimais
summary_all["Aces_mean"] = summary_all["Aces_mean"].round(2)
summary_all["WinRate_mean"] = summary_all["WinRate_mean"].round(2)

# === SQL ===
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS summary_players (
  id INT AUTO_INCREMENT PRIMARY KEY,
  Player VARCHAR(120) NOT NULL,
  Gender ENUM('M','F') NOT NULL,
  AcesMean DECIMAL(10,2) NOT NULL,
  WinRateMean DECIMAL(5,2) NOT NULL,
  GrandSlamsTotal INT NOT NULL,
  TitlesTotal INT NOT NULL,
  PrizeMoneyTotal BIGINT NOT NULL,
  UNIQUE KEY uniq_player_gender (Player, Gender)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

UPSERT_SQL = """
INSERT INTO summary_players
  (Player, Gender, AcesMean, WinRateMean, GrandSlamsTotal, TitlesTotal, PrizeMoneyTotal)
VALUES
  (%s,%s,%s,%s,%s,%s,%s)
ON DUPLICATE KEY UPDATE
  AcesMean=VALUES(AcesMean),
  WinRateMean=VALUES(WinRateMean),
  GrandSlamsTotal=VALUES(GrandSlamsTotal),
  TitlesTotal=VALUES(TitlesTotal),
  PrizeMoneyTotal=VALUES(PrizeMoneyTotal);
"""

def load_to_mysql(df: pd.DataFrame):
    try:
        # charset/use_unicode: garantir UTF-8 para nomes com acentos
        conn = mysql.connector.connect(charset="utf8mb4", use_unicode=True, **DB_CONFIG)
        cur = conn.cursor(buffered=True)     # buffered evita "Unread result found"
        cur.execute("SELECT 1")
        _ = cur.fetchone()                   # consumir o resultado

        # cria tabela se não existir
        cur.execute(CREATE_TABLE_SQL)

        rows = list(
            df[[
                "Player", "Gender", "Aces_mean", "WinRate_mean",
                "GrandSlams_total", "Titles_total", "PrizeMoney_total"
            ]].itertuples(index=False, name=None)
        )
        cur.executemany(UPSERT_SQL, rows)
        conn.commit()
        print(f"✅ {cur.rowcount} registos upsert em summary_players")
    except Error as e:
        print(f"❌ MySQL error: {e}")
        raise
    finally:
        try:
            cur.close()
            conn.close()
        except:
            pass

# === Carregar na BD ===
load_to_mysql(summary_all)

print("✅ ETL concluído.")
print("   - data/output/summary_men.csv")
print("   - data/output/summary_women.csv")
print("   - tabela MySQL: summary_players (upsert concluído)")
