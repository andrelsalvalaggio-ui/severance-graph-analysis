"""
Gera a base enxuta para entrega da disciplina 45RPE (UDESC) mantendo intacta a base
completa original (`interacoes_severance.txt`).

Regras aplicadas nesta versao de entrega:
- Formato cru aderente as Secoes 4.3 e 4.6: sem cabecalho longo, sem divisores e sem
  descricoes verbosas; apenas localizador minimo `# S01EXX | HH:MM:SS - HH:MM:SS` acima
  de cada cena seguido dos registros `<personagem1> <personagem2> <sinal> <ambiente>`.
- Remocao de 13 figurantes/personagens irrelevantes na narrativa principal (1-2 aparicoes
  sem impacto estrutural na historia) e de micro-saudacao unilateral de elevador (S01E02).
- Atualizacao sincronizada de `data/processed/dicionario_personagens.csv` (31 vertices)
  preservando o dicionario integral em `data/processed/dicionario_personagens_completo.csv`.
"""

from pathlib import Path
import csv
import hashlib
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_database as bd

ROOT = Path(__file__).resolve().parents[1]
DICT_FULL = ROOT / "data" / "processed" / "dicionario_personagens_completo.csv"
DICT_DELIV = ROOT / "data" / "processed" / "dicionario_personagens.csv"
OUT_PROCESSED = ROOT / "data" / "processed" / "interacoes_severance_entrega.txt"
OUT_ROOT = ROOT / "interacoes_severance_entrega.txt"

REMOVED_EXTRAS = {
    "Bartender",
    "CheckoutGirl",
    "Florence",
    "GuyAtVenue",
    "ManOnSidewalk",
    "Valet",
    "Waiter",
    "Balf",
    "DrLawrence",
    "WMCActivist1",
    "WMCActivist2",
    "EventCoordinator",
    "Judd",
}

VALID_SIGNALS = {"+", "-", "0"}
ID_REGEX = re.compile(r"^[A-Za-z0-9]+$")


def main() -> None:
    assert DICT_FULL.exists(), f"Dicionario completo ausente: {DICT_FULL}"

    lines: list[str] = []
    record_count = 0
    scene_count = 0
    used_ids: set[str] = set()
    used_envs: set[str] = set()
    ep_first: dict[str, str] = {}
    ep_last: dict[str, str] = {}

    current_ep = None
    for ep, timerange, _desc, edges in bd.SCENES:
        # Remove micro-saudacao unilateral de elevador em S01E02
        if ep == "S01E02" and timerange == "00:05:24 - 00:05:24":
            continue

        kept_edges = [
            e for e in edges
            if e[0] not in REMOVED_EXTRAS and e[1] not in REMOVED_EXTRAS
        ]
        if not kept_edges:
            continue

        # Corrige intervalo e ambiente do telefonema das lixeiras em S01E01
        if ep == "S01E01" and timerange == "00:36:52 - 00:36:52":
            timerange = "00:36:52 - 00:37:10"
            kept_edges = [(a, b, sig, "PhoneCall") for a, b, sig, _ in kept_edges]

        if current_ep is not None and ep != current_ep:
            lines.append("")
        current_ep = ep

        lines.append(f"# {ep} | {timerange}")
        scene_count += 1
        seen_in_scene: set[tuple[str, str, str, str]] = set()

        for a, b, sig, env in kept_edges:
            assert a != b, f"Self-loop detectado em {ep} {timerange}: {a}"
            assert sig in VALID_SIGNALS, f"Sinal invalido '{sig}' em {ep} {timerange}"
            assert ID_REGEX.match(a) and ID_REGEX.match(b), f"ID fora do padrao: {a}, {b}"
            assert ID_REGEX.match(env), f"Ambiente fora do padrao: {env}"

            p1, p2 = sorted((a, b))
            rec = (p1, p2, sig, env)
            assert rec not in seen_in_scene, f"Duplicata na cena {ep} {timerange}: {rec}"
            seen_in_scene.add(rec)

            lines.append(f"{p1} {p2} {sig} {env}")
            record_count += 1
            used_ids.update((p1, p2))
            used_envs.add(env)
            for p in (p1, p2):
                if p not in ep_first:
                    ep_first[p] = ep
                ep_last[p] = ep

    content = "\n".join(lines).rstrip() + "\n"
    OUT_PROCESSED.write_text(content, encoding="utf-8")
    OUT_ROOT.write_text(content, encoding="utf-8")

    # Atualiza dicionario de entrega com exatamente os 31 personagens presentes na base enxuta
    with open(DICT_FULL, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        assert fieldnames is not None
        filtered_rows = []
        for row in reader:
            pid = row["personagem_id"]
            if pid in REMOVED_EXTRAS:
                continue
            assert pid in used_ids, f"Personagem {pid} sem registros apos filtragem!"
            row["primeiro_ep_interacao"] = ep_first[pid]
            row["ultimo_ep_interacao"] = ep_last[pid]
            if pid == "Elizabeth":
                row["observacoes"] = "Integrante de Optics and Design que dialoga com a equipe de MDR em S01E05-S01E06."
            filtered_rows.append(row)

    dict_ids = {r["personagem_id"] for r in filtered_rows}
    assert dict_ids == used_ids, f"Divergencia dicionario vs base enxuta: {dict_ids ^ used_ids}"

    with open(DICT_DELIV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(filtered_rows)

    h1 = hashlib.sha256(OUT_PROCESSED.read_bytes()).hexdigest()
    h2 = hashlib.sha256(OUT_ROOT.read_bytes()).hexdigest()
    assert h1 == h2

    print("Base enxuta de entrega gerada com sucesso!")
    print(f"  Arquivo raiz      : {OUT_ROOT.name}")
    print(f"  Registros totais  : {record_count}")
    print(f"  Cenas registradas : {scene_count}")
    print(f"  Vertices unicos   : {len(used_ids)}")
    print(f"  Ambientes unicos  : {len(used_envs)}")
    print(f"  SHA-256 identico  : {h1[:16]}...")


if __name__ == "__main__":
    main()
