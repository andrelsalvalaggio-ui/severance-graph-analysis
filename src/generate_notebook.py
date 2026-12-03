"""
Gera o Jupyter Notebook completo da disciplina 45RPE (UDESC) em:
  notebooks/severance_network_analysis.ipynb

O notebook carrega a base enxuta revisada (`interacoes_severance.txt`)
e o dicionario sincronizado (`data/processed/dicionario_personagens.csv`),
seguindo todas as secoes da Secao 8.2 e o template de 7 subtitulos da Secao 6.2
de docs/trabalho_especificacao.pdf, alem de gerar mapas esquematicos de locais
(com destaque para o Piso Severed dentro da Lumon).
"""

from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "notebooks" / "severance_network_analysis.ipynb"
NB_PATH.parent.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
cells = []


def md(text: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(text.strip() + "\n"))


def code(src: str) -> None:
    cells.append(nbf.v4.new_code_cell(src.strip() + "\n"))


# =============================================================================
# SECAO 1: IDENTIFICACAO DA EQUIPE
# =============================================================================
md("""
# Análise Estrutural, Assinada e Temporal da Rede de Interações de *Severance* (1ª Temporada)

---

## 1. Identificação da Equipe

- **Disciplina:** 45RPE – Resolução de Problemas com Estruturas de Dados (UDESC)
- **Docente:** Prof. Marcelo de Souza
- **Autor / Integrante:** André Luiz Salvalaggio *(adicionar eventuais coautores aqui antes do envio final no Moodle, caso aplicável)*
- **Data da Entrega / Apresentação:** 03/12/2026
- **Base Carregada:** `interacoes_severance.txt` (`31` personagens, `181` cenas, `378` interações diádicas, `31` ambientes)
""")

# =============================================================================
# SECAO 2: INTRODUCAO E OBJETIVOS
# =============================================================================
md("""
## 2. Introdução e Objetivos

A Análise de Redes Sociais (SNA) aplicada a obras ficcionais permite transformar tramas narrativas complexas em estruturas matemáticas mensuráveis, revelando hierarquias ocultas, gargalos informacionais, polarização de grupos e dinâmicas de ruptura ao longo do tempo (LABATUT; BOST, 2019; AGARWAL et al., 2012).

Na série *Severance* (Apple TV+, 2022), funcionários da corporação Lumon Industries passam por um procedimento cirúrgico que cinde suas memórias entre a vida profissional (*Innie*) e a vida pessoal (*Outie*). Essa premissa cria um experimento natural raro para modelagem em grafos: uma organização que busca impor **segregação estrutural intencional** sobre agentes que compartilham o mesmo corpo físico.

### Objetivos do Estudo
1. **Construir e validar** uma base de dados enxuta, auditada manualmente episódio a episódio e aderente à especificação (`interacoes_severance.txt`), contendo registros diádicos assinados (`+`, `-`, `0`), estratificados por ambiente (`31` locais) e rastreáveis por intervalo temporal ao longo de **toda a 1ª temporada (`S01E01`–`S01E09`)**.
2. **Modelar múltiplas visões complementares** da rede: grafo global ponderado (`G_global`), modelo de entidade física unificada (`G_unif`), rede assinada (`G+` / `G-`), evolução cumulativa (`S01E01`→`S01E09`) e grafo bipartido Personagem × Ambiente com **mapas espaciais de interações por local (dentro da Lumon e no mundo externo)**.
3. **Executar 9 análises estruturais quantitativas** no `NetworkX` para testar empiricamente como a "barreira cognitiva" da severação estrutura a rede e como pontes assíncronas (`HelenaEagan`) e o protocolo *Overtime Contingency* (OTC) provocam o colapso dessa fronteira no desfecho da temporada.
""")

# =============================================================================
# SECAO 3: DESCRICAO DA OBRA E DELIMITACAO DO CORPUS
# =============================================================================
md("""
## 3. Descrição da Obra e Delimitação do Corpus

### 3.1 A Obra Analisada
*Severance* (criada por Dan Erickson e dirigida majoritariamente por Ben Stiller e Aoife McArdle) acompanha **Mark Scout**, líder recém-promovido do departamento *Macrodata Refinement* (MDR) no Piso Severed da Lumon Industries. Do lado interno (*Innie*), Mark S., Helly R., Irving B. e Dylan G. não têm recordações de suas vidas civis e são submetidos a rituais corporativos rígidos sob comando de **Harmony Cobel**, **Seth Milchick**, **Doug Graner** e **The Board**. Do lado externo (*Outie*), Mark Scout lida com o luto por sua esposa Gemma, é vizinho de uma falsa civil (**Mrs. Selvig**, disfarce de Cobel) e é procurado por **Peter "Petey" Kilmer**, ex-colega que passou por reintegração ilegal de memória.

### 3.2 Delimitação Temporal e Conformidade com a Especificação (Seção 2.1)
O corpus delimita-se integralmente aos **9 episódios completos da 1ª temporada (`S01E01` a `S01E09`)**, totalizando ~430 minutos de exibição e 3.036 falas catalogadas em transcrições oficiais alinhadas por segundo. Conforme a cláusula 2.1 da especificação da disciplina (*"pelo menos uma temporada completa ou o número de temporadas para atingir o mínimo de dez episódios"*), o recorte atende plenamente ao critério de **uma temporada completa**, preservando um arco narrativo fechado — da chegada de Helly R. à ruptura pública do protocolo *Overtime Contingency* (OTC).

### 3.3 Justificativa de Originalidade e Revisão de Trabalhos Prévios
Antes da coleta, realizou-se levantamento bibliográfico e de repositórios abertos (`mdr` R package de Lucy D'Agostino McGowan, visualizações descritivas de falas/elevador e conjuntos textuais no Kaggle). Os materiais existentes concentram-se em estatísticas textuais de roteiro (contagem de falas, sentimento lexicográfico e *dings* de elevador) ou diagramas informais de coocorrência sem rigor algorítmico. **Não foi identificado nenhum estudo acadêmico ou notebook reproduzível em Python/NetworkX modelando a 1ª temporada de *Severance* com separação ontológica formal de personas (*Innie* vs *Outie* / *Cobel* vs *Selvig*), pesos multi-episódio, polaridade assinada (`+`, `-`, `0`), mapas de ambientes internos da Lumon e testes de ablação estrutural da severação.**
""")

# =============================================================================
# SECAO 4: DEFINICAO DO ESQUEMA DE DADOS
# =============================================================================
md("""
## 4. Definição do Esquema de Dados

### 4.1 Formato Canônico da Base (`interacoes_severance.txt`)
Seguindo estritamente as Seções 4.3 e 4.6 da especificação, o arquivo de entrega adota formato cru e enxuto, livre de cabeçalhos longos ou descrições textuais redundantes: cada registro de interação ocupa uma linha com quatro campos separados por espaço simples, precedido apenas pelo localizador temporal mínimo da cena em comentário `#`:

```text
# <Episodio> | <HH:MM:SS - HH:MM:SS>
<personagem1> <personagem2> <sinal> <ambiente>
```

- **`personagem1` e `personagem2`**: Identificadores canônicos em `ASCII` alfanumérico (`^[A-Za-z0-9]+$`), sem espaços nem acentos, **sempre ordenados alfabeticamente (`personagem1 < personagem2`)**, refletindo a modelagem não direcionada da base sem auto-laços (`personagem1 != personagem2`).
- **`sinal`**:
  - `+`: Interação cooperativa, empática, afetiva, solidária ou aliança tática explícita;
  - `-`: Interação conflituosa, agressão verbal/física, coerção disciplinar, ameaça ou ruptura direta;
  - `0`: Interação neutra, rotineira, burocrática ou estritamente informativa (nunca empregada como marcador de "desconhecido").
- **`ambiente`**: Local normalizado sem espaços (`MDR`, `O&D`, `CobelOffice`, `LumonCorridors`, `ExportsHall`, `MDRBathroom`, `RickenHouse`, `MarkHouse`, `EaganGala`, `PhoneCall`, etc.).
- **Rastreabilidade mínima (`#`)**: Cada bloco de cena traz o localizador exato `# S01EXX | HH:MM:SS - HH:MM:SS` permitindo conferência direta na fonte audiovisual.

### 4.2 Critérios Ontológicos, Revisão Audiovisual e Exclusões
Seguindo as diretrizes de Labatut & Bost (2019, p. 28) e as Seções 4.1–4.2 do enunciado, toda a base foi **revisada manualmente assistindo aos 9 episódios**:
1. **Separação Dual-Persona (`Innie` vs `Outie` e Disfarce):** Atribuem-se vértices distintos quando duas consciências sem memória compartilhada ou um disfarce civil atuam socialmente na temporada (`MarkInnie` / `MarkOutie`, `HellyR` / `HelenaEagan`, `HarmonyCobel` / `MrsSelvig`). Na revisão direta de `S01E06`, confirmou-se que `DylanOutie` não sustenta diálogo efetivo em tela após o corte do OTC #1, permanecendo com apenas `DylanInnie` na base de entrega (assim como `IrvingOutie` e `BurtOutie`). Por outro lado, o vídeo de consentimento de `HelenaEagan` dirigido a `HellyR` em `S01E01` foi explicitamente registrado (`HelenaEagan HellyR - MDR`), permitindo medir seu efeito como ponte unidirecional pré-OTC.
2. **Exclusão de Figurantes Sem Relevância Narrativa:** Para evitar que folhas periféricas de 1–2 aparições distorçam a topologia da trama, excluíram-se **13 figurantes/transeuntes puramente incidentais** (`Bartender`, `CheckoutGirl`, `Florence`, `GuyAtVenue`, `ManOnSidewalk`, `Valet`, `Waiter`, `Balf`, `DrLawrence`, `WMCActivist1`, `WMCActivist2`, `EventCoordinator`, `Judd`), mantendo-se **31 personagens narrativamente relevantes** (incluindo `TheBoard` em `S01E03` e catalisadores de cena única como `DylansSon`, `JameEagan`, `GoatWrangler` e `NinaKilmer`). *(O arquivo estendido anterior segue preservado em `data/processed/interacoes_severance_old.txt` junto a `dicionario_personagens_completo.csv`.)*
3. **Granularidade Espacial Revisada:** Ambientes internos da Lumon antes agregados foram refinados conforme a geografia real observada em cena (`MDRBathroom`, `ExportsHall`, `BreakRoom`, `O&D`, `SurveyRoom`, `ConferenceRoom`, `SecurityRoom`, `PlantRoom`, `PrepRoom`, `Stairwell`), além da separação externa de `PeterHideout` (estufa abandonada) e `Street`.
4. **Caso de Fronteira Documentado (`GabbyArteta`):** Mantida sob um único identificador por ausência de confirmação explícita em tela de sua nomenclatura *Innie* na 1ª temporada, apesar dos indícios claros de severação obstétrica entre `S01E05` e `S01E06`.
""")

# =============================================================================
# SECAO 5: DESCRICAO DA COLETA E VALIDACAO DAS INTERACOES
# =============================================================================
md("""
## 5. Descrição da Coleta e Validação das Interações

A construção da base combinou extração cronológica automatizada e **revisão integral assistindo aos episódios**:

1. **Alinhamento Cronológico Base (`src/export_mdr_to_csv.py` + `src/enrich_transcripts.py`):** Exportação das 3.036 falas cronometradas do pacote `mdr` cruzadas com legendas `.srt` oficiais (`data/subtitles/S01E01.srt`–`S01E09.srt`).
2. **Curadoria Audiovisual Direta e Normalização:** Revisão manual cena a cena assistindo à 1ª temporada completa para corrigir ambientes exatos (`MDRBathroom`, `ExportsHall`, `PeterHideout`, `O&D`), ajustar sinais afetivos reais, remover presenças passivas sem interação e padronizar os **31 vértices** e **31 ambientes**.

Abaixo carregamos `interacoes_severance.txt` e executamos **verificação sintática e semântica automática** diretamente no notebook comprovando zero erros de formato e paridade de 100% com `data/processed/dicionario_personagens.csv`.
""")

