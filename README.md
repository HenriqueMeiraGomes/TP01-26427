# TP01 – ETL de Estatísticas de Ténis 
**Unidade Curricular:** Integração de Sistemas de Informação (ISI)  
**Ano Letivo:** 2025/2026  
**Aluno:** 26427  
**Tema:** ETL de Estatísticas de Ténis  
**Data de Entrega:** 18 de outubro de 2025  

---

## 1 Objetivo do Projeto
O objetivo deste trabalho é desenvolver um pipeline ETL (Extract, Transform, Load) que recolhe dados estatísticos de ténis, os transforma e normaliza, e carrega os resultados num sistema de base de dados MySQL, disponibilizando também ficheiros em **JSON**, **XML** e **YAML**.  
Por fim, os dados são visualizados num dashboard interativo no Node-RED.

---

## 2 Estrutura de Pastas

```bash
tp01-26427/
│
├── README.md
├── doc/
│   ├── 26427_doc.pdf
│   └── modelo-dados.md
│
├── dataint/
│   ├── criar_bd_tp1.sql
│   ├── criar_bd_tp1_26427.sql
│   └── flows.json
│
├── data/
│   ├── input/
│   └── output/
│
├── src/
│   ├── etl.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
```

---

## 3 Ferramentas Utilizadas

| Tipo | Ferramenta | Descrição |
|------|-------------|-----------|
| Linguagem | **Python 3.14.0** | Desenvolvimento do pipeline ETL |
| Base de Dados | **MySQL 8.0.43** | Armazenamento e consulta dos dados |
| Dashboard | **Node-RED 4.1.0** | Visualização interativa dos resultados |
| Outras | `pandas`, `mysql.connector`, `xmltodict`, `pyyaml`, `logging` | Manipulação e serialização de dados |

---

## 4 Pré-Requisitos

1. Instalar dependências:
```bash
pip install -r src/requirements.txt
```

2. Criar o ficheiro `.env` a partir de `.env.example`:
```bash
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=tp1_26427
DB_PASSWORD=<henrique>
DB_NAME=tp1_db
```

---

## 5 Base de Dados
1. Criar a base de dados e tabelas:
```bash
mysql -u root -p < dataint/criar_bd_tp1_26427.sql
```

2. Confirmar se as tabelas foram criadas:
```sql
SHOW DATABASES;
USE tp1_db;
SHOW TABLES;
```

3. O script contém:
   - Tabela `players`  
   - Tabela `player_stats_summary`  
   - Relações via `player_id` (chave primária e estrangeira)

---

## 6 Execução do ETL
1. **Extrair dados (Extract):**
   - Lê ficheiros CSV de `data/input/`

2. **Transformar dados (Transform):**
   - Limpeza de nomes (regex)
   - Normalização de colunas (maiúsculas/minúsculas)
   - Cálculo de métricas (média de aces, vitórias, etc.)
   - Agrupamentos e filtragens

3. **Carregar dados (Load):**
   - Exporta resultados em JSON, XML e YAML.
   - Carrega no MySQL via `mysql.connector`.

4. **Executar:**
```bash
python src/etl.py
```

5. **Logs:**
   - Ficheiro: `logs/app.log`
   - Contém timestamps, níveis (INFO/ERROR) e ID de execução (`run_id`).

---

## 7 Node-RED Dashboard

1. Importar o flow do ficheiro `dataint/flows.json`:  
   Menu → Import → Clipboard → Colar → Deploy

2. Endpoints principais:
   - `/tabela/jogadores`
   - `/grafico/aces`
   - `/grafico/grandslams`
   - `/export/aces.json` e `/export/aces.xml`

## 8 Autoria
**Autor:** Henrique [Nº 26427]  
**Curso:** LESI – Engenharia de Sistemas Informáticos
**Instituição:** IPCA 
**Ano Letivo:** 2025/2026  
