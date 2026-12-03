# Análise de Redes de Personagens — *Severance* (1ª Temporada)

Trabalho final da disciplina **45RPE – Resolução de Problemas com Estruturas de Dados (UDESC)**, ministrada pelo Prof. Marcelo de Souza.

O projeto modela, valida e analisa a rede de interações sociais da **1ª temporada completa de *Severance*** (`S01E01`–`S01E09`) em Python + NetworkX, explorando como a tecnologia corporativa da **severação** (*Innie* vs. *Outie*) estrutura a topologia da narrativa e como pontes assíncronas e o protocolo *Overtime Contingency* (OTC) promovem o colapso dessa fronteira no desfecho da temporada.

---

## Principais Artefatos do Repositório

| Caminho | Descrição |
| :--- | :--- |
| [interacoes_severance.txt](interacoes_severance.txt) | **Base enxuta revisada de entrega** aderente às Seções 4.3 e 4.6 da especificação (`378` registros em `181` cenas, `31` vértices, `84` arestas únicas, `31` ambientes, `S01E01`–`S01E09`), revisada diretamente episódio a episódio com localizador mínimo `# S01EXX \| HH:MM:SS - HH:MM:SS` e registros crus `<personagem1> <personagem2> <sinal> <ambiente>` (espelhada em `data/processed/interacoes_severance.txt`). |
| [data/processed/dicionario_personagens.csv](data/processed/dicionario_personagens.csv) | Dicionário sincronizado com os `31` identificadores canônicos da entrega (`Innie_Lumon`, `Lumon_Gestao`, `Outie_Externo`, incluindo `TheBoard`), persona alternativa, papel narrativo e intervalo de episódios. |
| [data/processed/interacoes_severance_old.txt](data/processed/interacoes_severance_old.txt) | **Base estendida anterior** (`416` registros em `186` cenas, `44` vértices com descrições completas de cena), preservada com seu dicionário em [data/processed/dicionario_personagens_completo.csv](data/processed/dicionario_personagens_completo.csv). |
| [notebooks/severance_network_analysis.ipynb](notebooks/severance_network_analysis.ipynb) | Notebook autossuficiente e inteiramente executado sobre a base revisada de entrega, contendo todas as 10 seções exigidas, validação automática e **9 análises estruturais distintas** (com 7 subtítulos padronizados e 9 painéis gráficos inline). |
| [docs/mapa_severed_floor_2a.html](docs/mapa_severed_floor_2a.html) | Mapa interativo em planta do **Piso Severed (-2A)** com zoom, busca e detalhamento das `259` interações nos `19` locais da Lumon. |
| [docs/mapa_locais_lumon.png](docs/mapa_locais_lumon.png) | **Mapa esquemático do Piso Severed (Dentro da Lumon)** com contagem exata de interações, polaridade (`+ / 0 / -`) e número de personagens em cada um dos `19` ambientes da Lumon (`259` interações = `68,5%`). |
| [docs/mapa_locais_geral.png](docs/mapa_locais_geral.png) | Painel comparativo lado a lado cobrindo todos os `31` locais (`Dentro da Lumon` vs. `Externo & Remoto`). |
| [docs/mapa_interativo_locais_lumon.html](docs/mapa_interativo_locais_lumon.html) | Mapa bipartido interativo em HTML (`pyvis`) conectando os `19` locais da Lumon aos personagens participantes. |
| [docs/rede_interativa_severance.html](docs/rede_interativa_severance.html) | Visualização HTML interativa da rede global (`31` personagens, `84` arestas) gerada com `pyvis`. |
| [docs/apresentacao_roteiro.md](docs/apresentacao_roteiro.md) | Roteiro cronometrado de apresentação oral de 10 minutos (slides sugeridos + falas + dicas para demonstração). |

---

## Pipeline de Dados e Reprodutibilidade

```text
data/raw/mdr/*.rda          ---> src/export_mdr_to_csv.py       ---> data/processed/*.csv
data/subtitles/S01E0X.srt   ---> src/enrich_transcripts.py      ---> data/processed/annotated/
                                          |
                                          v (curadoria cena a cena + revisao audiovisual)
                              interacoes_severance.txt          <---> data/processed/interacoes_severance.txt
                              src/validate_database.py          ---> validacao sintatica/semantica (0 erros)
                              src/generate_notebook.py          ---> notebooks/severance_network_analysis.ipynb
```

### Como Reproduzir Localmente

1. **Instalar dependências:**
   ```bash
   pip install networkx pandas numpy scipy matplotlib seaborn plotly pyvis jupyter nbformat nbconvert ipykernel
   ```
2. **Validar a base de entrega:**
   ```bash
   python src/validate_database.py
   ```
3. **Executar o notebook completo do início ao fim:**
   ```bash
   jupyter nbconvert --to notebook --execute --inplace notebooks/severance_network_analysis.ipynb
   ```

---

## Síntese dos Resultados Principais (Base Revisada — `31` Vértices)

- **Efeito Estrutural da Severação (`G_global` vs. `G_unif`):** A separação Dual-Persona reduz a eficiência global (`0.5633 -> 0.5353`), aumenta o caminho médio (`2.0026 -> 2.1785`) e mantém `Mark` e `Cobel/Selvig` a distância geodésica exata `2`, enquanto `HellyR–HelenaEagan` possui distância `1` pelo vídeo de orientação em `S01E01`.
- **Experimento de Ablação (Pré-OTC vs. Temporada Completa):** Em `S01E01`–`S01E08`, remover `Lumon_Gestao` + a ponte unilateral de `HelenaEagan` parte a rede em **2 componentes 100% puros** (`14` Outies vs. `9` Innies; eficiência cai `-31,5%`). Após o OTC de `S01E09`, a mesma remoção **não desconecta a rede** (`1` componente de `24` nós, eficiência `0.5391`).
- **Comunidades Louvain (`Q = 0.2939`) e Greedy (`Q = 0.3073`):** Isolam o módulo civil externo (`C2`, `n = 12`) com **`100%` de pureza** incluindo `MrsSelvig`, enquanto `HarmonyCobel` permanece na gestão interna (`C3`) e todos os `9` `Innie_Lumon` se reúnem em `C1`.
- **Mapas de Locais e Equilíbrio de Heider:** **`68,5%` das interações (`259/378`)** acontecem nos `19` espaços da Lumon (`MDR = 129`, `LumonCorridors = 33`, `CobelOffice = 31`, `O&D = 23`), enquanto o conflito concentra-se em `Innie <-> Gestão` (`37,3%` `-`) com `70,5%` de tríades balanceadas (`31/44`).