code("""
from pathlib import Path
from collections import Counter, defaultdict
import math
import re
import warnings

import numpy as np
import pandas as pd
import networkx as nx
from networkx.algorithms import community
from scipy import stats
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import matplotlib.colors as mcolors
import seaborn as sns

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 140
plt.rcParams["axes.titlesize"] = 12
plt.rcParams["axes.labelsize"] = 10

def spread_labels(pos: dict, labels: dict, min_dist: float = 0.085, iters: int = 40) -> dict:
    \"\"\"Ajusta levemente posicoes de rotulos para evitar sobreposicao visual.\"\"\"
    lpos = {n: np.array(pos[n], dtype=float) for n in labels}
    nodes = list(lpos.keys())
    for _ in range(iters):
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                u, v = nodes[i], nodes[j]
                diff = lpos[u] - lpos[v]
                scaled = np.array([diff[0] * 0.55, diff[1] * 1.4])
                dist = np.linalg.norm(scaled)
                if dist < min_dist:
                    if dist < 1e-6:
                        diff = np.array([0.02, 0.03])
                        dist = 0.036
                    push = (min_dist - dist) * 0.32 * (diff / (np.linalg.norm(diff) + 1e-6))
                    lpos[u] += push
                    lpos[v] -= push
    return {n: (lpos[n][0], lpos[n][1]) for n in labels}

# Deteccao robusta de caminhos relativos (executado em notebooks/ ou na raiz)
ROOT = Path("..") if (Path("..") / "data" / "processed" / "dicionario_personagens.csv").exists() else Path(".")
DATA_TXT = ROOT / "data" / "processed" / "interacoes_severance.txt"
if not DATA_TXT.exists():
    DATA_TXT = ROOT / "interacoes_severance.txt"
DICT_CSV = ROOT / "data" / "processed" / "dicionario_personagens.csv"
if not DICT_CSV.exists():
    DICT_CSV = ROOT / "dicionario_personagens.csv"
DOCS_DIR = ROOT / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)

assert DATA_TXT.exists(), f"Base nao encontrada em {DATA_TXT}"
assert DICT_CSV.exists(), f"Dicionario nao encontrado em {DICT_CSV}"

dict_df = pd.read_csv(DICT_CSV)
meta_dict = dict_df.set_index("personagem_id").to_dict(orient="index")

id_re = re.compile(r"^[A-Za-z0-9]+$")
env_re = re.compile(r"^[A-Za-z0-9&]+$")
meta_re = re.compile(r"^#\\s+(S01E\\d{2})\\s+\\|\\s+(\\d{2}:\\d{2}:\\d{2}\\s+-\\s+\\d{2}:\\d{2}:\\d{2})(?:\\s+\\|\\s+(.+))?$")

records = []
scene_logs = []
errors = []
current_ep = None
current_time = None
current_desc = ""
scene_idx = 0

for lineno, raw in enumerate(DATA_TXT.read_text(encoding="utf-8").splitlines(), 1):
    line = raw.strip()
    if not line:
        continue
    if line.startswith("#"):
        m = meta_re.match(line)
        if m:
            current_ep, current_time, desc_opt = m.groups()
            current_desc = desc_opt or ""
            scene_idx += 1
            scene_logs.append((scene_idx, current_ep, current_time, current_desc))
        else:
            errors.append(f"Linha {lineno}: comentario fora do padrao de rastreabilidade: {line!r}")
        continue

    if raw != line or "  " in line or "\\t" in line:
        errors.append(f"Linha {lineno}: espacamento irregular")
    parts = line.split(" ")
    if len(parts) != 4:
        errors.append(f"Linha {lineno}: numero invalido de campos ({len(parts)})")
        continue
    p1, p2, sig, env = parts
    if not (id_re.match(p1) and id_re.match(p2)):
        errors.append(f"Linha {lineno}: identificador fora do padrao ASCII alfanumerico")
    if not env_re.match(env):
        errors.append(f"Linha {lineno}: ambiente fora do padrao ({env})")
    if p1 >= p2:
        errors.append(f"Linha {lineno}: ordenacao alfabetica violada ({p1} >= {p2})")
    if sig not in {"+", "-", "0"}:
        errors.append(f"Linha {lineno}: sinal invalido ({sig})")
    if p1 not in meta_dict or p2 not in meta_dict:
        errors.append(f"Linha {lineno}: personagem ausente do dicionario ({p1}, {p2})")
    if current_ep is None or current_time is None:
        errors.append(f"Linha {lineno}: registro sem localizador '#' precedente")

    records.append({
        "scene_id": scene_idx,
        "episodio": current_ep,
        "intervalo": current_time,
        "personagem1": p1,
        "personagem2": p2,
        "sinal": sig,
        "sinal_num": 1 if sig == "+" else (-1 if sig == "-" else 0),
        "ambiente": env,
        "esfera1": meta_dict[p1]["esfera_ontologica"],
        "esfera2": meta_dict[p2]["esfera_ontologica"],
    })

assert not errors, f"Erros de validacao encontrados: {errors[:5]}"
df_rec = pd.DataFrame(records)
nodes_in_data = set(df_rec["personagem1"]).union(set(df_rec["personagem2"]))
assert nodes_in_data == set(meta_dict.keys()), f"Divergencia entre base e dicionario: {nodes_in_data ^ set(meta_dict.keys())}"

print(f"Validacao concluida com ZERO erros! Arquivo: {DATA_TXT.name}")
print(f"Total de cenas auditadas : {len(scene_logs)}")
print(f"Total de registros       : {len(df_rec)}")
print(f"Episodios cobertos       : {sorted(df_rec['episodio'].unique())}")
print(f"Vertices unicos          : {len(nodes_in_data)} (100% mapeados no dicionario)")
print(f"Ambientes unicos         : {df_rec['ambiente'].nunique()}")
""")

md("### Tabela de Dicionário de Personagens (31 vértices canônicos agrupados por esfera ontológica)")
code("""
display(
    dict_df[["personagem_id", "nome_completo", "esfera_ontologica", "persona_alternativa",
             "departamento_papel", "primeiro_ep_interacao", "ultimo_ep_interacao"]]
    .sort_values(["esfera_ontologica", "personagem_id"])
    .reset_index(drop=True)
)
""")

# =============================================================================
# SECAO 6: ESTATISTICAS DESCRITIVAS DA BASE
# =============================================================================
md("""
## 6. Estatísticas Descritivas da Base

Esta seção sumariza a composição quantitativa do conjunto de dados validado antes da construção algébrica das redes: volume por episódio, proporção de polaridades afetivas (`+`, `0`, `-`), distribuição de personagens por esfera ontológica e concentração espacial nos ambientes.
""")

code("""
ep_summary = (
    df_rec.groupby("episodio")
    .agg(
        cenas=("scene_id", "nunique"),
        registros=("sinal", "count"),
        positivos=("sinal", lambda s: (s == "+").sum()),
        neutros=("sinal", lambda s: (s == "0").sum()),
        negativos=("sinal", lambda s: (s == "-").sum()),
        ambientes=("ambiente", "nunique"),
    )
    .reset_index()
)
ep_summary["taxa_conflito_%"] = (100 * ep_summary["negativos"] / ep_summary["registros"]).round(1)
display(ep_summary)

print("\\nDistribuicao global de sinais:")
sig_tab = df_rec["sinal"].value_counts().rename_axis("sinal").to_frame("registros")
sig_tab["percentual_%"] = (100 * sig_tab["registros"] / len(df_rec)).round(2)
display(sig_tab)

print("\\nContagem de vertices por esfera ontologica:")
display(dict_df["esfera_ontologica"].value_counts().to_frame("n_vertices"))

# Visualizacao 1: Perfil descritivo por episodio e por ambiente
fig, axes = plt.subplots(1, 2, figsize=(15, 5.8))

x = np.arange(len(ep_summary))
axes[0].bar(x, ep_summary["positivos"], color="#2A9D8F", label="Positivo (+)")
axes[0].bar(x, ep_summary["neutros"], bottom=ep_summary["positivos"], color="#8D99AE", label="Neutro (0)")
axes[0].bar(
    x, ep_summary["negativos"],
    bottom=ep_summary["positivos"] + ep_summary["neutros"],
    color="#E63946", label="Negativo (-)"
)
axes[0].set_xticks(x)
axes[0].set_xticklabels(ep_summary["episodio"], rotation=30)
axes[0].set_ylim(0, 63)
axes[0].set_ylabel("Número de registros diádicos")
axes[0].set_title("A) Interações e Polaridade por Episódio (S01E01–S01E09)")
axes[0].legend(frameon=True, ncol=3, loc="upper center")
for idx, tot in enumerate(ep_summary["registros"]):
    axes[0].text(idx, tot + 1.1, str(tot), ha="center", va="bottom", fontsize=9, fontweight="bold")

env_top = (
    df_rec.groupby(["ambiente", "sinal"]).size().unstack(fill_value=0)
    .assign(total=lambda d: d.sum(axis=1))
    .sort_values("total", ascending=True)
    .tail(12)
)
env_top[["+", "0", "-"]].plot(
    kind="barh", stacked=True, ax=axes[1],
    color=["#2A9D8F", "#8D99AE", "#E63946"]
)
axes[1].set_xlabel("Número de registros diádicos")
axes[1].set_ylabel("Ambiente")
axes[1].set_title("B) Top 12 Ambientes por Volume e Polaridade")
axes[1].legend(["Positivo (+)", "Neutro (0)", "Negativo (-)"], loc="lower right")

plt.tight_layout()
plt.show()
""")

# =============================================================================
# SECAO 7: MODELAGEM DAS REDES
# =============================================================================
md("""
## 7. Modelagem das Redes

Seguindo a Seção 5 da especificação da disciplina e o formalismo de Labatut & Bost (2019), definimos formalmente as decisões estruturais empregadas na construção dos grafos:

1. **Vértices ($V$):** Cada vértice $v \\in V$ representa uma **persona interacional única** ($|V| = 31$), atribuída com `esfera_ontologica` $\\in \\{\\text{Innie\\_Lumon}, \\text{Lumon\\_Gestao}, \\text{Outie\\_Externo}\\}$. Para testar o efeito estrutural da severação, definimos também o grafo contraído **Entidade-Unificada** ($G_{\\text{unif}}$, $|V_{\\text{unif}}| = 28$), colapsando as **3 duplas com interações em ambas as consciências** (`MarkInnie`/`MarkOutie`, `HellyR`/`HelenaEagan`, `HarmonyCobel`/`MrsSelvig`) em indivíduos físicos únicos.
2. **Arestas ($E$) e Não Direcionalidade:** Cada aresta não direcionada $e = (u, v)$ agrega todas as interações observadas entre $u$ e $v$, ordenadas alfabeticamente (`p1 < p2`).
3. **Pesos e Polaridade Assinada ($w, w^+, w^-, \\text{net\\_sign}$):** Toda aresta carrega o peso inteiro $w(u,v) \\ge 1$, contagens positiva ($w^+$), neutra ($w^0$) e negativa ($w^-$), saldo afetivo $s_{\\text{saldo}}(u,v) = w^+ - w^-$ e sinal líquido agregado $\\operatorname{sgn}(s_{\\text{saldo}}) \\in \\{+1, 0, -1\\}$, além do conjunto de episódios e ambientes.
4. **Múltiplas Visões Modeladas:** Além de $G_{\\text{global}}$ e $G_{\\text{unif}}$, construímos $G_{\\text{pre\\_otc}}$ (`S01E01`–`S01E08` sem `DylanHouse`), a série cumulativa $G_1 \\subset \\dots \\subset G_9$, os subgrafos assinados ($G^+, G^-$) e o grafo bipartido Personagem × Ambiente $B = (U, A, E_B)$ com mapas topológicos dos ambientes.
""")

code("""
PALETTE_ESFERA = {
    "Innie_Lumon": "#0077B6",
    "Lumon_Gestao": "#9B2226",
    "Outie_Externo": "#D97706",
    "Misto_Unificado": "#5A189A",
}

def build_network(df_subset: pd.DataFrame, unify_personas: bool = False) -> nx.Graph:
    \"\"\"Constroi grafo nao direcionado ponderado e assinado a partir de um recorte da base.\"\"\"
    G = nx.Graph()
    unify_map = {
        "MarkInnie": "Mark", "MarkOutie": "Mark",
        "HellyR": "HelenaHelly", "HelenaEagan": "HelenaHelly",
        "HarmonyCobel": "CobelSelvig", "MrsSelvig": "CobelSelvig",
    }

    def map_node(pid: str) -> str:
        return unify_map.get(pid, pid) if unify_personas else pid

    for row in df_subset.itertuples(index=False):
        u_raw, v_raw = row.personagem1, row.personagem2
        u, v = map_node(u_raw), map_node(v_raw)
        if u == v:
            continue
        for node, orig in ((u, u_raw), (v, v_raw)):
            if not G.has_node(node):
                if unify_personas and orig in unify_map:
                    esf = "Misto_Unificado"
                else:
                    esf = meta_dict[orig]["esfera_ontologica"]
                G.add_node(node, esfera=esf)
        if not G.has_edge(u, v):
            G.add_edge(
                u, v,
                weight=0, pos=0, neg=0, neu=0,
                ambientes=set(), episodios=set()
            )
        ed = G[u][v]
        ed["weight"] += 1
        if row.sinal == "+":
            ed["pos"] += 1
        elif row.sinal == "-":
            ed["neg"] += 1
        else:
            ed["neu"] += 1
        ed["ambientes"].add(row.ambiente)
        ed["episodios"].add(row.episodio)

    for u, v, d in G.edges(data=True):
        d["net"] = d["pos"] - d["neg"]
        d["sign"] = 1 if d["net"] > 0 else (-1 if d["net"] < 0 else 0)
        d["inv_weight"] = 1.0 / d["weight"]
    return G

G_global = build_network(df_rec, unify_personas=False)
G_unif = build_network(df_rec, unify_personas=True)
df_pre_otc = df_rec[(df_rec["episodio"] != "S01E09") & (df_rec["ambiente"] != "DylanHouse")]
G_pre_otc = build_network(df_pre_otc, unify_personas=False)

print(f"G_global : {G_global.number_of_nodes()} vertices, {G_global.number_of_edges()} arestas, soma pesos={sum(d['weight'] for _,_,d in G_global.edges(data=True))}")
print(f"G_unif   : {G_unif.number_of_nodes()} vertices, {G_unif.number_of_edges()} arestas, soma pesos={sum(d['weight'] for _,_,d in G_unif.edges(data=True))}")
print(f"G_pre_otc: {G_pre_otc.number_of_nodes()} vertices, {G_pre_otc.number_of_edges()} arestas")
""")

# =============================================================================
# SECAO 8: AS 9 ANALISES
# =============================================================================
md("""
## 8. Apresentação das Análises

A seguir são conduzidas **9 análises distintas** seguindo rigorosamente os sete subitens metodológicos exigidos (Título, Pergunta e Objetivo, Técnica, Configuração, Resultados, Interpretação com separação explícita entre fatos observados e hipóteses interpretativas, e Conclusões).
""")

# -----------------------------------------------------------------------------
# ANALISE 1
# -----------------------------------------------------------------------------
md("""
### Análise 1
#### 1. Título
Macroestrutura Topológica e Contraste Ontológico: Rede Canônica Dual-Persona ($G_{\\text{global}}$) vs. Entidade-Unificada ($G_{\\text{unif}}$)

#### 2. Pergunta e Objetivo
**Pergunta:** Qual é a estrutura global da rede social de *Severance* e quanto a separação de consciências (*Innie* vs *Outie* e disfarce *Cobel* vs *Selvig*) alonga as distâncias, reduz a eficiência de comunicação e acentua a segregação estrutural da trama?  
**Objetivo:** Mensurar as propriedades topológicas clássicas em $G_{\\text{global}}$ e compará-las diretamente com sua contração física $G_{\\text{unif}}$, quantificando as distâncias geodésicas entre personas do mesmo indivíduo.

#### 3. Técnica
Extração de métricas globais não direcionadas via `NetworkX`: número de vértices ($N$), arestas ($M$), densidade ($\\rho$), grau médio ($\\langle k \\rangle$), número de componentes conexos, fração no componente gigante (LCC), transitividade global ($C_{\\Delta}$), coeficiente de clusterização médio ($\\langle C \\rangle$), diâmetro ($D$), comprimento médio de menor caminho ($L$) no LCC e eficiência global (`nx.global_efficiency`), além do levantamento de todos os menores caminhos entre duplas cognitivamente separadas.

#### 4. Configuração
Comparam-se $G_{\\text{global}}$ (`31` vértices canônicos, `84` arestas únicas), $G_{\\text{unif}}$ (`28` vértices físicos colapsando os 3 pares duplos) e $G_{\\text{pre\\_otc}}$ (`29` vértices antes do OTC), avaliando caminhos não ponderados sobre o componente gigante (LCC).

#### 5. Resultados
""")

