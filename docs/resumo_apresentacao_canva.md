# Cola Rápida para Apresentação (Canva — 9 Slides · ~10 min)

> **Dica geral:** Fale em tom direto, explicando o que o número significa na história (sem travar lendo fórmulas). Os números abaixo já estão alinhados com a base revisada (`interacoes_severance.txt`: `31` personagens, `181` cenas, `378` registros, `84` arestas únicas, `31` ambientes) e com o notebook simplificado.

---

## Slide 1 — Capa e Problema Central *(~45s)*
- **O que falar:**
  - Apresentar o tema: análise de redes da **1ª temporada completa de *Severance*** (`S01E01–S01E09`) em Python + NetworkX.
  - Explicar a premissa para quem não assistiu: os funcionários fazem uma cirurgia que separa a memória do trabalho (**Innie**) da memória pessoal (**Outie**).
  - **Pergunta central:** *Essa barreira mental consegue manter os dois mundos separados na rede de interações?*
  - **Originalidade:** não é só contagem de falas — modelamos personas separadas, sinais (`+`, `0`, `-`), remoção da gestão e mapas dos locais da Lumon.

---

## Slide 2 — Coleta, Validação e Esquema *(~1m10s)*
- **O que falar:**
  - Cruzamos transcrições (`mdr`) + legendas `.srt` + **revisão manual assistindo aos 9 episódios** (`181` cenas, `378` interações, `31` personagens, `31` ambientes, **0 erros na validação**).
  - Formato simples do `.txt`: `personagem1 personagem2 sinal ambiente`, com `# S01EXX | timestamp` para conferência.
  - **3 cuidados principais:**
    1. Separar personas sem memória em comum (`MarkInnie`/`MarkOutie`, `HellyR`/`HelenaEagan`, `HarmonyCobel`/`MrsSelvig`).
    2. Remover **13 figurantes sem relevância na história** (garçom, porteiro, recepcionista) para não distorcer a rede, mantendo nós relevantes (`TheBoard` em E03, `DylansSon`, `JameEagan`, `GoatWrangler`).
    3. Ordem alfabética (aresta não direcionada) e sinal explícito (`+` `36,2%`, `0` `45,5%`, `-` `18,3%`).

---

## Slide 3 — Modelagem e Visão Geral (`Análise 1`) *(~1m00s)*
- **O que falar:**
  - Comparamos 3 redes: **`G_global`** (`31` nós, `84` arestas — personas separadas), **`G_unif`** (`28` nós, `72` arestas — juntando mesmo corpo) e **`G_pre_otc`** (`29` nós, `69` arestas — antes do episódio 9).
  - Separar Innie e Outie aumenta o caminho médio (`2.00 → 2.18` passos) e reduz a eficiência de circulação (`0.5633 → 0.5353`, `-5,0%`).
  - **Detalhe da revisão:** `MarkInnie–MarkOutie` e `Cobel–Selvig` ficam a **2 passos** (precisam de intermediário), enquanto `HellyR–HelenaEagan` têm distância **1** por causa do vídeo de consentimento no episódio 1.

---

## Slide 4 — Conexões e Contatos por Grupo (`Análise 2`) *(~1m00s)*
- **O que falar:**
  - Diferença entre **grau `k`** (quantas pessoas diferentes conhece) e **força `s`** (total de interações):
    - **`MarkInnie`** lidera nos dois (`k = 17`, `s = 138`).
    - **`HellyR`** (`k = 14`, `s = 95`) e **`MarkOutie`** (`k = 14`, `s = 51`) conhecem o mesmo nº de pessoas, mas fora da empresa os encontros são mais pontuais.
    - **`DylanInnie` e `IrvingInnie`** têm poucos parceiros (`k = 8`), mas quase **10 interações por colega** (`s = 79`, `9.88/par`), provando o confinamento repetitivo na MDR.
  - Na matriz de contatos, **`37,3%`** das trocas ficam presas entre Innies e só **`5,2%`** cruzam direto entre Innie e Outie.

---

