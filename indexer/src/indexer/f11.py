"""F11: melhoria da correção do agente (`eval/f11-medida-melhoria.md`, fixada antes de mexer no código).

    uv run python -m indexer.f11 sortear      # sorteia as páginas do conjunto cego (semente 11):
                                              # eval/f11-sorteio.json
    uv run python -m indexer.f11 pagina 137   # o texto e as tabelas (Markdown) de uma página
    uv run python -m indexer.f11 pular 1 257 --motivo "..."  # a atribuição 1 troca a página 257 pela
                                              # próxima da reserva; a 257 vai para o fim da fila
    uv run python -m indexer.f11 amostra      # as 20 perguntas sorteadas (semente 11) para a revisão do dono

As regras do sorteio são as da F10.4 (`indexer.f105`), com a semente 11, as cotas de 100 perguntas e o
universo sem as páginas de gabarito de nenhum conjunto anterior, inclusive `golden_f105.csv`.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

from indexer import f105

SEMENTE = 11
COTAS = {
    "factual_textual": 25,
    "numerica": 25,
    "agregacao_filtro": 17,
    "tematica_global": 17,
    "multi_hop": 8,
    "fora_do_escopo": 8,
}
CONJUNTOS_EXISTENTES = [*f105.CONJUNTOS_EXISTENTES, "golden_f105"]
TAMANHO_AMOSTRA = 20


def _sorteio(raiz: Path) -> Path:
    return raiz / "eval" / "f11-sorteio.json"


def _paginas_de(raiz: Path, nome: str) -> set[int]:
    usadas: set[int] = set()
    with (raiz / "eval" / f"{nome}.csv").open(encoding="utf-8-sig", newline="") as f:
        for linha in csv.DictReader(f):
            for p in (linha.get("paginas") or "").split("|"):
                if p.strip().isdigit():
                    usadas.add(int(p))
    return usadas


def universo(raiz: Path) -> tuple[list[int], dict[str, int]]:
    base, contagem = f105.universo(raiz)
    da_bateria = _paginas_de(raiz, "golden_f105")
    final = [p for p in base if p not in da_bateria]
    return final, {
        "candidatas": contagem["candidatas"],
        "usadas_excluidas": contagem["usadas_excluidas"] + len(da_bateria & set(base)),
        "universo": len(final),
    }


def sortear(raiz: Path) -> dict:
    paginas, contagem = universo(raiz)
    rnd = random.Random(SEMENTE)
    fila = paginas[:]
    rnd.shuffle(fila)
    categorias = [c for c, n in COTAS.items() if c != "fora_do_escopo" for _ in range(n)]
    rnd.shuffle(categorias)
    atribuicoes = []
    i = 0
    for n, categoria in enumerate(categorias, start=1):
        k = 2 if categoria == "multi_hop" else 1
        atribuicoes.append({"n": n, "categoria": categoria, "paginas": fila[i : i + k]})
        i += k
    return {
        "semente": SEMENTE,
        "cotas": COTAS,
        "regra_minima": f">= {f105.MIN_CARACTERES} caracteres de texto ou ao menos uma tabela",
        "conjuntos_excluidos": CONJUNTOS_EXISTENTES,
        **contagem,
        "atribuicoes": atribuicoes,
        "reserva": fila[i:],
        "pulos": [],
    }


def pular(raiz: Path, n: int, pagina_pulada: int, motivo: str) -> dict:
    destino = _sorteio(raiz)
    r = json.loads(destino.read_text(encoding="utf-8"))
    a = next(x for x in r["atribuicoes"] if x["n"] == n)
    if pagina_pulada not in a["paginas"]:
        raise SystemExit(f"A atribuição {n} não tem a página {pagina_pulada}: {a['paginas']}")
    if not r["reserva"]:
        raise SystemExit("A reserva acabou: registre na medida antes de seguir.")
    nova = r["reserva"].pop(0)
    a["paginas"][a["paginas"].index(pagina_pulada)] = nova
    r["reserva"].append(pagina_pulada)
    pulo = {"n": n, "categoria": a["categoria"], "pulada": pagina_pulada, "nova": nova, "motivo": motivo}
    r["pulos"].append(pulo)
    destino.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return pulo


def amostra(raiz: Path) -> list[str]:
    with (raiz / "eval" / "golden_f11.csv").open(encoding="utf-8-sig", newline="") as f:
        ids = [linha["id"] for linha in csv.DictReader(f)]
    return sorted(random.Random(SEMENTE).sample(ids, TAMANHO_AMOSTRA))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["sortear", "pagina", "pular", "amostra"])
    ap.add_argument("numeros", nargs="*", type=int)
    ap.add_argument("--motivo", default="")
    ap.add_argument("--raiz", type=Path, default=Path(".."))
    a = ap.parse_args()
    if a.comando == "sortear":
        destino = _sorteio(a.raiz)
        if destino.exists():
            raise SystemExit(f"{destino} já existe: o sorteio é feito uma vez só.")
        r = sortear(a.raiz)
        destino.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({k: r[k] for k in ("candidatas", "usadas_excluidas", "universo")}), "->", destino)
    elif a.comando == "pular":
        print(json.dumps(pular(a.raiz, a.numeros[0], a.numeros[1], a.motivo), ensure_ascii=False))
    elif a.comando == "amostra":
        print(" ".join(amostra(a.raiz)))
    else:
        for n in a.numeros:
            print(f105.pagina(a.raiz, n))


if __name__ == "__main__":
    main()