code("""
def global_stats(G: nx.Graph, label: str) -> dict:
    comps = list(nx.connected_components(G))
    lcc = G.subgraph(max(comps, key=len))
    return {
        "Modelo": label,
        "Vertices (N)": G.number_of_nodes(),
        "Arestas (M)": G.number_of_edges(),
        "Densidade": round(nx.density(G), 4),
        "Grau medio": round(2 * G.number_of_edges() / G.number_of_nodes(), 3),
        "Componentes": len(comps),
        "Tamanho LCC": lcc.number_of_nodes(),
        "Clusterizacao media": round(nx.average_clustering(G), 4),
        "Transitividade": round(nx.transitivity(G), 4),
        "Diametro (LCC)": nx.diameter(lcc),
        "Caminho medio (LCC)": round(nx.average_shortest_path_length(lcc), 4),
        "Eficiencia global": round(nx.global_efficiency(G), 4),
    }

df_a1 = pd.DataFrame([
    global_stats(G_global, "Dual-Persona (G_global)"),
    global_stats(G_unif, "Entidade-Unificada (G_unif)"),
    global_stats(G_pre_otc, "Pre-OTC (G_pre_otc)"),
])
display(df_a1)

print("\\nMenor caminho entre personas divididas em G_global:")
dual_pairs = [
    ("MarkInnie", "MarkOutie"),
    ("HellyR", "HelenaEagan"),
    ("HarmonyCobel", "MrsSelvig"),
]
pair_rows = []
for a, b in dual_pairs:
    if a in G_global and b in G_global:
        paths = list(nx.all_shortest_paths(G_global, a, b))
        mids = [p[1:-1] for p in paths]
        mid_txt = "Contato direto (video E01)" if mids == [[]] else ", ".join(m[0] for m in mids)
        pair_rows.append({
            "Persona A": a,
            "Persona B": b,
            "Distancia geod.": nx.shortest_path_length(G_global, a, b),
            "Qtd. menores caminhos": len(paths),
            "Intermediarios": mid_txt,
        })
display(pd.DataFrame(pair_rows))
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:** Os três grafos formam **um único componente conexo** (`LCC = 100%` dos vértices), mas a separação ontológica diminui a densidade de `0.1905` para `0.1806`, reduz a eficiência global de comunicação (`global_efficiency` cai **5,0%**, de `0.5633` para `0.5353`), aumenta o comprimento médio de caminho de `2.0026` para `2.1785` saltos (com diâmetro `4`, subindo para `5` em $G_{\\text{pre\\_otc}}$) e eleva a **transitividade global** (`0.4215` contra `0.4004` em $G_{\\text{unif}}$). Entre os pares divididos, **`MarkInnie`–`MarkOutie`** (`8` intermediários) e **`HarmonyCobel`–`MrsSelvig`** (`1` intermediário: `MarkInnie`) mantêm distância geodésica exata **`2`**, enquanto **`HellyR`–`HelenaEagan`** possui distância **`1`** devido ao vídeo pré-gravado de consentimento exibido em `S01E01` (`HelenaEagan HellyR - MDR`).
- **Hipóteses interpretativas:** O contraste entre distância `2` (Mark e Cobel/Selvig) e distância `1` (Helly/Helena) revela uma assimetria importante da narrativa: embora *Innies* e *Outies* não conversem reciprocamente, a corporação autoriza uma comunicação unilateral de cima para baixo (Helena gravando a negação de demissão para Helly), criando o único canal direto pré-OTC entre uma identidade externa e sua contraparte interna.

#### 7. Conclusões
A modelagem Dual-Persona ($G_{\\text{global}}$) reduz a eficiência global (`0.5633 -> 0.5353`), amplia o caminho médio (`2.00 -> 2.18`) e distingue rigorosamente a separação de `2` saltos de Mark e Cobel/Selvig da assimetria mediada por vídeo entre `HellyR` e `HelenaEagan` (`d = 1`).
""")

# -----------------------------------------------------------------------------
# ANALISE 2
# -----------------------------------------------------------------------------
md("""
### Análise 2
#### 1. Título
Distribuições de Grau ($k$), Força Ponderada ($s$) e Assortatividade / Homofilia por Esfera Ontológica

#### 2. Pergunta e Objetivo
**Pergunta:** Os personagens com maior variedade de conexões (grau $k$) coincidem com aqueles de maior volume interacional acumulado (força $s$), e a rede apresenta mistura preferencial entre vértices de mesmo grau ou de mesma esfera (*Innie*, *Gestão*, *Outie*)?  
**Objetivo:** Comparar grau simples e força ponderada, mensurar assortatividade por grau ($r_{\\text{deg}}$) e homofilia categórica por esfera ontológica ($r_{\\text{esfera}}$), construindo a matriz de mistura completa entre mundos.

#### 3. Técnica
Cálculo de grau $k_i$, força ponderada $s_i = \\sum_j w_{ij}$, intensidade média por vínculo ($s_i / k_i$), correlação de Spearman ($\\rho_s$) entre $k$ e $s$, coeficiente de assortatividade por grau (`nx.degree_assortativity_coefficient`) binário e ponderado, além de assortatividade categórica (`nx.attribute_assortativity_coefficient` + matriz de mistura simetrizada).

#### 4. Configuração
Aplicação sobre $G_{\\text{global}}$ ponderado (`31` vértices, `378` eventos somados), comparando todas as três categorias ontológicas (`Innie_Lumon`, `Lumon_Gestao`, `Outie_Externo`) frente a $G_{\\text{unif}}$.

#### 5. Resultados
""")

code("""
deg_dict = dict(G_global.degree())
str_dict = dict(G_global.degree(weight="weight"))
df_a2 = pd.DataFrame({
    "personagem": list(G_global.nodes()),
    "esfera": [G_global.nodes[n]["esfera"] for n in G_global.nodes()],
    "grau_k": [deg_dict[n] for n in G_global.nodes()],
    "forca_s": [str_dict[n] for n in G_global.nodes()],
}).sort_values(["forca_s", "grau_k"], ascending=False)
df_a2["intensidade_media_s_k"] = (df_a2["forca_s"] / df_a2["grau_k"]).round(2)

rho_ks, p_ks = stats.spearmanr(df_a2["grau_k"], df_a2["forca_s"])
r_deg_unw = nx.degree_assortativity_coefficient(G_global)
r_deg_w = nx.degree_assortativity_coefficient(G_global, weight="weight")
r_esfera = nx.attribute_assortativity_coefficient(G_global, "esfera")
r_esfera_unif = nx.attribute_assortativity_coefficient(G_unif, "esfera")

print(f"Correlacao Spearman (k vs s): rho = {rho_ks:.4f} (p = {p_ks:.2e})")
print(f"Assortatividade de grau (nao ponderada): r_deg = {r_deg_unw:.4f}")
print(f"Assortatividade de grau (ponderada)    : r_deg_w = {r_deg_w:.4f}")
print(f"Assortatividade por esfera ontologica  : r_esfera = {r_esfera:.4f}")
print(f"Assortatividade por esfera (G_unif)    : r_esfera_unif = {r_esfera_unif:.4f}")
display(df_a2.head(14).reset_index(drop=True))

# Matriz de mistura ponderada entre esferas (%)
esferas_ord = ["Innie_Lumon", "Lumon_Gestao", "Outie_Externo"]
mix_counts = pd.DataFrame(0, index=esferas_ord, columns=esferas_ord)
for r in df_rec.itertuples(index=False):
    e1, e2 = r.esfera1, r.esfera2
    mix_counts.loc[e1, e2] += 1
    if e1 != e2:
        mix_counts.loc[e2, e1] += 1
mix_pct = (100 * mix_counts / mix_counts.values.sum()).round(2)

# Visualizacao 2: Painel Triplo Grau vs Forca + Mixing Matrix
fig, axes = plt.subplots(1, 3, figsize=(17.2, 5.2))

sns.histplot(df_a2["grau_k"], bins=11, kde=True, color="#0077B6", ax=axes[0], alpha=0.65)
axes[0].axvline(df_a2["grau_k"].mean(), color="#9B2226", linestyle="--", label=f"Média k = {df_a2['grau_k'].mean():.2f}")
axes[0].axvline(df_a2["grau_k"].median(), color="#2A9D8F", linestyle=":", label=f"Mediana k = {df_a2['grau_k'].median():.1f}")
axes[0].set_title("A) Distribuição de Grau (k)")
axes[0].set_xlabel("Grau k (parceiros únicos)")
axes[0].set_ylabel("Número de vértices")
axes[0].legend()

for esf, col in PALETTE_ESFERA.items():
    if esf == "Misto_Unificado":
        continue
    sub = df_a2[df_a2["esfera"] == esf]
    axes[1].scatter(sub["grau_k"], sub["forca_s"], s=85, color=col, alpha=0.88, edgecolors="white", label=esf)

offsets_b = {
    "MarkInnie": (-3.5, 3.0),
    "HellyR": (-2.4, 5.5),
    "DylanInnie": (-0.4, 5.5),
    "IrvingInnie": (0.4, -6.5),
    "SethMilchick": (0.35, 3.0),
    "MarkOutie": (0.35, 2.5),
    "HarmonyCobel": (0.35, 3.5),
    "DevonHale": (0.35, -4.5),
}
for _, r in df_a2.head(8).iterrows():
    dx, dy = offsets_b.get(r["personagem"], (0.35, 2.0))
    axes[1].annotate(r["personagem"], (r["grau_k"] + dx, r["forca_s"] + dy), fontsize=8.4, fontweight="bold")
axes[1].set_xlim(0, 19.8)
axes[1].set_ylim(-5, 152)
axes[1].set_title(f"B) Grau k × Força Ponderada s (ρ = {rho_ks:.2f})")
axes[1].set_xlabel("Grau simples k")
axes[1].set_ylabel("Força ponderada s (participações totais)")
axes[1].legend(loc="upper left", fontsize=8.5)

sns.heatmap(mix_pct, annot=True, fmt=".1f", cmap="YlGnBu", ax=axes[2], cbar_kws={"label": "% das interações simétricas"})
axes[2].set_title(f"C) Matriz de Mistura entre Esferas (r = {r_esfera:.3f})")
axes[2].set_xlabel("Esfera 2")
axes[2].set_ylabel("Esfera 1")

plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:** Embora grau $k$ e força $s$ apresentem correlação monotônica muito elevada ($\\rho = 0.9322, p = 2.51 \\times 10^{-14}$), observa-se **forte contraste de intensidade interacional**: `MarkInnie` lidera simultaneamente em grau ($k=17$) e força ($s=138$, média `8.12` por parceiro), enquanto `HellyR` ($k=14, s=95$) e `MarkOutie` ($k=14, s=51$) empatam no 2º maior grau com volumes totais quase opostos (`6.79` vs `3.64` por parceiro). O topo de intensidade por vínculo pertence em empate a **`DylanInnie`** e **`IrvingInnie`** (**`9.88`**, $s=79, k=8$). A assortatividade de grau é negativa no modelo não ponderado ($r_{\\text{deg}} = -0.3176$) e levemente negativa no ponderado ($r_{\\text{deg},w} = -0.1655$), enquanto a assortatividade por esfera salta de **`+0.1101`** em $G_{\\text{unif}}$ para **`+0.4549`** em $G_{\\text{global}}$.
- **Hipóteses interpretativas:** A razão $s/k \\approx 9.88$ em Dylan e Irving frente a `3.64` em `MarkOutie` traduz objetivamente a diferença entre **confinamento corporativo repetitivo** e **sociabilidade episódica dispersa** fora da empresa. O salto de $+0.3448$ na assortatividade categórica sob separação Dual-Persona confirma forte homofilia institucional (`37,32%` dos contatos simétricos ocorrem dentro de `Innie_Lumon` e `16,35%` dentro de `Outie_Externo`, restando apenas `5,24%` de mistura direta inter-extremos).

#### 7. Conclusões
A rede exibe distribuição assimétrica de grau (`média = 5.42`, `mediana = 5.0`), padrão **centro-periferia disassortativo por grau ($r = -0.3176$)** e **alta homofilia ontológica ($r = +0.4549$)**, opondo o confinamento de alta repetição em MDR à dispersão relacional de `MarkOutie`.
""")

# -----------------------------------------------------------------------------
# ANALISE 3
# -----------------------------------------------------------------------------
md("""
### Análise 3
#### 1. Título
Centralidades Multidimensionais e Identificação de Pontes Estruturais

#### 2. Pergunta e Objetivo
**Pergunta:** Quem exerce papel de **ponte/corretor estrutural** (*broker*) controlando o fluxo entre submundos isolados versus quem ocupa o núcleo de prestígio e frequência dentro da Lumon?  
**Objetivo:** Comparar quatro medidas clássicas de centralidade — Grau Ponderado, *Betweenness* (não ponderada e ponderada pelo custo inverso $1/w$), *Closeness* e *Eigenvector* (ponderada) — sobre $G_{\\text{global}}$, destacando divergências entre alcance estrutural, largura de banda ponderada e núcleo denso.

#### 3. Técnica
Computação de:
- *Betweenness centrality* não ponderada (`nx.betweenness_centrality`) e ponderada pela distância inversa `inv_weight = 1 / weight`;
- *Closeness centrality* (`nx.closeness_centrality`) sobre o componente conexo único;
- *Eigenvector centrality* ponderada (`nx.eigenvector_centrality(weight="weight")`).  
Observação metodológica: em grafo com componente único ($\\text{LCC}=31$), a *closeness* é comparável globalmente, embora folhas periféricas externas (`PeterKilmer`, `NinaKilmer`, `TheBoard`) atenuem a proximidade média de seus vizinhos diretos.

#### 4. Configuração
Execução sobre $G_{\\text{global}}$ ($N=31, M=84$). Para visualização topológica sem aglomeração no núcleo MDR, adota-se `spring_layout` estrutural (`k=1.55`) com ajuste automático anti-colisão para os 31 rótulos.

#### 5. Resultados
""")

