import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

# Carrega variáveis de ambiente do .env (na pasta src/)
load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "tp1_user"),
    "password": os.getenv("DB_PASSWORD", "StrongPass!"),
    "database": os.getenv("DB_NAME", "tp1_db"),
}

INPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.getenv("INPUT_DIR", "../data/input")))
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.getenv("OUTPUT_DIR", "../data/output")))

def test_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        conn.close()
        print("✅ Ligação MySQL bem-sucedida.")
    except mysql.connector.Error as err:
        print(f"❌ Erro MySQL: {err}")

def main():
    print(f"📁 Input dir:  {INPUT_DIR}")
    print(f"📁 Output dir: {OUTPUT_DIR}")
    test_db_connection()

    # Exemplo leve: ler um CSV de teste (sem escrever na BD nesta fase)
    test_csv = os.path.join(INPUT_DIR, "teste.csv")
    if os.path.exists(test_csv):
        df = pd.read_csv(test_csv)
        print("🧪 Pré-visualização dos dados de teste:")
        print(df.head())
    else:
        print("⚠️ ficheiro data/input/teste.csv não encontrado.")

    print("✅ Esqueleto do ETL pronto. Podes agora definir o modelo e as transformações de ténis.")

if __name__ == "__main__":
    main()
