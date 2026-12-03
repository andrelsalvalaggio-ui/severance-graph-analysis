# Roteiro de Apresentação Oral (10 Minutos) — *Severance* em Grafos
**Disciplina:** 45RPE – Resolução de Problemas com Estruturas de Dados (UDESC)  
**Data da Apresentação:** 03/12/2026  
**Duração Alvo:** 9m30s – 10m00s (estrutura sugerida de 9 slides + demonstração breve)

---

## Resumo Estratégico do Discurso
A tese central da apresentação é elegante e memorável: **"Em *Severance*, a Lumon tenta construir um grafo desconectado dentro da própria empresa usando a cirurgia da severação — nossa análise em NetworkX prova matematicamente quando esse muro funciona, o papel da comunicação unilateral por vídeo (`Helena -> Helly`) e como o episódio final colapsa a partição de forma irreversível."**

---

## Cronograma Slide a Slide

### Slide 1 — Capa e Problema Central *(0:00 – 0:50 | 50s)*
- **Conteúdo visual:** Título do projeto, equipe/disciplina, pergunta norteadora (*"A barreira cognitiva entre Innie e Outie se sustenta como barreira estrutural na rede social?"*) + justificativa da escolha (1ª temporada completa: `S01E01`–`S01E09`, atendendo à Seção 2.1; ausência de estudos prévios em NetworkX com modelagem Dual-Persona, polaridade assinada e mapas espaciais da Lumon).
- **Fala-chave:** Apresentar rapidamente a premissa da série apenas para quem não assistiu: mesmo corpo físico dividido em duas consciências sem memória mútua (*Innie* dentro da Lumon, *Outie* fora).

### Slide 2 — Coleta Híbrida, Revisão Audiovisual e Esquema *(0:50 – 2:10 | 1m20s)*
- **Conteúdo visual:** Esquema cru dos 4 campos (`personagem1 personagem2 sinal ambiente`) + localizador mínimo (`# S01EXX | HH:MM:SS - HH:MM:SS`), revisão manual assistindo aos 9 episódios e resumo da base (`378` registros, `181` cenas, `31` vértices, `84` arestas únicas, `31` ambientes, `0` erros na validação sintática).
- **Fala-chave:** Explicar os **4 cuidados metodológicos**:
  1. Separação explícita de personas duplas (`MarkInnie`/`MarkOutie`, `HellyR`/`HelenaEagan`, `HarmonyCobel`/`MrsSelvig`), mantendo apenas o vídeo de `HelenaEagan` dirigido a `HellyR` em `S01E01`.
  2. Exclusão de **13 figurantes incidentais** sem relevância na história (`Bartender`, `Florence`, `Waiter`, `Valet`, `Judd`, etc.), evitando folhas espúrias ligadas a `MarkOutie`.
  3. Granularidade espacial precisa revisada em tela (`MDRBathroom`, `ExportsHall`, `BreakRoom`, `O&D`, `PeterHideout`, `Street`).
  4. Ordem alfabética estrita para rede não direcionada e sinal explícito (`+` 36,2%, `0` 45,5%, `-` 18,3%).

### Slide 3 — Modelagem Comparada e Contraste Ontológico (`Análise 1`) *(2:10 – 3:10 | 1m00s)*
- **Conteúdo visual:** Tabela comparativa `G_global` (`N=31, M=84`) vs. `G_unif` (`N=28, M=72`) + distâncias entre pares cindidos.
- **Fala-chave:** Mostrar que manter as consciências separadas reduz a eficiência global (`0.563 -> 0.535`), amplia o caminho médio (`2.00 -> 2.18`) e mantém `Mark` e `Cobel/Selvig` a exatos **`2` saltos** geodésicos, enquanto `HellyR–HelenaEagan` tem distância **`1`** pela mensagem gravada de consentimento em `S01E01`.

### Slide 4 — Graus, Força e Homofilia Ontológica (`Análise 2`) *(3:10 – 4:10 | 1m00s)*
- **Conteúdo visual:** **Figura 2** (`Grau k × Força s` + Heatmap da Matriz de Mistura).
- **Fala-chave:** Apontar o contraste no scatter plot: `MarkInnie` lidera em alcance e volume (`k = 17, s = 138`), enquanto `HellyR` (`k = 14, s = 95`) e `MarkOutie` (`k = 14, s = 51`) empatam em grau com intensidades opostas (`6.79` vs `3.64`), e `DylanInnie`/`IrvingInnie` empatam no recorde de intensidade por laço (`9.88`). Mostrar a **homofilia por esfera (`r = +0.455` vs `+0.110` em `G_unif`)**: `37,3%` das trocas ficam presas dentro de `Innie_Lumon`.