code("""
bet_unw = nx.betweenness_centrality(G_global, normalized=True)
bet_w = nx.betweenness_centrality(G_global, weight="inv_weight", normalized=True)
clo_unw = nx.closeness_centrality(G_global)
eig_w = nx.eigenvector_centrality(G_global, weight="weight", max_iter=1000)

df_a3 = pd.DataFrame({
    "personagem": list(G_global.nodes()),
    "esfera": [G_global.nodes[n]["esfera"] for n in G_global.nodes()],
    "grau_k": [deg_dict[n] for n in G_global.nodes()],
    "forca_s": [str_dict[n] for n in G_global.nodes()],
    "betweenness": [bet_unw[n] for n in G_global.nodes()],
    "bet_ponderada": [bet_w[n] for n in G_global.nodes()],
    "closeness": [clo_unw[n] for n in G_global.nodes()],
    "eigenvector_w": [eig_w[n] for n in G_global.nodes()],
}).sort_values("betweenness", ascending=False)

display(df_a3.head(15).round(4).reset_index(drop=True))

print("\\nTop 6 por Eigenvector Ponderada (nucleo de densidade):")
display(df_a3.sort_values("eigenvector_w", ascending=False).head(6)[["personagem", "esfera", "forca_s", "betweenness", "bet_ponderada", "eigenvector_w"]].round(4).reset_index(drop=True))

# Visualizacao 3: Mapa Topologico Global + Quadrante Betweenness x Eigenvector
fig = plt.figure(figsize=(16.5, 7.2))
gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0])
ax_g = fig.add_subplot(gs[0])
ax_q = fig.add_subplot(gs[1])

pos = nx.spring_layout(G_global, k=1.55, iterations=380, seed=42, weight=None)

edge_colors = ["#2A9D8F" if d["sign"] > 0 else ("#E63946" if d["sign"] < 0 else "#94A3B8") for _, _, d in G_global.edges(data=True)]
edge_widths = [0.7 + 0.30 * min(d["weight"], 15) for _, _, d in G_global.edges(data=True)]
nx.draw_networkx_edges(G_global, pos, ax=ax_g, edge_color=edge_colors, width=edge_widths, alpha=0.55)

node_colors = [PALETTE_ESFERA[G_global.nodes[n]["esfera"]] for n in G_global.nodes()]
node_sizes = [140 + 2800 * bet_unw[n] for n in G_global.nodes()]
nx.draw_networkx_nodes(G_global, pos, ax=ax_g, node_color=node_colors, node_size=node_sizes, edgecolors="white", linewidths=1.1, alpha=0.95)

all_labels = {n: n for n in G_global.nodes()}
lpos_g = spread_labels(pos, all_labels, min_dist=0.125, iters=70)
nx.draw_networkx_labels(
    G_global, lpos_g, labels=all_labels, ax=ax_g, font_size=7.6, font_weight="bold",
    bbox=dict(boxstyle="round,pad=0.13", fc="white", ec="none", alpha=0.80)
)
leg_esf = [
    mpatches.Patch(color="#0077B6", label="Innie_Lumon"),
    mpatches.Patch(color="#9B2226", label="Lumon_Gestao"),
    mpatches.Patch(color="#D97706", label="Outie_Externo"),
]
ax_g.legend(handles=leg_esf, loc="upper left", fontsize=8.5, frameon=True, title="Esfera (tamanho = Betweenness)")
ax_g.margins(0.14)
ax_g.set_title("A) Grafo Global Canônico (S01E01–S01E09): 31 Vértices e Polaridade")
ax_g.axis("off")

for esf, col in PALETTE_ESFERA.items():
    if esf == "Misto_Unificado":
        continue
    sub = df_a3[df_a3["esfera"] == esf]
    ax_q.scatter(sub["betweenness"], sub["eigenvector_w"], s=25 + 4 * sub["forca_s"], color=col, alpha=0.85, edgecolors="white", label=esf)

q_offsets = {
    "MarkInnie": (-0.056, 0.015),
    "HellyR": (0.010, 0.004),
    "DylanInnie": (0.010, 0.018),
    "IrvingInnie": (0.010, -0.024),
    "SethMilchick": (0.010, 0.006),
    "HarmonyCobel": (0.012, 0.012),
    "DevonHale": (0.010, 0.018),
    "DougGraner": (0.010, -0.022),
    "MarkOutie": (-0.056, 0.022),
}
for _, r in df_a3[(df_a3["betweenness"] > 0.04) | (df_a3["eigenvector_w"] > 0.14)].iterrows():
    dx, dy = q_offsets.get(r["personagem"], (0.010, 0.005))
    ax_q.annotate(r["personagem"], (r["betweenness"] + dx, r["eigenvector_w"] + dy), fontsize=8.2, fontweight="bold")
ax_q.set_xlim(-0.02, 0.34)
ax_q.set_ylim(-0.02, 0.62)
ax_q.set_xlabel("Betweenness Centrality não ponderada (mediação estrutural)")
ax_q.set_ylabel("Eigenvector Centrality ponderada (núcleo de prestígio/frequência)")
ax_q.set_title("B) Dissociação entre Mediadores Globais e Núcleo Interno")
ax_q.legend(loc="upper left", fontsize=8.5)

plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:** As métricas distinguem claramente os papéis estruturais da temporada:
  1. **`MarkInnie`** lidera **todas** as dimensões centrais da rede: *Betweenness* não ponderada (`0.2966`), *Betweenness* ponderada (`0.6874`), *Closeness* (`0.6522`) e *Eigenvector* (`0.5624`).
  2. **`MarkOutie`** (`betweenness = 0.2731`, `closeness = 0.5660`, `eigenvector = 0.0178`), **`HellyR`** (`betweenness = 0.1902`, `closeness = 0.6000`, `eigenvector = 0.4723`) e **`SethMilchick`** (`betweenness = 0.1075`, `closeness = 0.6000`, `eigenvector = 0.2648`) formam os principais mediadores entre os blocos interno, gerencial e externo.
  3. Quando os caminhos mínimos passam a priorizar laços de alta frequência (`bet_ponderada` via $1/w$), **`DevonHale` salta do 7º lugar (`0.0621`) para o 2º lugar global (`0.3264`)**, superando `MarkOutie` (`0.3172`) e `HellyR` (`0.2230`).
  4. Na *Eigenvector* ponderada, os quatro refinadores de MDR dominam integralmente o topo: `MarkInnie` (`0.5624`), `HellyR` (`0.4723`), `DylanInnie` (`0.4295`) e `IrvingInnie` (`0.3789`).
- **Hipóteses interpretativas:** A ascensão de `HellyR` em *betweenness* (`0.1902`) e *closeness* (`0.6000`) reflete sua dupla conexão de ruptura — tanto pelo vídeo com `HelenaEagan` em `S01E01` quanto pelo papel no *Eagan Family Gala* em `S01E09`. Já o salto de `DevonHale` na *betweenness* ponderada (`0.0621 -> 0.3264`) reafirma o vínculo familiar irmão-irmã como o corredor de maior largura de banda do clímax.

#### 7. Conclusões
A comparação entre *Betweenness* binária, *Betweenness* ponderada e *Eigenvector* distingue rigorosamente o **pivô central da narrativa** (`MarkInnie`), os **conectores de fronteira** (`MarkOutie`, `HellyR`, `SethMilchick`), o **corredor familiar de alta largura de banda** (`DevonHale`) e a **câmara interna de alta densidade** (`MDR`).
""")

# -----------------------------------------------------------------------------
# ANALISE 4
# -----------------------------------------------------------------------------
md("""
### Análise 4
#### 1. Título
Experimento de Ablação Estrutural: Fragmentação da Severação via Remoção da Gestão Lumon, Ponte `HelenaEagan` e Protocolo OTC

#### 2. Pergunta e Objetivo
**Pergunta:** Ao remover os agentes corporativos não severados (`Lumon_Gestao`), a arquitetura da Lumon realmente isola os *Innies* dos *Outies* em componentes desconectados — qual o papel do vídeo inicial de `HelenaEagan` antes do OTC e qual é o impacto irreversível do *Overtime Contingency* (OTC) em `S01E09`?  
**Objetivo:** Conduzir um teste contrafactual em três estágios comparando $G_{\\text{pre\\_otc}}$ (`S01E01`–`S01E08`) contra $G_{\\text{global}}$ (`S01E01`–`S01E09`).

#### 3. Técnica
Remoção progressiva dirigida de conjuntos de vértices (*targeted node ablation*):
1. Rede Completa;
2. Remoção de toda a esfera `Lumon_Gestao` (`HarmonyCobel`, `SethMilchick`, `DougGraner`, `Natalie`, `JameEagan`, `TheBoard`);
3. Remoção adicional de `HelenaEagan` (isolando o efeito da ponte de vídeo/estacionamento de `S01E01` para avaliar exclusivamente as pontes síncronas criadas pelo OTC).

#### 4. Configuração
Aplicado paralelamente sobre $G_{\\text{pre\\_otc}}$ (`29` vértices) e $G_{\\text{global}}$ (`31` vértices), medindo componentes conexos, LCC e eficiência global.

#### 5. Resultados
""")

code("""
gestao_nodes = [n for n, d in G_global.nodes(data=True) if d["esfera"] == "Lumon_Gestao"]

def run_ablation_suite(G_base: nx.Graph, tag: str) -> list[dict]:
    scenarios = [
        ("1. Rede Completa", []),
        ("2. Sem Lumon_Gestao", [n for n in gestao_nodes if n in G_base]),
        ("3. Sem Gestao + HelenaEagan", [n for n in gestao_nodes + ["HelenaEagan"] if n in G_base]),
    ]
    rows = []
    for cname, rem in scenarios:
        H = G_base.copy()
        H.remove_nodes_from(rem)
        comps = sorted(nx.connected_components(H), key=len, reverse=True)
        comp_desc = []
        for idx, c in enumerate(comps[:4], 1):
            esf_c = Counter(G_global.nodes[x]["esfera"] for x in c)
            comp_desc.append(f"C{idx}({len(c)}):{dict(esf_c)}")
        rows.append({
            "Cenario Base": tag,
            "Etapa Ablacao": cname,
            "Vertices Restantes": H.number_of_nodes(),
            "Componentes": len(comps),
            "Tamanho LCC": len(comps[0]) if comps else 0,
            "Eficiencia Global": round(nx.global_efficiency(H), 4) if H.number_of_nodes() > 1 else 0.0,
            "Composicao dos Componentes": " | ".join(comp_desc),
        })
    return rows

df_a4 = pd.DataFrame(run_ablation_suite(G_pre_otc, "Pre-OTC (E01-E08)") + run_ablation_suite(G_global, "Temporada Completa (E01-E09)"))
pd.set_option("display.max_colwidth", 140)
display(df_a4)

# Visualizacao 4: Grafico comparativo de fragmentacao
fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.4))
for ax, metric, title, ylim_val, fmt_s in [
    (axes[0], "Componentes", "A) Fragmentação (Número de Componentes Conexos)", 2.9, "%d"),
    (axes[1], "Eficiencia Global", "B) Resiliência da Eficiência Global de Comunicação", 0.65, "%.3f"),
]:
    piv = df_a4.pivot(index="Etapa Ablacao", columns="Cenario Base", values=metric)
    piv.plot(kind="bar", ax=ax, color=["#D97706", "#0077B6"], edgecolor="white")
    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylim(0, ylim_val)
    ax.tick_params(axis="x", rotation=12)
    ax.legend(loc="upper center", ncol=2, frameon=True)
    for cont in ax.containers:
        ax.bar_label(cont, fmt=fmt_s, fontsize=8.5, padding=3)
plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:**
  1. Em **`Pre-OTC` (`S01E01`–`S01E08`)**, remover os `5` vértices de `Lumon_Gestao` ainda deixa `1` componente único (`24` vértices, eficiência `0.4624`), sustentado **exclusivamente** pela cadeia `HellyR — HelenaEagan — MarkOutie` formada pelo vídeo de orientação e pelo encontro no estacionamento em `S01E01`. Quando `HelenaEagan` também é removida (Etapa 3), **o grafo parte-se imediatamente em `2` componentes 100% puros**: `14` vértices `Outie_Externo` e `9` vértices `Innie_Lumon`, derrubando a eficiência global em **`-31,5%`** (`0.4889 -> 0.3347`).
  2. Em **`Temporada Completa` (`S01E01`–`S01E09`)**, ao aplicar exatamente a mesma remoção completa (`Lumon_Gestao` + `HelenaEagan`), **o grafo permanece inteiramente conectado em `1` único bloco de `24` vértices** e a eficiência global até sobe ligeiramente com a remoção de nós periféricos de gestão (`0.5353 -> 0.5391`)!
- **Hipóteses interpretativas:** Esse achado é narrativamente notável: no pré-OTC, apenas a cúpula não severada e o vídeo institucional da herdeira Eagan mantinham *Innies* e *Outies* no mesmo grafo conexo. Com o disparo do **Overtime Contingency** em `S01E06` e `S01E09`, os *Innies* constroem pontes diretas irreversíveis sobre o mundo externo (`MarkInnie–DevonHale`, `HellyR–GabbyArteta`, `DylanInnie–DylansSon`), tornando a segregação impossível mesmo após a remoção de toda a camada administrativa e corporativa.

#### 7. Conclusões
A ablação em 3 estágios revela com precisão cirúrgica que a barreira pré-OTC dependia apenas da gestão e da ponte unilateral `HelenaEagan` (partindo-se em 2 ilhas puras com queda de `-31,5%` na eficiência ao removê-las), enquanto o OTC de `S01E09` solda definitivamente os dois mundos em `1` único componente resiliente (`eficiência = 0.5391`).
""")

# -----------------------------------------------------------------------------
# ANALISE 5
# -----------------------------------------------------------------------------
md("""
### Análise 5
#### 1. Título
Detecção de Comunidades, Modularidade Estrutural ($Q$) e Descoberta Cega das Fronteiras da Lumon

#### 2. Pergunta e Objetivo
**Pergunta:** Algoritmos não supervisionados de detecção de comunidades conseguem reconstruir automaticamente os grupos narrativos (Piso Severed, Gestão Lumon, Vizinhança Outie) utilizando apenas a matriz ponderada de interações — e onde posicionam identidades ambíguas como `MrsSelvig` vs `HarmonyCobel`?  
**Objetivo:** Comparar partições geradas pelos algoritmos **Louvain** e **Clauset-Newman-Moore (Greedy Modularity)** sobre $G_{\\text{global}}$, avaliando modularidade $Q$ e pureza por esfera ontológica.

#### 3. Técnica
Execução de `community.louvain_communities(G_global, weight='weight', seed=42)` e `community.greedy_modularity_communities(G_global, weight='weight')`, cálculo da modularidade ponderada ($Q$) e tabulação da composição por esfera ontológica de cada comunidade encontrada sem uso prévio dos rótulos de esfera.

#### 4. Configuração
Entrada: $G_{\\text{global}}$ ponderado (`31` vértices, `84` arestas), semente fixa `seed=42` para reprodutibilidade exata de Louvain e reutilização das coordenadas espaciais calibradas `pos` para consistência visual com a Análise 3.

#### 5. Resultados
""")

