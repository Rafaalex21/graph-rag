"""Conferência mecânica da F11.3 (régua pré-registrada em eval/f11-medida-melhoria.md, seção "F11.3").

Para cada pergunta: o trecho do gabarito (`evidencia`, partes separadas por `&&`) chega ao texto que o redator leu
(`contexto` do respostas.jsonl)? Cada parte é lida como expressão regular, sem caixa, com espaço flexível, no texto das
evidências juntas e sem a marcação de tabela (`|` e `---`). Mostra também a leitura da medida (as 40 primeiras letras,
com a marcação de tabela).

    python -X utf8 eval/conferir_trecho.py --respostas data/avaliacao/f11d1-a6/respostas.jsonl --golden eval/f11d1-recorte.csv
"""
import argparse
import csv
import json
import re


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip().lower()


def sem_tabela(t: str) -> str:
    return norm(re.sub(r"\|?\s*-{3,}\s*", " ", t).replace("|", " "))


def partes(evidencia: str) -> list[str]:
    return [p.strip() for p in evidencia.split("&&") if p.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--respostas", required=True)
    ap.add_argument("--golden", required=True)
    ap.add_argument("--ids", default="", help="só estes ids, separados por espaço ou vírgula")
    a = ap.parse_args()
    g = {x["id"]: x for x in csv.DictReader(open(a.golden, encoding="utf-8-sig"))}
    ids = set(re.split(r"[ ,]+", a.ids.strip())) if a.ids.strip() else set(g)
    regua = medida = total = 0
    for linha in open(a.respostas, encoding="utf-8"):
        r = json.loads(linha)
        if r["id"] not in ids or r["id"] not in g:
            continue
        total += 1
        textos = [c["texto"] for c in r.get("contexto") or []]
        junto = " ".join(sem_tabela(t) for t in textos)
        junto_cru = " ".join(norm(t) for t in textos)
        ps = partes(g[r["id"]]["evidencia"])
        vis = [bool(re.search(re.sub(r" +", lambda m: r"\s+", p), junto, re.I)) for p in ps]
        vis40 = [norm(p.replace("\\", ""))[:40] in junto_cru for p in ps]
        regua += all(vis)
        medida += all(vis40)
        print(f"{r['id']}  régua {'sim' if all(vis) else 'não'} {vis}  | 40 letras {'sim' if all(vis40) else 'não'}  | {sum(map(len, textos))} caracteres")
    print(f"\ntrecho chega ao redator: {regua}/{total} pela régua; {medida}/{total} pela leitura das 40 letras")


if __name__ == "__main__":
    main()