## Slide 5 — Centralidades e Pontes (`Análise 3`) *(~1m00s)*
- **O que falar:**
  - **`MarkInnie`** lidera todas as centralidades (`Betweenness = 0.297`, `Closeness = 0.652`, `Eigenvector = 0.562`).
  - Na **Betweenness simples** (quem faz ponte entre grupos), destacam-se `MarkInnie` (`0.297`), `MarkOutie` (`0.273`), `HellyR` (`0.190`) e `SethMilchick` (`0.108`).
  - Quando usamos **Betweenness ponderada** (dando peso para vínculos fortes e repetidos), **`DevonHale` salta do 7º para o 2º lugar (`0.326`)** — provando que o laço irmão-irmã é a principal ponte real com o mundo externo no final.
  - No núcleo interno (**Eigenvector**), os **4 de MDR** dominam o topo.

---

## Slide 6 — Remoção da Gestão e Efeito do OTC (`Análise 4`) *(~1m15s)*
- **O que falar (ponto alto!):**
  - *Pergunta para a turma:* se apagarmos os chefes da Lumon (`Lumon_Gestao`), os Innies ficam isolados dos Outies?
  - **Antes do episódio 9 (`Pre-OTC`):** removendo a Gestão, só sobra o fio do vídeo de `HelenaEagan`; removendo Gestão + `HelenaEagan`, **a rede se parte em 2 ilhas 100% isoladas** (`14 Outies` vs. `9 Innies`) e a eficiência cai **`-31,5%`** (`0.489 → 0.335`).
  - **Temporada completa (`E01–E09`):** fazendo a **mesma remoção**, a rede **não quebra** (`1` bloco único de `24` nós, eficiência `0.539`). As conexões abertas pelo OTC no episódio 9 uniram os dois mundos para sempre.

---

## Slide 7 — Comunidades Louvain e Sinais `+ / 0 / -` (`Análises 5 e 6`) *(~1m10s)*
- **O que falar:**
  - **Louvain (`Q = 0.2939`, 3 comunidades):** sem saber os rótulos, o algoritmo separa um bloco civil **100% puro (`C2`, `12` Outies, incluindo `MrsSelvig`)**, junta os `9` Innies + contatos do OTC/Gala em `C1` (`14`) e isola a chefia (`HarmonyCobel`, `Milchick`, `Graner`, `TheBoard`) + `Helena` em `C3` (`5`). Ou seja, separa `Cobel` de `Selvig` automaticamente!
  - **Sinais (`+`, `0`, `-`):** o conflito concentra-se em **`Innie ↔ Gestão` (`37,3%` negativo vs. `4,5%` positivo)** e dentro da própria **`Gestão` (`21,7%` negativo vs. `4,3%` positivo)**, enquanto Innies (`45,5%` `+`) e Outies (`53,8%` `+`) cooperam entre si.

---

## Slide 8 — Evolução por Episódio e Mapa da Lumon (`Análises 7 e 8`) *(~1m20s)*
- **O que falar:**
  - **Evolução (`E01 → E09`):** de `E01` a `E05` há só **`1`** conexão `Innie–Outie` (vídeo de Helena); em `E06` sobe para **`2`**; em `E08` há uma falsa calmaria (`68,4%` `+` e só `2,6%` `-`); e em **`E09` explode para `10` conexões diretas** (`+14` arestas novas num episódio).
  - **Mapa de Locais:** **`68,5%` das interações (`259/378`) acontecem nos 19 locais da Lumon** — liderados por **`MDR` (`129`)**, **`LumonCorridors` (`33`)**, **`CobelOffice` (`31`)** e **`O&D` (`23`)**. Fora dela, `RickenHouse` (`49`) e `EaganGala` (`16`) dominam.
  - Locais positivos (`O&D` com `17+`, `RickenHouse` com `23+`) contrastam com zonas de conflito (`CobelOffice` `10-`, `SurveyRoom` `3-`, `BreakRoom` `2-`).

---

## Slide 9 — Limitações, Conclusão e Demo ao Vivo *(~55s)*
- **O que falar:**
  - **Limitações:** recorte só na 1ª temporada; grafo não direcionado (não mostra quem manda em quem); exclusão de 13 figurantes incidentais e aparições mudas (`IrvingOutie`/`BurtOutie`).
  - **Conclusão:** a severação de fato separa o grafo antes do episódio 9, mas mediadores (`DevonHale`, `SethMilchick`) e o protocolo OTC colapsam a barreira de forma irreversível.
  - **Demo rápida (20s):** abrir no navegador `docs/rede_interativa_severance.html` (zoom na MDR e pontes do OTC) e `docs/mapa_severed_floor_2a.html` (planta do Piso Severed `-2A` com os números por sala).