code("""
comms_lv = sorted(community.louvain_communities(G_global, weight="weight", seed=42), key=len, reverse=True)
comms_gm = sorted(community.greedy_modularity_communities(G_global, weight="weight"), key=len, reverse=True)

q_lv = community.modularity(G_global, comms_lv, weight="weight")
q_gm = community.modularity(G_global, comms_gm, weight="weight")
print(f"Louvain          : k = {len(comms_lv)} comunidades | Modularidade ponderada Q = {q_lv:.4f}")
print(f"Greedy Modularity: k = {len(comms_gm)} comunidades | Modularidade ponderada Q = {q_gm:.4f}")

lv_rows = []
node_to_comm = {}
for idx, c in enumerate(comms_lv, 1):
    esf_c = Counter(G_global.nodes[n]["esfera"] for n in c)
    dom_esf = esf_c.most_common(1)[0][0]
    pureza = esf_c[dom_esf] / len(c)
    for n in c:
        node_to_comm[n] = idx
    lv_rows.append({
        "Comunidade Louvain": f"C{idx}",
        "Tamanho": len(c),
        "Composicao Esferas": str(dict(esf_c)),
        "Pureza (%)": round(100 * pureza, 1),
        "Membros": ", ".join(sorted(c)),
    })
display(pd.DataFrame(lv_rows))

# Visualizacao 5: Grafo por Comunidades Louvain + Pureza por Esfera
fig, axes = plt.subplots(1, 2, figsize=(16.5, 6.6), gridspec_kw={"width_ratios": [1.4, 0.9]})
comm_palette = {1: "#0077B6", 2: "#D97706", 3: "#9B2226", 4: "#6D28D9"}
c_colors = [comm_palette[node_to_comm[n]] for n in G_global.nodes()]

nx.draw_networkx_edges(G_global, pos, ax=axes[0], edge_color="#94A3B8", width=edge_widths, alpha=0.45)
nx.draw_networkx_nodes(G_global, pos, ax=axes[0], node_color=c_colors, node_size=node_sizes, edgecolors="white", linewidths=1.1, alpha=0.95)
nx.draw_networkx_labels(
    G_global, lpos_g, labels=all_labels, ax=axes[0], font_size=7.5, font_weight="bold",
    bbox=dict(boxstyle="round,pad=0.13", fc="white", ec="none", alpha=0.80)
)
axes[0].legend(
    handles=[mpatches.Patch(color=comm_palette[i], label=f"C{i} (n={len(comms_lv[i-1])})") for i in range(1, len(comms_lv) + 1)],
    loc="upper left", title=f"Louvain (Q = {q_lv:.4f})", fontsize=8.5
)
axes[0].margins(0.14)
axes[0].set_title("A) Comunidades Detectadas por Louvain (sem rótulos pré-informados)")
axes[0].axis("off")

comp_df = pd.DataFrame([
    {
        "Comunidade": f"C{i}",
        "Innie_Lumon": sum(1 for n in c if G_global.nodes[n]["esfera"] == "Innie_Lumon"),
        "Lumon_Gestao": sum(1 for n in c if G_global.nodes[n]["esfera"] == "Lumon_Gestao"),
        "Outie_Externo": sum(1 for n in c if G_global.nodes[n]["esfera"] == "Outie_Externo"),
    }
    for i, c in enumerate(comms_lv, 1)
]).set_index("Comunidade")
comp_df.plot(
    kind="bar", stacked=True, ax=axes[1],
    color=[PALETTE_ESFERA["Innie_Lumon"], PALETTE_ESFERA["Lumon_Gestao"], PALETTE_ESFERA["Outie_Externo"]],
    edgecolor="white"
)
axes[1].set_ylabel("Número de personagens")
axes[1].set_title("B) Alinhamento entre Comunidades Louvain e Esferas Ontológicas")
axes[1].tick_params(axis="x", rotation=0)

plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:** Ambos os algoritmos obtêm modularidade ponderada coerente em **3 macro-comunidades** ($Q = 0.2939$ para Louvain; $Q = 0.3073$ para Greedy Modularity):
  - **C1 (`n = 14`, `64,3% Innie_Lumon`)**: agrupa integralmente todos os **9 vértices de `Innie_Lumon`**, acoplados exatamente aos contatos capturados durante o OTC no *Eagan Gala* (`Natalie`, `JameEagan`, `AngeloArteta`, `GabbyArteta`) e em `DylanHouse` (`DylansSon`).
  - **C2 (`n = 12`, `100,0% Outie_Externo`)**: isola com **pureza absoluta (`100%`)** todo o círculo civil externo de `MarkOutie` — incluindo **`MrsSelvig`** (`Alexa`, `Danise`, `DevonHale`, `JuneKilmer`, `MarkOutie`, `MrsSelvig`, `NinaKilmer`, `Patton`, `PeterKilmer`, `Rebeck`, `Reghabi`, `RickenHale`).
  - **C3 (`n = 5`, `80,0% Lumon_Gestao`)**: concentra a gestão operacional interna (`HarmonyCobel`, `SethMilchick`, `DougGraner`, `TheBoard`) junto a `HelenaEagan` pré-severação.
- **Hipóteses interpretativas:** Mesmo sem acesso prévio aos rótulos ontológicos, o algoritmo de modularidade separa perfeitamente as duas faces de Cobel: **`HarmonyCobel` permanece na cúpula corporativa (`C3`) enquanto `MrsSelvig` é absorvida com 100% de aderência pela comunidade civil (`C2`)**. A absorção dos convidados do Gala em `C1` reflete diretamente a atuação dominante de `HellyR` durante o OTC em `S01E09`.

#### 7. Conclusões
A partição por modularidade ponderada ($Q = 0.2939$ em Louvain / $0.3073$ em Greedy Modularity) recupera integralmente o módulo civil externo com **100% de pureza (`C2`)**, agrupa todos os 9 `Innie_Lumon` em `C1` com seus alvos do OTC e separa estruturalmente `HarmonyCobel` (`C3`) de `MrsSelvig` (`C2`).
""")

# -----------------------------------------------------------------------------
# ANALISE 6
# -----------------------------------------------------------------------------
md("""
### Análise 6
#### 1. Título
Assinatura Afetiva ($G^+$ vs $G^-$) e Equilíbrio Estrutural de Heider em Tríades Assinadas

#### 2. Pergunta e Objetivo
**Pergunta:** Conflitos (`-`) e alianças (`+`) distribuem-se simetricamente entre os grupos, e a rede assinada de *Severance* satisfaz a Teoria do Equilíbrio Estrutural de Heider?  
**Objetivo:** Comparar propriedades estruturais dos subgrafos positivo e negativo, mensurar taxas de conflito intragrupo vs intergrupo (inclusive dentro da própria gestão Lumon) e enumerar todas as tríades assinadas balanceadas e desbalanceadas.

#### 3. Técnica
Construção de $G^+$ (arestas com saldo $w^+ - w^- > 0$) e $G^-$ (arestas com saldo $w^+ - w^- < 0$), acompanhada da enumeração completa de triângulos (`nx.enumerate_all_cliques`) sobre o grafo assinado $G_{\\pm}$ (`sign` $\\in \\{+1, -1\\}$). Conforme a Teoria de Heider / Cartwright-Harary (1956), tríades com produto dos sinais igual a $+1$ (`(+ + +)` e `(- - +)`) são **balanceadas**; tríades com produto igual a $-1$ (`(- + +)` e `(- - -)`) configuram **tensão desbalanceada**.

#### 4. Configuração
Aplicado às `58` arestas não neutras de $G_{\\text{global}}$ (`35` com saldo positivo, `23` com saldo negativo; as `26` arestas estritamente neutras são excluídas da projeção assinada $\\{\\pm 1\\}$).

#### 5. Resultados
""")

code("""
df_rec["par_esferas"] = df_rec.apply(lambda r: " <-> ".join(sorted([r["esfera1"], r["esfera2"]])), axis=1)
esf_sig_tab = (
    df_rec.groupby(["par_esferas", "sinal"]).size().unstack(fill_value=0)
    .assign(total=lambda d: d.sum(axis=1))
)
esf_sig_tab["%_conflito(-)"] = (100 * esf_sig_tab["-"] / esf_sig_tab["total"]).round(1)
esf_sig_tab["%_cooperacao(+)"] = (100 * esf_sig_tab["+"] / esf_sig_tab["total"]).round(1)
display(esf_sig_tab.sort_values("total", ascending=False))

G_pos = nx.Graph([(u, v, d) for u, v, d in G_global.edges(data=True) if d["net"] > 0])
G_neg = nx.Graph([(u, v, d) for u, v, d in G_global.edges(data=True) if d["net"] < 0])
G_pm = nx.Graph([(u, v, d) for u, v, d in G_global.edges(data=True) if d["sign"] != 0])

print(f"G+ (saldo > 0): {G_pos.number_of_nodes()} vertices, {G_pos.number_of_edges()} arestas, comps={nx.number_connected_components(G_pos)}, avg_clust={nx.average_clustering(G_pos):.4f}")
print(f"G- (saldo < 0): {G_neg.number_of_nodes()} vertices, {G_neg.number_of_edges()} arestas, comps={nx.number_connected_components(G_neg)}, avg_clust={nx.average_clustering(G_neg):.4f}")

tris = [tuple(c) for c in nx.enumerate_all_cliques(G_pm) if len(c) == 3]
tri_counts = Counter()
unbal_examples = []
for a, b, c in tris:
    s_ab, s_bc, s_ac = G_pm[a][b]["sign"], G_pm[b][c]["sign"], G_pm[a][c]["sign"]
    key = tuple(sorted((s_ab, s_bc, s_ac)))
    tri_counts[key] += 1
    if s_ab * s_bc * s_ac < 0:
        unbal_examples.append((a, b, c, {f"{a}-{b}": s_ab, f"{b}-{c}": s_bc, f"{a}-{c}": s_ac}))

bal = tri_counts[(1, 1, 1)] + tri_counts[(-1, -1, 1)]
unbal = tri_counts[(-1, 1, 1)] + tri_counts[(-1, -1, -1)]
print(f"\\nTriades assinadas em G_pm: Total = {len(tris)} | Balanceadas = {bal} ({100*bal/len(tris):.1f}%) | Desbalanceadas = {unbal} ({100*unbal/len(tris):.1f}%)")
for k, v in sorted(tri_counts.items()):
    status = "Balanceada" if (k[0]*k[1]*k[2] > 0) else "Desbalanceada (Tensao)"
    print(f"  Padrao {k}: {v:2d} ({status})")

print(f"\\nTodas as {len(unbal_examples)} triades desbalanceadas (zonas de tensao dramatica):")
for ex in unbal_examples:
    print(" ", ex)

# Visualizacao 6: Matriz de Conflito/Cooperacao + Equilibrio de Heider
fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.4))

plot_sig = esf_sig_tab[["+", "0", "-"]].div(esf_sig_tab["total"], axis=0) * 100
plot_sig.plot(kind="barh", stacked=True, ax=axes[0], color=["#2A9D8F", "#8D99AE", "#E63946"])
axes[0].set_xlabel("Proporção (%) das interações")
axes[0].set_ylabel("Par de Esferas")
axes[0].set_title("A) Perfil de Sinal (+) / (0) / (-) Dentro e Entre Esferas")
axes[0].legend(["Positivo (+)", "Neutro (0)", "Negativo (-)"], bbox_to_anchor=(0.5, -0.22), loc="upper center", ncol=3, frameon=True)

labels_h = ["(+, +, +)\\nBalanceada", "(-, -, +)\\nBalanceada", "(-, +, +)\\nDesbalanceada", "(-, -, -)\\nDesbalanceada"]
vals_h = [tri_counts[(1, 1, 1)], tri_counts[(-1, -1, 1)], tri_counts[(-1, 1, 1)], tri_counts[(-1, -1, -1)]]
cols_h = ["#2A9D8F", "#457B9D", "#F4A261", "#E63946"]
bars = axes[1].bar(labels_h, vals_h, color=cols_h, edgecolor="white")
axes[1].bar_label(bars, fontsize=10, fontweight="bold", padding=3)
axes[1].set_ylabel("Número de tríades")
axes[1].set_title(f"B) Equilíbrio Estrutural de Heider ({100*bal/len(tris):.1f}% Balanceadas)")
axes[1].set_ylim(0, max(vals_h) + 5)

plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:**
  1. A maior taxa de hostilidade ocorre na fronteira de disciplina **`Innie_Lumon <-> Lumon_Gestao`**, com **`37,3%` de interações negativas (`25/67`) e apenas `4,5%` positivas (`3/67`)**. Dentro da própria **`Lumon_Gestao <-> Lumon_Gestao`**, observa-se apenas **`4,3%` de cooperação positiva (`1/23`)** contra **`21,7%` de atritos (`5/23`)** e `73,9%` de protocolos neutros (`17/23`). Já entre pares internos (`Innie <-> Innie`, `45,5%` `+`) e civis (`Outie <-> Outie`, `53,8%` `+`), prevalece cooperação.
  2. Estruturalmente, $G^+$ tem alta clusterização média (**`0.4919`**, 22 vértices, 35 arestas), enquanto $G^-$ tem baixa clusterização (**`0.1778`**, 18 vértices, 23 arestas), indicando que alianças formam triângulos coesos enquanto o conflito se concentra em confrontos bilaterais assimétricos.
  3. Das **44 tríades assinadas em $G_{\\pm}$**, **`70,5%` (`31/44`) são balanceadas** (`19` `(+,+,+)` e `12` `(-,-,+)` de coalizão contra antagonistas comuns). As **`13` (`29,5%`) tríades desbalanceadas** dividem-se em `9` de padrão `(-,+,+)` — como `(MarkInnie, MrsSelvig, DevonHale)` e `(MarkInnie, MrsSelvig, RickenHale)` no clímax do OTC — e `4` de padrão `(-,-,-)`, centradas na hostilidade triangular entre `HarmonyCobel`, `SethMilchick`/`DougGraner`/`Natalie` e os rebeldes `HellyR`/`MarkInnie`.
- **Hipóteses interpretativas:** A escassez quase absoluta de interações positivas dentro da gestão Lumon (`4,3%`) frente a `45,5%` entre Innies e `53,8%` entre Outies evidencia que o poder corporativo se sustenta por vigilância fria e rivalidade interna, enquanto a solidariedade coletiva emerge da resistência dos subordinados.

#### 7. Conclusões
A análise assinada quantifica que o conflito concentra-se na relação `Innie ↔ Gestão` (`37,3%` `-`) e dentro da gestão (`21,7%` `-` vs apenas `4,3%` `+`), com `70,5%` de tríades obedecendo ao equilíbrio de Heider e focos de desbalanceamento apontando precisamente as tensões dramáticas da série.
""")

