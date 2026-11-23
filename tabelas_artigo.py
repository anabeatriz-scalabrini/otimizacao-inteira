#!/usr/bin/env python3
"""
Gera os análogos das Tabelas 1–5 de Agra et al. (2013) a partir de
resultados/experimentos.csv (SPEC-002 §8.2). Saída: resultados/tabelas.md.

Uso:
  python tabelas_artigo.py [--saida resultados] [--tempo 300]
"""

import argparse
import csv
import glob
import math
import os
from collections import defaultdict

import robusto_comum as rc

GAMAS = ["0", "1", "2", "3", "box"]
RESOLVIDO = ("OPTIMAL", "INFEASIBLE")
# Barras verticais escapadas para não quebrar as tabelas markdown
C_, K_, A_ = r"\|C\|", r"\|K\|", r"\|A\|"


def ler(pasta):
    with open(os.path.join(pasta, "experimentos.csv"), encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        r["n_cargas"], r["n_navios"] = int(r["n_cargas"]), int(r["n_navios"])
    return linhas


def media(v):
    return sum(v) / len(v) if v else None


def fmt(v, casas=2):
    return "—" if v is None else f"{v:.{casas}f}"


def sci(n):
    return f"{n:.2e}" if n >= 1e5 else str(n)


def tabela(cab, linhas):
    out = ["| " + " | ".join(cab) + " |",
           "|" + "|".join([":--"] + ["--:"] * (len(cab) - 1)) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return out


def secao_cenarios():
    out = ["## Redução do número de cenários (ilustração da §5.3)", "",
           "ext = |ext(T_Γ)| sem redução; diag = |diag| pelas Props. 4 e 7; dom = número "
           "após a dominância da Prop. 3 (conjuntos sem cauda/cabeça repetidas).", ""]
    linhas = []
    for arq in sorted(glob.glob(os.path.join("dados", "inst_*.json"))):
        inst = rc.carregar_instancia(arq)
        c1, c2 = rc.contagem_cenarios(inst, 1), rc.contagem_cenarios(inst, 2)
        linhas.append([inst.nome, len(inst.arcos_uniao()),
                       sci(c1["ext"]), sci(c1["diag"]), sci(c1["dominancia"]),
                       sci(c2["ext"]), sci(c2["diag"]), sci(c2["dominancia"])])
    out += tabela(["instância", A_, "ext Γ=1", "diag Γ=1", "dom Γ=1",
                   "ext Γ=2", "diag Γ=2", "dom Γ=2"], linhas)
    return out


def secao_contagem(linhas, form, campo, gamas, titulo, nota):
    g = defaultdict(list)
    for r in linhas:
        if r["formulacao"] == form and r["status"] in ("OPTIMAL", "TIME_LIMIT"):
            g[(r["n_cargas"], r["gama"])].append(float(r[campo]))
    ns = sorted({r["n_cargas"] for r in linhas})
    corpo = [[n] + [fmt(media(g[(n, ga)])) for ga in gamas] for n in ns]
    return [titulo, "", nota, ""] + tabela([C_] + [f"Γ={x}" for x in gamas], corpo)


def secao_tempos(linhas, tempo_lim):
    out = ["## Tabelas 3 e 4 — Tempo médio de solução (s): (T-RI) × (T-PI)", "",
           f"Entre parênteses: nº de execuções não resolvidas em {tempo_lim:.0f} s "
           "(contadas como o limite na média). INFEASIBLE provado conta como resolvido.", ""]
    g = defaultdict(list)
    for r in linhas:
        t = float(r["tempo_s"]) if r["tempo_s"] else tempo_lim
        res = r["status"] in RESOLVIDO
        g[(r["n_cargas"], r["n_navios"], r["formulacao"], r["gama"])].append(
            (t if res else tempo_lim, res))

    def cel(lista):
        if not lista:
            return "—"
        nr = sum(not res for _, res in lista)
        s = fmt(media([t for t, _ in lista]), 3)
        return f"{s} ({nr})" if nr else s

    corpo = []
    for n in sorted({r["n_cargas"] for r in linhas}):
        ks = sorted({r["n_navios"] for r in linhas if r["n_cargas"] == n})
        for k in ks:
            corpo.append([n, k] + [cel(g[(n, k, f, ga)]) for f in ("ri", "pi") for ga in GAMAS])
        corpo.append([n, "av"] + [cel([e for k in ks for e in g[(n, k, f, ga)]])
                                  for f in ("ri", "pi") for ga in GAMAS])
    cab = [C_, K_] + [f"{f.upper()} Γ={ga}" for f in ("ri", "pi") for ga in GAMAS]
    return out + tabela(cab, corpo)


def secao_protecao(linhas):
    out = ["## Tabela 5 — Custo da proteção (% sobre o determinístico)", "",
           "Média geométrica de (1 + r) − 1, com r = (opt_Γ − opt_det)/opt_det. "
           "Como no artigo, só entram instâncias com ótimo conhecido para todos os "
           "modelos da coluna: Γ = 1, 2, 3 usam as instâncias com ótimos em Γ ∈ {0,1,2,3}; "
           "a coluna Box usa o subconjunto em que o Box também é viável e resolvido. "
           "Entre parênteses: nº de instâncias usadas.", ""]
    opt = {}
    inviavel_box = defaultdict(int)
    for r in linhas:
        if r["status"] == "OPTIMAL":
            opt[(r["instancia"], r["gama"])] = float(r["valor_fo"])
        if r["gama"] == "box" and r["status"] == "INFEASIBLE" and r["formulacao"] == "ri":
            inviavel_box[(r["n_cargas"], r["n_navios"])] += 1
    info = {r["instancia"]: (r["n_cargas"], r["n_navios"]) for r in linhas}

    def gm(insts, ga):
        if not insts:
            return "—"
        logs = [math.log(opt[(i, ga)] / opt[(i, "0")]) for i in insts]
        return f"{(math.exp(sum(logs) / len(logs)) - 1) * 100:.2f} ({len(insts)})"

    corpo = []
    for n in sorted({v[0] for v in info.values()}):
        ks = sorted({v[1] for v in info.values() if v[0] == n})
        for k in ks + ["av"]:
            grupo = [i for i, v in info.items() if v[0] == n and (k == "av" or v[1] == k)]
            base = [i for i in grupo if all((i, ga) in opt for ga in GAMAS[:4])]
            box = [i for i in base if (i, "box") in opt]
            nbox = sum(inviavel_box[(n, kk)] for kk in (ks if k == "av" else [k]))
            corpo.append([n, k, gm(base, "1"), gm(base, "2"), gm(base, "3"),
                          gm(box, "box"), nbox])
    return out + tabela([C_, K_, "Γ=1", "Γ=2", "Γ=3", "Box", "Box inviável"], corpo)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--saida", default="resultados")
    p.add_argument("--tempo", type=float, default=300.0)
    a = p.parse_args()
    linhas = ler(a.saida)

    md = ["# Reprodução das tabelas de Agra et al. (2013)", "",
          f"Gerado a partir de `{a.saida}/experimentos.csv` ({len(linhas)} execuções).", ""]
    md += secao_cenarios() + [""]
    md += secao_contagem(linhas, "ri", "cenarios_gerados", GAMAS[1:],
                         "## Tabela 1 — Média de cenários gerados pela (T-RI)",
                         "Inclui o cenário inicial s0.") + [""]
    md += secao_contagem(linhas, "pi", "cortes_gerados", GAMAS,
                         "## Tabela 2 — Média de cortes (lazy) gerados pela (T-PI)",
                         "Desigualdades de caminho (26) no menor subcaminho inviável.") + [""]
    md += secao_tempos(linhas, a.tempo) + [""]
    md += secao_protecao(linhas)
    with open(os.path.join(a.saida, "tabelas.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"Tabelas gravadas em {a.saida}/tabelas.md")


if __name__ == "__main__":
    main()
