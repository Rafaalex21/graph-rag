"""F11: melhoria da correção do agente (`eval/f11-medida-melhoria.md`, fixada antes de mexer no código).

    uv run python -m indexer.f11 sortear      # sorteia as páginas do conjunto cego (semente 11):
                                              # eval/f11-sorteio.json
    uv run python -m indexer.f11 pagina 137   # o texto e as tabelas (Markdown) de uma página
    uv run python -m indexer.f11 pular 1 257 --motivo "..."  # a atribuição 1 troca a página 257 pela
                                              # próxima da reserva; a 257 vai para o fim da fila
    uv run python -m indexer.f11 amostra      # as 20 perguntas sorteadas (semente 11) para a revisão do dono
    uv run python -m indexer.f11 relatorio    # F11.8: eval/resultados/f11-melhoria.md (as 5 execuções)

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


# Aceite da F11.8 (`eval/f11-medida-melhoria.md`, "A medida final"), fixado antes de rodar.
GANHO_MINIMO = 0.05
RECUSAS_MINIMAS = 7
TOLERANCIA_V1 = 0.05
V1_CORRECAO = {"as 60": 0.87, "as 24": 0.77}  # A6 congelado na v1: f94r3-a6 e f94r3n-a6
LATENCIA_MAXIMA = 1.5
META = 0.75


def _ids(raiz: Path, golden: str) -> tuple[list[str], dict[str, str], str]:
    import hashlib

    caminho = raiz / "eval" / golden
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        casos = list(csv.DictReader(f))
    return (
        [c["id"] for c in casos],
        {c["id"]: c["categoria"] for c in casos},
        hashlib.sha256(caminho.read_bytes()).hexdigest(),
    )


def relatorio(
    raiz: Path,
    base: str = "f11-a6-base",
    nova: str = "f11-a6",
    a3: str = "f11-a3",
    a6_60: str = "f11-a6-60",
    a6_24: str = "f11-a6-24",
    saida: str = "f11-melhoria.md",
) -> tuple[str, bool]:
    """Monta `eval/resultados/<saida>` com as execuções já julgadas, sem LLM.

    Devolve o caminho e se o aceite valeu."""
    ids, cat, sha = _ids(raiz, "golden_f11.csv")
    d = {
        "A6 v1.1": f105._carregar_degrau(raiz, nova, ids),
        "A6 v1.0.1": f105._carregar_degrau(raiz, base, ids),
        "A3 v1.0.1": f105._carregar_degrau(raiz, a3, ids),
    }
    ids60, _, sha60 = _ids(raiz, "golden.csv")
    ids24, _, sha24 = _ids(raiz, "golden_novas.csv")
    v1 = {
        "as 60": f105._carregar_degrau(raiz, a6_60, ids60),
        "as 24": f105._carregar_degrau(raiz, a6_24, ids24),
    }
    rng = random.Random(SEMENTE)
    fmt = f105._fmt
    reamostragens = f"{f105.REAMOSTRAGENS:_}".replace("_", ".")

    invalidas = [
        x["nome"] for x in [*d.values(), *v1.values()] if len(x["infra"]) > f105.LIMITE_INFRA * len(x["por"])
    ]

    def pareado(a: str, b: str) -> tuple[float, tuple[float, float]]:
        pares = [d[a]["por"][i]["correcao"] - d[b]["por"][i]["correcao"] for i in ids]
        ic = f105._ic(pares, rng)
        assert ic is not None
        return sum(pares) / len(pares), ic

    ganho, ic_ganho = pareado("A6 v1.1", "A6 v1.0.1")
    ganho_a3, ic_a3 = pareado("A6 v1.1", "A3 v1.0.1")
    fora = [i for i in ids if cat[i] == "fora_do_escopo"]
    recusas = sum(1 for i in fora if d["A6 v1.1"]["por"][i]["correcao"] == 1.0)
    correcao_v1 = {k: f105._geral(x)["correcao"] or 0.0 for k, x in v1.items()}
    p50_nova, p50_base = d["A6 v1.1"]["latencia"]["p50"], d["A6 v1.0.1"]["latencia"]["p50"]
    criterios = [
        (
            f"Ganho de correção A6 v1.1 − A6 v1.0.1 ≥ +{fmt(GANHO_MINIMO)}, "
            "com o IC pareado inteiro acima de zero",
            f"{fmt(ganho, 3)} (IC {fmt(ic_ganho[0], 3)} a {fmt(ic_ganho[1], 3)})",
            ganho >= GANHO_MINIMO and ic_ganho[0] > 0,
        ),
        (
            f"Fora do escopo: o v1.1 recusa ≥ {RECUSAS_MINIMAS} de {len(fora)} "
            "(nota 1,0: o gabarito é a recusa)",
            f"{recusas} de {len(fora)}",
            recusas >= RECUSAS_MINIMAS,
        ),
        *[
            (
                f"{k}: correção do v1.1 ≥ {fmt(V1_CORRECAO[k])} − {fmt(TOLERANCIA_V1)}",
                fmt(correcao_v1[k], 3),
                correcao_v1[k] >= V1_CORRECAO[k] - TOLERANCIA_V1 - 1e-9,
            )
            for k in v1
        ],
        (
            f"Latência: p50 do v1.1 ≤ {fmt(LATENCIA_MAXIMA, 1)} × a do v1.0.1",
            f"{fmt(p50_nova, 1)} s × {fmt(p50_base, 1)} s (limite {fmt(LATENCIA_MAXIMA * p50_base, 1)} s)",
            p50_nova <= LATENCIA_MAXIMA * p50_base,
        ),
    ]
    cumprido = not invalidas and all(ok for _, _, ok in criterios)
    s = [
        "# F11.8: medida final da melhoria (v1.1 × v1.0.1)",
        "",
        f"Execuções: A6 v1.1 `{nova}`, A6 v1.0.1 `{base}`, A3 v1.0.1 `{a3}`; "
        f"nas 60 `{a6_60}` e nas 24 `{a6_24}`. "
        "Gerado por `uv run python -m indexer.f11 relatorio`, sem LLM. "
        "Medida: `eval/f11-medida-melhoria.md`.",
        "",
        f"- Teste: `eval/golden_f11.csv`, {len(ids)} perguntas, sha256 `{sha}`.",
        f"- As 60: `eval/golden.csv`, sha256 `{sha60}`. As 24: `eval/golden_novas.csv`, sha256 `{sha24}`.",
        "",
    ]
    if invalidas:
        s += [
            f"**RODADA INVÁLIDA** em {', '.join(invalidas)}: mais de 5% das perguntas com erro do sistema ou "
            "falha do juiz. Pela regra da medida, a execução é refeita e contada.",
            "",
        ]
    s += [
        f"## Aceite: **{'CUMPRIDO' if cumprido else 'NÃO CUMPRIDO'}**",
        "",
        "| Critério | Medido | Vale? |",
        "|---|---|---|",
        *[f"| {c} | {m} | {'sim' if ok else 'não'} |" for c, m, ok in criterios],
        "",
        f"Meta (não é aceite): {fmt(META)} de correção no teste; o v1.1 teve "
        f"{fmt(f105._geral(d['A6 v1.1'])['correcao'])}.",
        "",
        f"## Resultado no teste (IC de 95% por bootstrap, {reamostragens} reamostragens, semente {SEMENTE})",
        "",
        "| Execução | Métrica | n | Média | IC 95% |",
        "|---|---|---|---|---|",
    ]
    for rot, x in d.items():
        for m, nome in f105.METRICAS_IC:
            v = [p[m] for p in x["por"].values() if p[m] is not None]
            ic = f105._ic(v, rng)
            faixa = "—" if ic is None else f"{fmt(ic[0])} a {fmt(ic[1])}"
            s.append(f"| {rot} | {nome} | {len(v)} | {fmt(f105._media(v))} | {faixa} |")
    s += [
        "",
        "## Diferenças pareadas na correção (as mesmas perguntas)",
        "",
        "| Diferença | Média | IC 95% |",
        "|---|---|---|",
        f"| A6 v1.1 − A6 v1.0.1 | {fmt(ganho, 3)} | {fmt(ic_ganho[0], 3)} a {fmt(ic_ganho[1], 3)} |",
        f"| A6 v1.1 − A3 v1.0.1 | {fmt(ganho_a3, 3)} | {fmt(ic_a3[0], 3)} a {fmt(ic_a3[1], 3)} |",
        "",
    ]
    nova_por, base_por = d["A6 v1.1"]["por"], d["A6 v1.0.1"]["por"]
    subiram = sum(1 for i in ids if nova_por[i]["correcao"] > base_por[i]["correcao"])
    cairam = sum(1 for i in ids if nova_por[i]["correcao"] < base_por[i]["correcao"])
    s += [
        f"Por pergunta, v1.1 contra v1.0.1: {subiram} sobem, {cairam} caem, "
        f"{len(ids) - subiram - cairam} ficam iguais.",
        "",
        "## Correção por categoria no teste (só a média; com 8 a 25 perguntas o intervalo é largo)",
        "",
        "| Categoria | n | A3 v1.0.1 | A6 v1.0.1 | A6 v1.1 |",
        "|---|---|---|---|---|",
    ]
    for k in COTAS:
        sel = [i for i in ids if cat[i] == k]
        medias = [
            f105._media([d[r]["por"][i]["correcao"] for i in sel])
            for r in ("A3 v1.0.1", "A6 v1.0.1", "A6 v1.1")
        ]
        s.append(f"| {f105.ROTULOS[k]} | {len(sel)} | {' | '.join(fmt(m) for m in medias)} |")
    s += [
        "",
        "## Latência no teste (segundos, desta máquina)",
        "",
        "| Execução | p50 | p95 | máximo |",
        "|---|---|---|---|",
    ]
    for rot, x in d.items():
        lat = x["latencia"]
        s.append(f"| {rot} | {fmt(lat['p50'], 1)} | {fmt(lat['p95'], 1)} | {fmt(lat['maximo'], 1)} |")
    s += [
        "",
        "## Conjuntos da v1 (sem regressão)",
        "",
        "| Conjunto | n | A6 v1 (congelado) | A6 v1.1 | Página citada | Acerto numérico |",
        "|---|---|---|---|---|---|",
    ]
    for k, x in v1.items():
        g = f105._geral(x)
        s.append(
            f"| {k} | {len(x['por'])} | {fmt(V1_CORRECAO[k])} | {fmt(g['correcao'])} | "
            f"{fmt(g['pagina_citada'])} | {fmt(g['acerto_numerico'])} |"
        )
    s += ["", "## Perguntas com erro do sistema ou falha do juiz (contam como zero na correção)", ""]
    for x in [*d.values(), *v1.values()]:
        s.append(f"- `{x['nome']}`: {', '.join(x['infra']) if x['infra'] else 'nenhuma'}")
    s += [
        "",
        "## Ressalvas",
        "",
        "- Uma execução de cada: o IC mede a incerteza da amostra de perguntas, não a variância do modelo "
        "nem a do juiz. Nas 150 da F10.5, 20 de 150 respostas do A6 mudaram de nota entre duas execuções "
        "sem mudança de código.",
        "- O juiz é o mesmo da v1, Gemma 4 26B-A4B (ADR-030); sem calibração humana nova.",
        "- Mesma máquina e mesmo índice; a latência vale para esta máquina.",
    ]
    destino = raiz / "eval" / "resultados" / saida
    destino.write_text("\n".join(s) + "\n", encoding="utf-8")
    return str(destino), cumprido


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["sortear", "pagina", "pular", "amostra", "relatorio"])
    ap.add_argument("numeros", nargs="*", type=int)
    ap.add_argument("--motivo", default="")
    ap.add_argument("--raiz", type=Path, default=Path(".."))
    a = ap.parse_args()
    if a.comando == "relatorio":
        destino, cumprido = relatorio(a.raiz)
        print(destino, "aceite:", "cumprido" if cumprido else "NÃO cumprido")
        return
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