# -----------------------------------------------------------------------------
# ANALISE 7
# -----------------------------------------------------------------------------
md("""
### Análise 7
#### 1. Título
Evolução Temporal Cumulativa e Longitudinal da Rede (`S01E01` → `S01E09`)

#### 2. Pergunta e Objetivo
**Pergunta:** Como o crescimento de vértices, densidade e taxa de conflito evoluem episódio a episódio, e qual é a assinatura quantitativa exata do clímax `S01E09` sobre o colapso da fronteira Innie/Outie?  
**Objetivo:** Rastrear séries temporais de janelas episódicas isoladas e da rede cumulativa $G_{1..t}$, medindo cruzamentos diretos `Innie_Lumon` ↔ `Outie_Externo` ao longo dos 9 episódios.

#### 3. Técnica
Construção sequencial dos grafos acumulados $G_{\\text{cum}(t)}$ para $t \\in \\{1..9\\}$, extraindo densidade cumulativa, número de arestas diretas entre `Innie_Lumon` e `Outie_Externo`, menor caminho geodésico dinâmico entre `MarkInnie` e `MarkOutie` e percentuais episódicos de registros `+` e `-`.

#### 4. Configuração
Sequência cronológica oficial `S01E01` a `S01E09`, mantendo constantes as regras canônicas de nós e ambientes sobre os `31` personagens.

#### 5. Resultados
""")

code("""
eps = [f"S01E{i:02d}" for i in range(1, 10)]
temp_rows = []
for i in range(1, 10):
    sub_ep = df_rec[df_rec["episodio"] == eps[i - 1]]
    sub_cum = df_rec[df_rec["episodio"].isin(eps[:i])]
    G_t = build_network(sub_cum, unify_personas=False)
    cross_edges = sum(
        1 for u, v in G_t.edges()
        if {G_t.nodes[u]["esfera"], G_t.nodes[v]["esfera"]} == {"Innie_Lumon", "Outie_Externo"}
    )
    pos_rate = 100 * (sub_ep["sinal"] == "+").mean()
    neg_rate = 100 * (sub_ep["sinal"] == "-").mean()
    d_mark = nx.shortest_path_length(G_t, "MarkInnie", "MarkOutie")
    temp_rows.append({
        "Episodio": eps[i - 1],
        "Vertices acum.": G_t.number_of_nodes(),
        "Arestas acum.": G_t.number_of_edges(),
        "Densidade acum.": round(nx.density(G_t), 4),
        "Arestas diretas Innie-Outie": cross_edges,
        "Dist(MarkInnie, MarkOutie)": d_mark,
        "% Pos (+) no ep": round(pos_rate, 1),
        "% Neg (-) no ep": round(neg_rate, 1),
    })

df_a7 = pd.DataFrame(temp_rows)
display(df_a7)

# Visualizacao 7: Series Temporais da Temporada
fig, axes = plt.subplots(1, 2, figsize=(15, 5))

ax1 = axes[0]
ax1.plot(df_a7["Episodio"], df_a7["Arestas acum."], marker="o", lw=2.3, color="#0077B6", label="Arestas únicas acumuladas")
ax1.plot(df_a7["Episodio"], df_a7["Vertices acum."], marker="s", lw=2.0, color="#6D28D9", label="Vértices acumulados")
ax1.set_title("A) Crescimento Cumulativo e Salto Estrutural no OTC (S01E09)")
ax1.set_ylabel("Quantidade acumulada")
ax1.tick_params(axis="x", rotation=30)
ax1_r = ax1.twinx()
ax1_r.bar(df_a7["Episodio"], df_a7["Arestas diretas Innie-Outie"], alpha=0.30, color="#E63946", label="Arestas diretas Innie ↔ Outie")
ax1_r.set_ylabel("Arestas diretas Innie ↔ Outie", color="#9B2226")
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax1_r.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=8.2)

axes[1].plot(df_a7["Episodio"], df_a7["% Pos (+) no ep"], marker="o", lw=2.2, color="#2A9D8F", label="% Positivas (+)")
axes[1].plot(df_a7["Episodio"], df_a7["% Neg (-) no ep"], marker="^", lw=2.2, color="#E63946", label="% Negativas (-)")
axes[1].annotate("Calmaria pré-OTC\\n(2,6% conflito)", xy=("S01E08", 2.6), xytext=("S01E05", 6.5),
                 arrowprops=dict(arrowstyle="->", color="#9B2226"), fontsize=8.5, fontweight="bold")
axes[1].set_title("B) Dinâmica Emocional Episódica (+ vs -)")
axes[1].set_ylabel("Percentual das interações (%)")
axes[1].tick_params(axis="x", rotation=30)
axes[1].legend()

plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:**
  1. Do piloto **`S01E01` até `S01E05`**, o número acumulado de arestas diretas `Innie_Lumon` ↔ `Outie_Externo` permanece travado em **`1`** (exclusivamente o vídeo de `HelenaEagan` dirigido a `HellyR`). Em `S01E06`, o OTC #1 adiciona a 2ª ligação (`DylanInnie–DylansSon`). Em **`S01E09`**, esse índice dispara de `2` para **`10` arestas diretas** e o total de arestas únicas salta de `70` para **`84` (+14 díades inéditas em um único episódio)** — incremento de `+20,0%` em toda a rede.
  2. A distância geodésica `Dist(MarkInnie, MarkOutie)` inicia em **`3`** em `S01E01` (`MarkOutie – HelenaEagan – HellyR – MarkInnie`) e cai permanentemente para **`2`** a partir do telefonema médico em `S01E02`.
  3. **`S01E08`** apresenta simultaneamente o pico positivo da temporada (**`68,4%` `+`**) e o vale mínimo de conflito (**`2,6%` `-`**, apenas 1 registro em 38), imediatamente antecedendo o choque de `S01E09`.
- **Hipóteses interpretativas:** O padrão temporal confirma cinco episódios de contenção estrita (apenas o vídeo institucional de E01), um ensaio localizado no episódio 6 (`1` nova ponte), falsa harmonia no episódio 8 (`68,4%` `+`) e explosão relacional síncrona em `S01E09` (`2 -> 10` pontes diretas `Innie–Outie`).

#### 7. Conclusões
A série longitudinal confirma dois regimes distintos na 1ª temporada: contenção regulada (`E01–E08`) seguida de **transição de fase abrupta em `S01E09`** (`2 -> 10` pontes diretas `Innie–Outie` e +14 novas díades após a calmaria estratégica de `E08`).
""")

# -----------------------------------------------------------------------------
# ANALISE 8
# -----------------------------------------------------------------------------
md("""
### Análise 8
#### 1. Título
Grafo Bipartido Personagem × Ambiente, Entropia Espacial e Mapas Esquemáticos de Locais (Dentro da Lumon vs. Mundo Externo)

#### 2. Pergunta e Objetivo
**Pergunta:** Quais personagens transitam por maior diversidade de cenários físicos (alta entropia espacial) em oposição ao confinamento disciplinar, e como o volume e a polaridade das interações se distribuem espacialmente pelos cômodos internos da Lumon e pelos locais externos?  
**Objetivo:** Modelar o grafo bipartido $B = (U_{\\text{personagens}}, A_{\\text{ambientes}}, E_B)$, calcular entropia espacial de Shannon por personagem e construir **mapas espaciais quantitativos de interações por local** — com destaque para o **Mapa do Piso Severed (Dentro da Lumon)**.

#### 3. Técnica
Construção de grafo bipartido no `NetworkX` (`bipartite=0` para personagens, `bipartite=1` para ambientes), cálculo da **Entropia de Shannon** sobre a distribuição espacial de cada personagem:  
$$H(u) = -\\sum_{a \\in A} p(a \\mid u) \\log_2 p(a \\mid u)$$
e renderização de mapa esquemático topológico-espacial dos `19` ambientes da Lumon (`18` internos + `LumonExterior`) e dos `12` ambientes externos/remotos, exibindo contagem total, polaridade (`+ / 0 / -`) e número de personagens distintos por local (com exportação em `docs/mapa_locais_lumon.png`, `docs/mapa_locais_geral.png` e `docs/mapa_interativo_locais_lumon.html`).

#### 4. Configuração
Aplicado sobre todos os `31` personagens e `31` ambientes normalizados da base revisada ($N_B = 62$ nós, $M_B = 138$ arestas personagem-ambiente).

#### 5. Resultados
""")

