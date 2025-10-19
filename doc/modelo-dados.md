# Modelo de Dados – Estatísticas de Ténis

## 1. Objetivo
Extrair, transformar e carregar dados sobre jogos de ténis profissional (ATP/WTA), 
com foco em estatísticas individuais de cada jogador em cada partida.

## 2. Estrutura base

| Campo | Tipo | Descrição |
|--------|------|-----------|
| Match_ID | Inteiro | Identificador único do jogo |
| Tournament | Texto | Nome do torneio |
| Surface | Texto | Tipo de piso (Clay, Hard, Grass) |
| Date | Data | Data do jogo |
| Player | Texto | Nome do jogador |
| Opponent | Texto | Nome do adversário |
| Country | Texto | País do jogador |
| Aces | Inteiro | Número de aces |
| DoubleFaults | Inteiro | Número de duplas faltas |
| FirstServe% | Decimal | Percentagem de primeiros serviços |
| Win | Booleano (0/1) | 1 se ganhou, 0 se perdeu |
| SetsWon | Inteiro | Número de sets ganhos |
| SetsLost | Inteiro | Número de sets perdidos |

## 3. Futuras extensões
- Adicionar estatísticas de torneio (fase, ronda, etc.)
- Calcular métricas agregadas: taxa de vitória, aces médios por jogo, etc.
