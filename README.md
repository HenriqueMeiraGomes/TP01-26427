# TP01 - Integração de Sistemas de Informação
**Aluno:** 26427  
**Projeto:** ETL de Estatísticas de Ténis  
**Stack:** Python + MySQL + Node-RED

## Estrutura
- `doc/` — relatório final em PDF (colocar `26427_doc.pdf` aqui).
- `dataint/` — flows do Node-RED exportados (`flows.json`).
- `data/input/` — ficheiros de entrada (ex.: CSV/JSON/XML).
- `data/output/` — resultados do ETL (JSON/XML/YAML gerados).
- `src/` — código fonte do projeto (Python).

## Pré-requisitos
- Python 3.10+  
- MySQL Server (porta 3306)  
- Node.js + Node-RED

## Configuração
1. Copiar `.env.example` para `.env` e ajustar credenciais.
2. Instalar dependências:
   ```bash
   pip install -r src/requirements.txt
   ```
3. (Opcional) Criar venv:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/macOS
   source venv/bin/activate
   ```

## Executar ETL (esqueleto)
```bash
python src/etl.py
```

## Node-RED
- Iniciar: `node-red`
- Editor: http://localhost:1880
- Dashboard (após criar): http://localhost:1880/ui
- Exporta o flow para JSON e guarda em `dataint/flows.json`

## Notas
- **Não** inclui criação de tabelas nesta fase (será definida depois, quando modelos de dados forem estabilizados).
- Mantém dados sensíveis fora do Git (usa `.env`).