code("""
B = nx.Graph()
char_env_counts = defaultdict(Counter)
env_char_sets = defaultdict(set)
env_sig_counts = defaultdict(Counter)

for r in df_rec.itertuples(index=False):
    env_sig_counts[r.ambiente][r.sinal] += 1
    env_char_sets[r.ambiente].update((r.personagem1, r.personagem2))
    for p in (r.personagem1, r.personagem2):
        char_env_counts[p][r.ambiente] += 1

for p, cnt in char_env_counts.items():
    B.add_node(p, bipartite=0, esfera=meta_dict[p]["esfera_ontologica"])
    for env, w in cnt.items():
        B.add_node(env, bipartite=1)
        B.add_edge(p, env, weight=w)

ent_rows = []
for p, cnt in char_env_counts.items():
    tot = sum(cnt.values())
    H = -sum((v / tot) * math.log2(v / tot) for v in cnt.values())
    top_env, top_cnt = cnt.most_common(1)[0]
    ent_rows.append({
        "personagem": p,
        "esfera": meta_dict[p]["esfera_ontologica"],
        "ambientes_distintos": len(cnt),
        "participacoes": tot,
        "entropia_H_bits": round(max(0.0, H), 3),
        "ambiente_principal": f"{top_env} ({100*top_cnt/tot:.0f}%)",
    })
df_a8_chars = pd.DataFrame(ent_rows).sort_values(["entropia_H_bits", "ambientes_distintos"], ascending=False)
print(f"Grafo bipartido B: {B.number_of_nodes()} vertices, {B.number_of_edges()} arestas")
print("Top 12 personagens por entropia espacial (H em bits):")
display(df_a8_chars.head(12).reset_index(drop=True))

print("\\nTodos os personagens Innie_Lumon ordenados por entropia espacial:")
display(df_a8_chars[df_a8_chars["esfera"] == "Innie_Lumon"].reset_index(drop=True))

env_mix_rows = []
for env, cs in env_char_sets.items():
    esfs = Counter(meta_dict[c]["esfera_ontologica"] for c in cs)
    sc = env_sig_counts[env]
    tot_e = sum(sc.values())
    env_mix_rows.append({
        "ambiente": env,
        "interacoes": tot_e,
        "pos": sc["+"],
        "neu": sc["0"],
        "neg": sc["-"],
        "personagens_distintos": len(cs),
        "esferas_distintas": len(esfs),
        "composicao": str(dict(esfs)),
    })
df_a8_envs = pd.DataFrame(env_mix_rows).sort_values(["interacoes", "personagens_distintos"], ascending=False)
print("\\nTop 15 ambientes por volume de interacoes e mistura ontologica:")
display(df_a8_envs.head(15).reset_index(drop=True))

# =========================================================================
# Visualizacao 8: MAPA ESQUEMATICO DE LOCAIS (DENTRO DA LUMON + EXTERNO)
# =========================================================================
def room_color(env_name: str) -> str:
    sc = env_sig_counts[env_name]
    tot = max(1, sum(sc.values()))
    score = (sc["+"] - sc["-"]) / tot  # [-1, +1]
    cmap = mcolors.LinearSegmentedColormap.from_list("sev", ["#E63946", "#CBD5E1", "#2A9D8F"])
    return mcolors.to_hex(cmap((score + 1.0) / 2.0))

def draw_room_box(ax, cx, cy, w, h, env_name, subtitle="", border="#1E293B"):
    sc = env_sig_counts[env_name]
    tot = sum(sc.values())
    n_chars = len(env_char_sets[env_name])
    fc = room_color(env_name)
    lw = 1.2 + 0.25 * math.sqrt(tot)
    box = FancyBboxPatch(
        (cx - w/2, cy - h/2), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.14",
        facecolor=fc, edgecolor=border, linewidth=lw, alpha=0.92, zorder=3
    )
    ax.add_patch(box)
    lbl = f"{env_name}" + (f" ({subtitle})" if subtitle else "")
    ax.text(cx, cy + h*0.18, lbl, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0F172A", zorder=4)
    ax.text(cx, cy - h*0.08, f"{tot} int. | {n_chars} pers.", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#1E293B", zorder=4)
    ax.text(cx, cy - h*0.31, f"+:{sc['+']}  0:{sc['0']}  -:{sc['-']}", ha="center", va="center", fontsize=6.8, color="#334155", zorder=4)

def render_lumon_map(ax):
    ax.set_xlim(-0.5, 11.5)
    ax.set_ylim(-0.4, 9.2)
    ax.set_facecolor("#F8FAFC")
    # Zonas de fundo (estilo planta do Piso Severed)
    zones = [
        (0.1, 6.9, 10.8, 2.0, "#EFF6FF", "#93C5FD", "FRONTAL / ACESSO E IMPLANTE"),
        (0.1, 3.8, 4.1, 2.8, "#F0FDF4", "#86EFAC", "ALA MDR & ORIENTAÇÃO"),
        (4.4, 3.8, 3.4, 2.8, "#FEF2F2", "#FCA5A5", "GESTÃO, SEGURANÇA & PUNIÇÃO"),
        (8.0, 3.8, 2.9, 2.8, "#FAF5FF", "#D8B4FE", "WELLNESS & PERPETUIDADE"),
        (0.1, 0.2, 10.8, 3.3, "#FFFBEB", "#FDE68A", "EIXO LABIRÍNTICO E SETORES REMOTOS"),
    ]
    for zx, zy, zw, zh, zfc, zec, ztit in zones:
        ax.add_patch(FancyBboxPatch((zx, zy), zw, zh, boxstyle="round,pad=0.05,rounding_size=0.2",
                                    facecolor=zfc, edgecolor=zec, linewidth=1.2, linestyle="--", alpha=0.6, zorder=1))
        ax.text(zx + 0.18, zy + zh - 0.16, ztit, fontsize=7.2, fontweight="bold", color="#475569", va="top", zorder=2)

    lumon_layout = {
        "LumonExterior": (1.5, 7.75, 2.1, 1.05, "Estac."),
        "PrepRoom":      (4.1, 7.75, 2.0, 1.05, "Cirurgia"),
        "Stairwell":     (6.7, 7.75, 2.0, 1.05, "Escada"),
        "ElevatorLumon": (9.4, 7.75, 2.2, 1.05, "Elevador"),

        "MDR":            (1.6, 5.15, 2.4, 1.65, "Refinamento"),
        "MDRBathroom":    (3.5, 5.65, 1.35, 0.85, ""),
        "ConferenceRoom": (3.5, 4.55, 1.35, 0.85, ""),

        "SurveyRoom":   (5.2, 5.70, 1.5, 0.90, ""),
        "CobelOffice":  (6.9, 5.60, 1.6, 1.15, "Chefia"),
        "BreakRoom":    (5.2, 4.50, 1.5, 0.90, "Punicao"),
        "SecurityRoom": (6.9, 4.50, 1.6, 0.90, "OTC"),

        "WellnessLobby":  (9.45, 5.80, 2.0, 0.80, ""),
        "WellnessRoom":   (9.45, 4.90, 2.0, 0.80, ""),
        "PerpetuityWing": (9.45, 4.00, 2.0, 0.80, ""),

        "LumonCorridors": (5.5, 2.15, 3.6, 1.35, "Eixo Central"),
        "ExportsHall":    (9.45, 2.15, 2.0, 0.95, "Testing Fl."),
        "O&D":            (1.9, 2.05, 2.2, 1.35, "Optics&Design"),
        "PlantRoom":      (1.9, 0.78, 1.9, 0.82, "Botanica"),
        "GoatRoom":       (5.5, 0.78, 2.2, 0.82, "Cabritos"),
    }

    # Conexoes estruturais esquematicas pelos corredores
    conns = [
        ("LumonExterior", "ElevatorLumon"), ("PrepRoom", "ElevatorLumon"), ("Stairwell", "LumonCorridors"),
        ("ElevatorLumon", "LumonCorridors"), ("MDR", "LumonCorridors"), ("MDR", "MDRBathroom"),
        ("MDR", "ConferenceRoom"), ("CobelOffice", "LumonCorridors"), ("SurveyRoom", "LumonCorridors"),
        ("BreakRoom", "LumonCorridors"), ("SecurityRoom", "LumonCorridors"), ("WellnessLobby", "LumonCorridors"),
        ("WellnessLobby", "WellnessRoom"), ("PerpetuityWing", "LumonCorridors"), ("ExportsHall", "LumonCorridors"),
        ("O&D", "LumonCorridors"), ("O&D", "PlantRoom"), ("GoatRoom", "LumonCorridors"),
    ]
    for a, b in conns:
        xa, ya = lumon_layout[a][0], lumon_layout[a][1]
        xb, yb = lumon_layout[b][0], lumon_layout[b][1]
        ax.plot([xa, xb], [ya, yb], color="#94A3B8", lw=1.4, linestyle=":", zorder=2)

    for env_name, (cx, cy, w, h, sub) in lumon_layout.items():
        draw_room_box(ax, cx, cy, w, h, env_name, sub)

    tot_lumon = sum(sum(env_sig_counts[k].values()) for k in lumon_layout)
    ax.set_title(f"A) Mapa Esquemático Dentro da Lumon (19 locais | {tot_lumon} interações = {100*tot_lumon/len(df_rec):.1f}%)", fontsize=11.5, fontweight="bold")
    ax.axis("off")

def render_external_map(ax):
    ax.set_xlim(-0.4, 7.6)
    ax.set_ylim(-0.4, 9.2)
    ax.set_facecolor("#F8FAFC")
    ext_layout = {
        "RickenHouse":   (2.0, 7.6, 2.7, 1.35, "Casa Ricken/Devon"),
        "MarkHouse":     (5.5, 7.6, 2.5, 1.25, "Casa Mark"),
        "EaganGala":     (2.0, 5.7, 2.7, 1.25, "Gala OTC"),
        "PhoneCall":     (5.5, 5.7, 2.5, 1.15, "Ligacoes Remotas"),
        "Street":        (2.0, 3.9, 2.4, 1.10, "Ruas de Kier"),
        "BirthingCabin": (5.5, 3.9, 2.4, 1.10, "Cabana Parto"),
        "Church":        (2.0, 2.3, 2.2, 1.00, "Funeral Petey"),
        "GanzCollege":   (5.5, 2.3, 2.2, 1.00, "Universidade"),
        "Restaurant":    (1.4, 0.8, 1.85, 0.90, "Jantar"),
        "DylanHouse":    (3.8, 0.8, 1.85, 0.90, "OTC #1"),
        "PipsDiner":     (6.1, 1.25, 1.75, 0.72, "Lanchonete"),
        "PeterHideout":  (6.1, 0.35, 1.75, 0.72, "Estufa"),
    }
    for env_name, (cx, cy, w, h, sub) in ext_layout.items():
        draw_room_box(ax, cx, cy, w, h, env_name, sub)
    tot_ext = sum(sum(env_sig_counts[k].values()) for k in ext_layout)
    ax.set_title(f"B) Mapa de Locais Externos e Remotos (12 locais | {tot_ext} interações = {100*tot_ext/len(df_rec):.1f}%)", fontsize=11.5, fontweight="bold")
    ax.axis("off")

# Exporta mapa individual de Dentro da Lumon em alta resolucao
fig_lumon, ax_l = plt.subplots(figsize=(12.2, 8.2))
render_lumon_map(ax_l)
leg_patches = [
    mpatches.Patch(color="#2A9D8F", label="Predomínio Positivo (+)"),
    mpatches.Patch(color="#CBD5E1", label="Equilíbrio / Neutro (0)"),
    mpatches.Patch(color="#E63946", label="Predomínio Conflituoso (-)"),
]
ax_l.legend(handles=leg_patches, loc="lower right", frameon=True, fontsize=9, title="Cor = Saldo Afetivo (+ vs -)")
plt.tight_layout()
fig_lumon.savefig(DOCS_DIR / "mapa_locais_lumon.png", dpi=180, bbox_inches="tight")
plt.close(fig_lumon)

# Exibe e exporta painel completo lado a lado no notebook
fig, axes = plt.subplots(1, 2, figsize=(18.5, 8.6), gridspec_kw={"width_ratios": [1.48, 1.0]})
render_lumon_map(axes[0])
render_external_map(axes[1])
axes[0].legend(handles=leg_patches, loc="lower right", frameon=True, fontsize=8.5, title="Cor = Saldo Afetivo (+ vs -)")
plt.tight_layout()
fig.savefig(DOCS_DIR / "mapa_locais_geral.png", dpi=180, bbox_inches="tight")
plt.show()
print(f"Mapas exportados em: {DOCS_DIR / 'mapa_locais_lumon.png'} e {DOCS_DIR / 'mapa_locais_geral.png'}")
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:**
  1. **`MarkOutie` registra a maior entropia espacial da rede (`H = 3.047 bits`, em `11` ambientes)**, distribuindo seus vínculos de forma relativamente homogênea (`24%` em `RickenHouse`). Já `SethMilchick` (`H = 2.695 bits`, `13` ambientes, `40%` em `MDR`) e `MsCasey` (`H = 2.489 bits`, `7` ambientes) apresentam maior amplitude institucional dentro da Lumon, enquanto `MarkInnie` (`H = 2.475 bits`, `13` ambientes) concentra **`49%`** em `MDR` e `DylanInnie` permanece fortemente confinado (`73%` em `MDR`).
  2. Os mapas de locais demonstram quantitativamente o peso gravitacional do Piso Severed: os **19 ambientes da Lumon concentram `259` de `378` interações (`68,5%`)**, liderados por **`MDR` (`129` interações, `9` personagens)**, **`LumonCorridors` (`33`, `11` personagens)**, **`CobelOffice` (`31`, `8` personagens)** e **`O&D` (`23`, `8` personagens)**. Nota-se o contraste de polaridade no mapa: `CobelOffice` (`+:2, 0:21, -:8`), `BreakRoom` (`-:2, 0:1`), `SurveyRoom` (`-:5`) e `GoatRoom` (`-:2`) concentram o saldo vermelho conflituoso, ao passo que `O&D` (`+:17, 0:4, -:2`), `PlantRoom` (`+:1`) e `RickenHouse` (`+:24, 0:20, -:5`) operam como polos cooperativos.
  3. Três ambientes reúnem todas as **3 esferas ontológicas**: **`MDR`** (`8` personagens, via vídeo de `HelenaEagan`), **`EaganGala`** (`6` personagens) e **`DylanHouse`** (`3` personagens).
- **Hipóteses interpretativas:** O mapa esquemático do Piso Severed revela espacialmente a arquitetura disciplinar da Lumon: o labirinto de `LumonCorridors` funciona como artéria central conectando ilhas funcionais especializadas, com a cooperação concentrada nos departamentos de trabalho (`MDR` e `O&D`) cercados por salas de vigilância e coerção (`CobelOffice`, `BreakRoom`, `SurveyRoom`, `SecurityRoom`, `ExportsHall`).

#### 7. Conclusões
O grafo bipartido e os mapas esquemáticos de locais comprovam que **`68,5%` das interações ocorrem no complexo da Lumon** (com `MDR` absorvendo `129` registros), opondo polos cooperativos (`O&D`, `RickenHouse`) às câmaras de controle negativo (`CobelOffice`, `SurveyRoom`, `BreakRoom`) e alta entropia externa (`MarkOutie = 3.047 bits`).
""")

# -----------------------------------------------------------------------------
# ANALISE 9
# -----------------------------------------------------------------------------
md("""
### Análise 9
#### 1. Título
Redes Egocêntricas Comparadas: As Duas Faces de Mark (`MarkInnie` vs `MarkOutie`) e de Cobel (`HarmonyCobel` vs `MrsSelvig`)

#### 2. Pergunta e Objetivo
**Pergunta:** Quais diferenças estruturais existem entre as redes egocêntricas de raio 1 das personas de um mesmo indivíduo — e quais terceiros servem de vizinhos em comum entre ambas as faces?  
**Objetivo:** Extrair, mensurar (número de *alters*, densidade *alter-alter*, distribuição de sinais `+`/`-`) e visualizar lado a lado as 4 ego-networks principais: `MarkInnie`, `MarkOutie`, `HarmonyCobel` e `MrsSelvig`.

#### 3. Técnica
Construção de subgrafos egocêntricos induzidos (`nx.ego_graph(G_global, v, radius=1)`), cálculo da densidade entre vizinhos sem o vértice ego (`nx.density(alter_subgraph)`), quantificação da polaridade ponderada dirigida ao ego e interseção de conjuntos de vizinhos.

#### 4. Configuração
Recorte direto sobre $G_{\\text{global}}$ (`31` vértices) para os 4 vértices-chave (`MarkInnie`, `MarkOutie`, `HarmonyCobel`, `MrsSelvig`).

#### 5. Resultados
""")

code("""
egos = ["MarkInnie", "MarkOutie", "HarmonyCobel", "MrsSelvig"]
ego_rows = []
ego_neighbors = {}
for e in egos:
    eg = nx.ego_graph(G_global, e, radius=1)
    alters = [n for n in eg.nodes() if n != e]
    ego_neighbors[e] = set(alters)
    alt_graph = eg.subgraph(alters)
    pos_e = sum(G_global[e][a]["pos"] for a in alters)
    neg_e = sum(G_global[e][a]["neg"] for a in alters)
    tot_e = sum(G_global[e][a]["weight"] for a in alters)
    ego_rows.append({
        "Ego": e,
        "Esfera": G_global.nodes[e]["esfera"],
        "Vizinhos (Alters)": len(alters),
        "Densidade entre Alters": round(nx.density(alt_graph), 4),
        "Participacoes totais": tot_e,
        "% Pos (+)": round(100 * pos_e / tot_e, 1),
        "% Neg (-)": round(100 * neg_e / tot_e, 1),
    })

display(pd.DataFrame(ego_rows))

overlap_mark = sorted(ego_neighbors["MarkInnie"] & ego_neighbors["MarkOutie"])
overlap_cobel = sorted(ego_neighbors["HarmonyCobel"] & ego_neighbors["MrsSelvig"])
print(f"Vizinhos comuns (MarkInnie & MarkOutie) [{len(overlap_mark)}]:", overlap_mark)
print(f"Vizinhos comuns (HarmonyCobel & MrsSelvig) [{len(overlap_cobel)}]:", overlap_cobel)

# Visualizacao 9: 4 Ego-networks comparadas lado a lado com layout espacado
fig, axes = plt.subplots(2, 2, figsize=(15.5, 11.5))
axes_flat = axes.flatten()
for ax, ego_name in zip(axes_flat, egos):
    eg = nx.ego_graph(G_global, ego_name, radius=1)
    p_ego = nx.spring_layout(eg, k=1.35, iterations=250, seed=18, weight=None)
    lp_ego = spread_labels(p_ego, {n: n for n in eg.nodes()}, min_dist=0.14, iters=50)
    e_cols = ["#2A9D8F" if d["sign"] > 0 else ("#E63946" if d["sign"] < 0 else "#94A3B8") for _, _, d in eg.edges(data=True)]
    e_w = [1.0 + 0.35 * min(d["weight"], 12) for _, _, d in eg.edges(data=True)]
    n_cols = ["#111827" if n == ego_name else PALETTE_ESFERA[G_global.nodes[n]["esfera"]] for n in eg.nodes()]
    n_sz = [460 if n == ego_name else 210 for n in eg.nodes()]

    nx.draw_networkx_edges(eg, p_ego, ax=ax, edge_color=e_cols, width=e_w, alpha=0.70)
    nx.draw_networkx_nodes(eg, p_ego, ax=ax, node_color=n_cols, node_size=n_sz, edgecolors="white", linewidths=1.2)
    nx.draw_networkx_labels(
        eg, lp_ego, ax=ax, font_size=8.1, font_weight="bold",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.84)
    )
    dens_alt = nx.density(eg.subgraph([n for n in eg if n != ego_name]))
    ax.set_title(f"Rede Egocêntrica: {ego_name} (alters={eg.number_of_nodes()-1}, dens_alters={dens_alt:.2f})")
    ax.axis("off")

plt.tight_layout()
plt.show()
""")