### Slide 5 — Centralidades e Pontes Estruturais (`Análise 3`) *(4:10 – 5:15 | 1m05s)*
- **Conteúdo visual:** **Figura 3** (`Grafo Global` + Quadrante `Betweenness × Eigenvector`).
- **Fala-chave:**
  - **Pivô absoluto:** `MarkInnie` lidera todas as centralidades (`Bet = 0.297`, `Bet. Pond = 0.687`, `Closeness = 0.652`, `Eigenvector = 0.562`).
  - **Pontes de fronteira:** `MarkOutie` (`0.273`), `HellyR` (`0.190`) e `SethMilchick` (`0.108`).
  - **Corredor familiar ponderado (`Betweenness 1/w`):** `DevonHale` salta do 7º para o **2º posto (`0.326`)**, provando que o laço irmão-irmã é a avenida real de entrada no clímax.

### Slide 6 — Experimento de Ablação: A Prova do OTC (`Análise 4`) *(5:15 – 6:30 | 1m15s)*
- **Conteúdo visual:** **Figura 4** (Ablação em 3 estágios: `Pre-OTC E01-E08` vs `Temporada Completa E01-E09`).
- **Fala-chave (Ponto Alto da Apresentação!):**
  - Antes do OTC (`E01–E08`): ao apagar a gestão (`Lumon_Gestao`), resta **apenas o fio único `HellyR — HelenaEagan — MarkOutie`** (vídeo de E01 + estacionamento); removendo também `HelenaEagan`, o grafo parte-se em **2 ilhas 100% puras** (`14 Outies` vs `9 Innies`) e a eficiência cai **`-31,5%`**.
  - Com a temporada completa (`E01–E09`): mesmo removendo **toda a gestão E `HelenaEagan`**, a rede permanece **`1` único bloco conectado de 24 pessoas** (`eficiência 0.539`) graças às pontes criadas pelo OTC!

### Slide 7 — Comunidades Louvain e Rede Assinada (`Análises 5 e 6`) *(6:30 – 7:45 | 1m15s)*
- **Conteúdo visual:** **Figura 5** (`Louvain Q = 0.2939`) e **Figura 6** (Polaridade + Equilíbrio de Heider).
- **Fala-chave:**
  - Louvain isola `C2` (`12/12 Outie_Externo`, **100% pura**, incluindo `MrsSelvig`) e coloca `HarmonyCobel` em `C3` (gestão interna) e os `9` `Innie_Lumon` em `C1`.
  - Na análise assinada: o conflito concentra-se em `Innie ↔ Gestão` (**`37,3%` negativos**) e na própria gestão (**`21,7%` negativos** vs apenas `4,3%` positivos). `70,5%` das `44` tríades são balanceadas segundo Heider, e as `13` tríades desbalanceadas expõem exatamente focos como `(MarkInnie, MrsSelvig, DevonHale)`.

### Slide 8 — Evolução Temporal, Mapas da Lumon e Ego-Networks (`Análises 7, 8 e 9`) *(7:45 – 9:05 | 1m20s)*
- **Conteúdo visual:** **Figura 7** (`Evolução E01→E09`), **Figura 8 / Mapa Esquemático da Lumon** (`docs/mapa_locais_lumon.png`) e **Figura 9** (`HarmonyCobel` vs `MrsSelvig`).
- **Fala-chave:**
  1. Série temporal: `1` ponte `Innie–Outie` até E05 (vídeo de Helena), `2` em E06, calmaria em E08 (`2,6%` conflito / `68,4%` `+`) e salto para `10` pontes (`+14` arestas novas) em `E09`.
  2. **Mapa de Locais Dentro da Lumon:** `68,5%` de todas as interações (`259/378`) ocorrem na Lumon (`MDR = 129`, `LumonCorridors = 33`, `CobelOffice = 31`, `O&D = 23`), contrapondo salas cooperativas (`O&D`, `PlantRoom`) a zonas de conflito (`CobelOffice`, `BreakRoom`, `SurveyRoom`).
  3. Redes egocêntricas: inversão de **`40,0%` negativo (`5,7%` `+`)** em `HarmonyCobel` para **`52,2%` positivo (`4,3%` `-`)** em `MrsSelvig`.

### Slide 9 — Limitações, Conclusão e Demo Rápida (`9:05 – 10:00 | 55s)*
- **Conteúdo visual:** Lista concisa de limitações + abertura rápida de [docs/rede_interativa_severance.html](rede_interativa_severance.html), [docs/mapa_severed_floor_2a.html](mapa_severed_floor_2a.html) e [docs/mapa_interativo_locais_lumon.html](mapa_interativo_locais_lumon.html).
- **Fechamento:** *"Em suma, a teoria dos grafos transforma escolhas de roteiro em provas estruturais: a severação de fato isola o grafo até ser rompida pelas pontes humanas e pelo protocolo OTC no episódio 9."*
