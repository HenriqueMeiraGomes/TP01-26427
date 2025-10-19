-- =========================================
-- TP01 - ETL de Estatísticas de Ténis
-- Aluno: 26427 | Projeto: ETL + MySQL + Node-RED
-- =========================================

CREATE DATABASE IF NOT EXISTS tp1_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE tp1_db;

-- =========================
-- Tabela de Jogadores
-- =========================
CREATE TABLE IF NOT EXISTS players (
  player_id INT AUTO_INCREMENT PRIMARY KEY,
  player_name VARCHAR(120) NOT NULL,
  gender ENUM('M','F') NOT NULL,
  UNIQUE (player_name, gender)
) ENGINE=InnoDB;

-- =========================
-- Tabela de Estatísticas
-- =========================
CREATE TABLE IF NOT EXISTS player_stats_summary (
  player_id INT NOT NULL,
  aces_mean DECIMAL(10,2) NOT NULL,
  winrate_mean DECIMAL(5,2) NOT NULL,
  grandslams_total INT NOT NULL,
  titles_total INT NOT NULL,
  prizemoney_total BIGINT NOT NULL,
  PRIMARY KEY (player_id),
  CONSTRAINT fk_player FOREIGN KEY (player_id)
      REFERENCES players(player_id)
      ON DELETE CASCADE
) ENGINE=InnoDB;

-- =========================
-- VIEWS para o Node-RED
-- =========================

-- Unificação dos dados para consulta geral
CREATE OR REPLACE VIEW v_summary_players AS
SELECT
  p.player_name AS Player,
  p.gender AS Gender,
  s.aces_mean AS AcesMean,
  s.winrate_mean AS WinRateMean,
  s.grandslams_total AS GrandSlamsTotal,
  s.titles_total AS TitlesTotal,
  s.prizemoney_total AS PrizeMoneyTotal
FROM player_stats_summary s
JOIN players p ON p.player_id = s.player_id;

-- Top 10 por WinRate
CREATE OR REPLACE VIEW v_top10_winrate AS
SELECT * FROM v_summary_players
ORDER BY WinRateMean DESC
LIMIT 10;

-- Médias de Aces por Género
CREATE OR REPLACE VIEW v_aces_by_gender AS
SELECT Gender, ROUND(AVG(AcesMean),2) AS AvgAces
FROM v_summary_players
GROUP BY Gender;

-- Relação entre prémios e títulos
CREATE OR REPLACE VIEW v_prize_per_title AS
SELECT Player, Gender, TitlesTotal, PrizeMoneyTotal,
       CASE WHEN TitlesTotal=0 THEN NULL
            ELSE ROUND(PrizeMoneyTotal/TitlesTotal,2)
       END AS PrizePerTitle
FROM v_summary_players
ORDER BY PrizePerTitle DESC;

-- Ranking global (Score)
CREATE OR REPLACE VIEW v_ranking_score AS
SELECT Player, Gender,
       WinRateMean, AcesMean, TitlesTotal, GrandSlamsTotal,
       (WinRateMean*0.6 + (AcesMean/10)*0.2 + TitlesTotal*0.2) AS Score
FROM v_summary_players
ORDER BY Score DESC
LIMIT 20;

CREATE OR REPLACE VIEW v_top20_grandslams AS
SELECT 
    Player,
    GrandSlamsTotal,
    TitlesTotal,
    WinRateMean,
    AcesMean,
    PrizeMoneyTotal
FROM v_summary_players
ORDER BY GrandSlamsTotal DESC
LIMIT 20;

-- Índices para performance
ALTER TABLE player_stats_summary
  ADD INDEX idx_winrate (winrate_mean),
  ADD INDEX idx_titles (titles_total);