md("""
#### 6. Interpretação
- **Evidências diretas nos dados:**
  1. **`MarkInnie` vs `MarkOutie`:** A rede de `MarkInnie` possui `17` *alters* com **densidade *alter-alter* de `0.2500`** (frente a `14` *alters* e **`0.1648`** de densidade entre *alters* em `MarkOutie`). Em polaridade, `MarkInnie` concentra `48,6%` de trocas operacionais neutras (`0`), `37,0%` `+` e `14,5%` `-`; `MarkOutie` atinge `52,9%` `+`, `31,4%` `0` e `15,7%` `-`. Exatamente **`8` vértices** conectam-se às duas consciências (`SethMilchick`, `DougGraner`, `MrsSelvig` e o núcleo do OTC em `RickenHouse`: `DevonHale`, `RickenHale`, `Patton`, `Danise`, `Rebeck`).
  2. **`HarmonyCobel` vs `MrsSelvig`:** A primeira interage com `7` parceiros internos (incluindo `TheBoard`) e a segunda com `6` civis/OTC, exibindo **assinaturas afetivas espelhadas**: como **`HarmonyCobel`**, registra apenas **`5,7%` `+` contra `40,0%` `-`** (densidade *alter-alter* `0.4762`); como **`MrsSelvig`**, dispara para **`52,2%` `+` contra apenas `4,3%` `-`** (densidade *alter-alter* `0.5333`), compartilhando apenas **`MarkInnie`** como vizinho comum (no deslize *"Ms. Cobel"* em `S01E09`).
- **Hipóteses interpretativas:** Mesmo sem figurantes de passagem, `MarkOutie` mantém menor densidade entre seus contatos (`0.1648` vs `0.2500`) por transitar entre núcleos sociais disjuntos (família, namorada, luto de Petey, resistência), enquanto a inversão drástica de `HarmonyCobel` (`5,7%` `+` / `40,0%` `-`) para `MrsSelvig` (`52,2%` `+` / `4,3%` `-`) quantifica com nitidez matemática a máscara manipuladora da vilã.

#### 7. Conclusões
As redes egocêntricas evidenciam que a severação e o disfarce geram topologias locais radicalmente opostas no mesmo ator físico: `MarkInnie` orbita um núcleo mais coeso (`dens = 0.2500`), `MarkOutie` interliga ilhas esparsas (`dens = 0.1648`), e `Cobel`/`Selvig` inverte em 9× a proporção de conflito (`40,0%` vs `4,3%`) e em 9× a de afeto (`5,7%` vs `52,2%`) ao cruzar a porta de saída da Lumon.
""")

# Bonus: Exportacoes interativas PyVis (Rede Global + Mapa Bipartido de Locais da Lumon)
md("""
### Visualizações Interativas Complementares (Exportação PyVis HTML)
Para apoiar a inspeção exploratória durante a apresentação oral em sala, exportam-se duas visualizações HTML interativas:
1. `docs/rede_interativa_severance.html`: rede global completa (`31` personagens, `84` arestas);
2. `docs/mapa_interativo_locais_lumon.html`: grafo bipartido interativo conectando os **19 locais da Lumon** aos personagens que neles interagem, com peso e saldo afetivo por ambiente.
""")

code("""
try:
    from pyvis.network import Network
    net = Network(height="720px", width="100%", bgcolor="#FFFFFF", font_color="#111827")
    net.barnes_hut(gravity=-8500, central_gravity=0.35, spring_length=135)
    for n, d in G_global.nodes(data=True):
        esf = d["esfera"]
        net.add_node(
            n, label=n, color=PALETTE_ESFERA[esf],
            size=14 + 28 * bet_unw[n],
            title=f"{meta_dict[n]['nome_completo']} ({esf})\\nGrau={deg_dict[n]} | Força={str_dict[n]} | Betweenness={bet_unw[n]:.3f}"
        )
    for u, v, d in G_global.edges(data=True):
        col = "#2A9D8F" if d["sign"] > 0 else ("#E63946" if d["sign"] < 0 else "#94A3B8")
        net.add_edge(
            u, v, value=d["weight"], color=col,
            title=f"{u} <-> {v}\\nPeso={d['weight']} (+:{d['pos']}, 0:{d['neu']}, -:{d['neg']})\\nAmbientes: {', '.join(sorted(d['ambientes']))}"
        )
    out_html = DOCS_DIR / "rede_interativa_severance.html"
    net.write_html(str(out_html))
    print(f"Grafo interativo PyVis exportado com sucesso em: {out_html}")

    # Mapa interativo bipartido dos locais da Lumon
    lumon_envs = {
        "MDR", "LumonCorridors", "CobelOffice", "O&D", "SurveyRoom", "ElevatorLumon",
        "PerpetuityWing", "ConferenceRoom", "SecurityRoom", "WellnessRoom", "BreakRoom",
        "WellnessLobby", "GoatRoom", "PrepRoom", "Stairwell", "MDRBathroom",
        "PlantRoom", "ExportsHall", "LumonExterior"
    }
    net_loc = Network(height="720px", width="100%", bgcolor="#FFFFFF", font_color="#111827")
    net_loc.barnes_hut(gravity=-9000, central_gravity=0.3, spring_length=145)
    added_chars = set()
    for env in sorted(lumon_envs):
        sc = env_sig_counts[env]
        tot_e = sum(sc.values())
        net_loc.add_node(
            f"LOC_{env}", label=f"{env} ({tot_e})", shape="box",
            color=room_color(env), size=16 + 2.2 * math.sqrt(tot_e),
            title=f"Local: {env}\\nInteracoes: {tot_e} (+:{sc['+']}, 0:{sc['0']}, -:{sc['-']})\\nPersonagens: {len(env_char_sets[env])}"
        )
    df_lumon = df_rec[df_rec["ambiente"].isin(lumon_envs)]
    pair_env_w = defaultdict(lambda: [0, 0, 0, 0])
    for r in df_lumon.itertuples(index=False):
        for p in (r.personagem1, r.personagem2):
            d = pair_env_w[(p, r.ambiente)]
            d[0] += 1
            if r.sinal == "+": d[1] += 1
            elif r.sinal == "-": d[2] += 1
            else: d[3] += 1
            if p not in added_chars:
                esf = meta_dict[p]["esfera_ontologica"]
                net_loc.add_node(p, label=p, color=PALETTE_ESFERA[esf], size=14)
                added_chars.add(p)
    for (p, env), (w, pos_c, neg_c, neu_c) in pair_env_w.items():
        col = "#2A9D8F" if pos_c > neg_c else ("#E63946" if neg_c > pos_c else "#94A3B8")
        net_loc.add_edge(p, f"LOC_{env}", value=w, color=col,
                         title=f"{p} em {env}: {w} participacoes (+:{pos_c}, 0:{neu_c}, -:{neg_c})")
    out_loc_html = DOCS_DIR / "mapa_interativo_locais_lumon.html"
    net_loc.write_html(str(out_loc_html))
    print(f"Mapa interativo de locais da Lumon exportado em: {out_loc_html}")
except Exception as exc:
    print(f"Aviso ao gerar exportacao PyVis opcional: {exc}")
""")

# =============================================================================
# SECAO 9: SINTESE DOS RESULTADOS E LIMITACOES
# =============================================================================
md("""
## 9. Síntese dos Resultados e Limitações

### 9.1 Síntese Integrada dos Achados
As nove análises quantitativas sobre a base revisada (`31` personagens, `181` cenas, `378` interações, `31` ambientes) convergem para uma explicação estrutural coerente da 1ª temporada de *Severance*:
1. **A severação isola mundos antes do OTC (com exceção controlada de vídeo):** Ao comparar $G_{\\text{global}}$ com $G_{\\text{unif}}$ (Análise 1), a separação de personas reduz a eficiência de comunicação (`0.5633 -> 0.5353`) e mantém `Mark` e `Cobel/Selvig` a exatos 2 saltos geodésicos, enquanto `HellyR–HelenaEagan` possui distância `1` pela mensagem de vídeo em `S01E01`. Na ablação (Análise 4), remover `Lumon_Gestao` + `HelenaEagan` em $G_{\\text{pre\\_otc}}$ fragmenta imediatamente a rede em dois mundos 100% isolados (`14` Outies vs `9` Innies, queda de `-31,5%` na eficiência).
2. **Controle gerencial, homofilia e comunidades cegas:** A rede combina disassortatividade de grau ($r = -0.3176$) com elevada homofilia de esfera ($r = +0.4549$ vs `+0.1101` em $G_{\\text{unif}}$; Análise 2). `MarkInnie` lidera todas as centralidades globais ($B = 0.2966$, $B_w = 0.6874$, $E = 0.5624$), `MarkOutie` ($B = 0.2731$), `HellyR` ($B = 0.1902$) e `SethMilchick` ($B = 0.1075$) atuam como mediadores estruturais, e `DevonHale` ($B_w = 0.3264$) forma o 2º corredor ponderado central (Análise 3). Sem rótulos prévios, Louvain ($Q = 0.2939$) e Greedy Modularity ($Q = 0.3073$) isolam com **`100%` de pureza** todos os `12` vértices civis externos (`C2`, incluindo `MrsSelvig`), agrupando os `9` `Innie_Lumon` em `C1` e `HarmonyCobel` na gestão (`C3`; Análise 5).
3. **Polaridade, Heider, mapa da Lumon e o colapso do episódio 9:** A maior taxa de hostilidade concentra-se na interface `Innie ↔ Gestão` (`37,3%` `-` contra `4,5%` `+`) e na própria cúpula `Gestão ↔ Gestão` (`4,3%` `+`, `21,7%` `-`), com `70,5%` de tríades balanceadas (Análise 6). Temporalmente (Análise 7), a temporada sustenta apenas `1` ponte `Innie–Outie` até E05 (o vídeo de Helena), sobe para `2` em E06 e salta para **`10` pontes diretas em `S01E09`** (+14 novas díades após a calmaria de `S01E08` com `2,6%` `-`), tornando o grafo **impossível de desconectar mesmo sem gestão e sem `HelenaEagan`** (Análise 4). Espacialmente (Análise 8), os mapas de locais revelam que **`68,5%` das interações (`259/378`) ocorrem na Lumon** (`MDR = 129`, `LumonCorridors = 33`, `CobelOffice = 31`, `O&D = 23`), enquanto a análise egocêntrica (Análise 9) capta a inversão dramática de Cobel/Selvig (`40,0%` vs `4,3%` `-`).

### 9.2 Limitações Metodológicas e Escopo Futuro
- **Recorte de temporada:** O estudo restringe-se à 1ª temporada (`S01E01`–`S01E09`); a 2ª temporada altera profundamente as pontes inter-esferas (ex.: novas interações de *Outies* como `IrvingOutie` e `BurtOutie`).
- **Arestas não direcionadas:** Embora a ordenação alfabética garanta consistência geométrica, a ausência de direção oculta a assimetria hierárquica entre ordens unilaterais (`Cobel -> MarkInnie`, vídeo `Helena -> HellyR`) e diálogos horizontais (`Burt <-> Irving`).
- **Exclusões documentadas:** Aparições mudas (`BurtOutie` em E09, `IrvingOutie` com seu cão em E08), `DylanOutie` sem diálogo substancial pós-OTC #1 em E06 e 13 figurantes incidentais ficaram fora da base canônica por critério metodológico explícito (mantendo-se o registro estendido anterior em `data/processed/interacoes_severance_old.txt`).
- **Ambiguidade de `GabbyArteta`:** Mantida sob um único identificador por ausência de evidência formal explícita da troca de chip em tela durante S01E05, ainda que seu comportamento em S01E06 indique forte descontinuidade de memória pós-parto.
""")

# =============================================================================
# SECAO 10: REFERENCIAS BIBLIOGRAFICAS
# =============================================================================
md("""
## 10. Referências Bibliográficas

- **AGARWAL, A. et al.** Social Network Analysis of Alice in Wonderland. In: *Proceedings of the NAACL-HLT Workshop on Computational Linguistics for Literature*, p. 88–96, 2012.
- **AGARWAL, A. et al.** Frame Semantic Tree Kernels for Social Network Extraction from Text. In: *Proceedings of EACL*, 2014.
- **BLONDEL, V. D. et al.** Fast unfolding of communities in large networks. *Journal of Statistical Mechanics: Theory and Experiment*, P10008, 2008.
- **CARTWRIGHT, D.; HARARY, F.** Structural balance: a generalization of Heider's theory. *Psychological Review*, v. 63, n. 5, p. 277–293, 1956.
- **ERICKSON, D. (Criador).** *Severance* [Série audiovisual – 1ª Temporada completa, S01E01–S01E09]. Apple TV+, Red Hour Productions / Fifth Season, 2022.
- **LABATUT, V.; BOST, X.** Extraction and Analysis of Fictional Character Networks: A Survey. *ACM Computing Surveys*, v. 52, n. 5, art. 89, p. 1–40, 2019.
- **MCGOWAN, L. D.** `mdr`: Data from the Television Show *Severance* (R package, transcripts, episodes, elevator dings and badges). GitHub, 2025.
- **NEWMAN, M. E. J.** Mixing patterns in networks. *Physical Review E*, v. 67, n. 2, 026126, 2003.
- **NEWMAN, M. E. J.** Modularity and community structure in networks. *PNAS*, v. 103, n. 23, p. 8577–8582, 2006.
""")

nb["cells"] = cells
nbf.write(nb, NB_PATH)
print(f"Notebook gerado em {NB_PATH} ({len(cells)} celulas).")
