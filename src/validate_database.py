"""
Validador independente da base de dados de interacoes de Severance (S01E01-S01E09).

Valida a base canonica de entrega (`interacoes_severance.txt` e copia espelho em
`data/processed/interacoes_severance.txt`) contra `data/processed/dicionario_personagens.csv`:
1. Integridade sintatica de 100% dos registros (4 campos, espaco simples, ASCII alfanumerico).
2. Ordenacao alfabetica estrita (personagem1 < personagem2) e ausencia de auto-lacos.
3. Cobertura completa dos episodios S01E01..S01E09 e rastreabilidade por comentarios '#'.
4. Ausencia de nos coletivos/ambiguos/figurantes excluidos e aderencia total ao dicionario CSV.
5. Paridade exata entre copia na raiz e copia em data/processed/.
"""

from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PROC_TXT = ROOT / "data" / "processed" / "interacoes_severance.txt"
ROOT_TXT = ROOT / "interacoes_severance.txt"
DICT_CSV = ROOT / "data" / "processed" / "dicionario_personagens.csv"

ID_RE = re.compile(r"^[A-Za-z0-9]+$")
ENV_RE = re.compile(r"^[A-Za-z0-9&]+$")
META_RE = re.compile(r"^#\s+(S01E\d{2})\s+\|\s+(\d{2}:\d{2}:\d{2}\s+-\s+\d{2}:\d{2}:\d{2})(?:\s+\|\s+(.+))?$")
FORBIDDEN_COLLECTIVE = {"Refiners", "ODDesigners", "Cop", "Bystander", "Television", "MusicCue"}


def validate() -> None:
    assert PROC_TXT.exists(), f"Arquivo ausente: {PROC_TXT}"
    assert ROOT_TXT.exists(), f"Arquivo ausente: {ROOT_TXT}"
    assert DICT_CSV.exists(), f"Arquivo ausente: {DICT_CSV}"

    h_proc = hashlib.sha256(PROC_TXT.read_bytes()).hexdigest()
    h_root = hashlib.sha256(ROOT_TXT.read_bytes()).hexdigest()
    assert h_proc == h_root, "Divergencia entre copia raiz e copia data/processed/"

    with open(DICT_CSV, "r", encoding="utf-8") as f:
        dict_rows = list(csv.DictReader(f))
    dict_ids = {r["personagem_id"] for r in dict_rows}
    assert len(dict_ids) == len(dict_rows), "IDs duplicados no dicionario CSV!"

    lines = PROC_TXT.read_text(encoding="utf-8").splitlines()
    current_ep = None
    current_meta = None
    errors: list[str] = []

    ep_counts: Counter[str] = Counter()
    sig_counts: Counter[str] = Counter()
    env_counts: Counter[str] = Counter()
    node_degrees_events: Counter[str] = Counter()
    unique_edges: set[tuple[str, str]] = set()
    scenes_per_ep: defaultdict[str, int] = defaultdict(int)
    seen_nodes: set[str] = set()

    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = META_RE.match(line)
            if m:
                current_ep = m.group(1)
                current_meta = m.group(2)
                scenes_per_ep[current_ep] += 1
            else:
                errors.append(f"Linha {lineno}: comentario fora do padrao minimo de localizacao: {raw!r}")
            continue

        if raw != line or "  " in line or "\t" in line:
            errors.append(f"Linha {lineno}: espacamento irregular: {raw!r}")

        parts = line.split(" ")
        if len(parts) != 4:
            errors.append(f"Linha {lineno}: esperado 4 campos, obtido {len(parts)}: {line!r}")
            continue

        p1, p2, sig, env = parts
        for tok in (p1, p2):
            if not ID_RE.match(tok):
                errors.append(f"Linha {lineno}: personagem nao ASCII alfanumerico: {tok!r}")
        if not ENV_RE.match(env):
            errors.append(f"Linha {lineno}: ambiente fora do padrao: {env!r}")
        if p1 in FORBIDDEN_COLLECTIVE or p2 in FORBIDDEN_COLLECTIVE:
            errors.append(f"Linha {lineno}: no coletivo/proibido detectado ({p1}, {p2})")
        if p1 == p2:
            errors.append(f"Linha {lineno}: auto-laco detectado ({p1})")
        if p1 >= p2:
            errors.append(f"Linha {lineno}: par fora de ordem alfabetica estrita ({p1} >= {p2})")
        if sig not in {"+", "-", "0"}:
            errors.append(f"Linha {lineno}: sinal invalido {sig!r}")
        if p1 not in dict_ids or p2 not in dict_ids:
            errors.append(f"Linha {lineno}: personagem ausente do dicionario ({p1}, {p2})")
        if current_ep is None or current_meta is None:
            errors.append(f"Linha {lineno}: registro sem metadado '# S01EXX | ...' precedente")

        ep_counts[current_ep or "UNK"] += 1
        sig_counts[sig] += 1
        env_counts[env] += 1
        node_degrees_events[p1] += 1
        node_degrees_events[p2] += 1
        seen_nodes.update((p1, p2))
        unique_edges.add((p1, p2))

    if errors:
        for e in errors[:20]:
            print("ERRO:", e, file=sys.stderr)
        sys.exit(1)

    expected_eps = [f"S01E{i:02d}" for i in range(1, 10)]
    missing_eps = [e for e in expected_eps if ep_counts[e] == 0]
    assert not missing_eps, f"Episodios sem registros: {missing_eps}"
    assert seen_nodes == dict_ids, f"Diferenca dicionario vs base: {dict_ids ^ seen_nodes}"

    print("=== VALIDACAO CONCLUIDA COM ZERO ERROS ===")
    print(f"SHA-256 verificado (ambos arquivos): {h_proc}")
    print(f"Total de registros (eventos diadicos): {sum(ep_counts.values())}")
    print(f"Arestas unicas nao direcionadas     : {len(unique_edges)}")
    print(f"Vertices unicos (= dicionario)      : {len(seen_nodes)}")
    print(f"Ambientes unicos                    : {len(env_counts)}")
    print("\nDistribuicao de sinais:", dict(sig_counts))
    print("\nPor episodio (cenas / registros):")
    for ep in expected_eps:
        print(f"  {ep}: {scenes_per_ep[ep]:2d} cenas | {ep_counts[ep]:2d} registros")
    print("\nTop 12 personagens por participacoes:")
    for n, c in node_degrees_events.most_common(12):
        print(f"  {n:18s}: {c:3d}")
    print("\nTodos os ambientes:")
    for env, c in env_counts.most_common():
        print(f"  {env:18s}: {c:3d}")


if __name__ == "__main__":
    validate()
