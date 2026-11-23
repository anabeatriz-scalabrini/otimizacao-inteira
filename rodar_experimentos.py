#!/usr/bin/env python3
"""
Bateria de experimentos (SPEC-002 §8): instâncias × Γ × formulações.

Cada execução é salva em resultados/solucoes/<inst>_<form>_g<Γ>.json e
validada pelo validador independente. Execuções já salvas são reaproveitadas
(retomada automática), a não ser com --refazer.

Ao final:
  resultados/experimentos.csv   — uma linha por execução;
  resultados/verificacoes.md    — RI × PI, monotonicidade em Γ e força bruta.

Uso:
  python rodar_experimentos.py                       # bateria completa
  python rodar_experimentos.py --cargas 5            # só instâncias de 5 cargas
  python rodar_experimentos.py --instancias dados/inst_c05_n1_s42.json
"""

import argparse
import csv
import glob
import json
import math
import os
import time

import robusto_comum as rc
import solver_robusto as sr
import validar_solucao as vs

COLUNAS = ["instancia", "n_cargas", "n_navios", "n_arcos", "formulacao", "gama",
           "status", "valor_fo", "limite_dual", "gap_pct", "tempo_s", "nos_bb",
           "iteracoes_ri", "cenarios_gerados", "cortes_gerados",
           "arcos_removidos_preproc", "validado"]
ORDEM_GAMA = ["0", "1", "2", "3", "box"]


def arquivo_solucao(pasta, nome, form, gama):
    return os.path.join(pasta, "solucoes", f"{nome}_{form}_g{gama}.json")


def executar(args):
    env = rc.criar_ambiente(args.verbose)
    instancias = args.instancias or sorted(glob.glob(os.path.join("dados", "inst_*.json")))
    if args.cargas:
        instancias = [p for p in instancias
                      if vs.carregar(p)["parametros"]["cargas"] in args.cargas]
    os.makedirs(os.path.join(args.saida, "solucoes"), exist_ok=True)
    total = len(instancias) * len(args.gamas) * len(args.formulacoes)
    feito = 0
    t0 = time.perf_counter()
    for caminho in instancias:
        inst_json = vs.carregar(caminho)
        for gama in args.gamas:
            for form in args.formulacoes:
                feito += 1
                arq = arquivo_solucao(args.saida, inst_json["nome"], form, gama)
                if os.path.exists(arq) and not args.refazer:
                    continue
                g = gama if gama == "box" else int(gama)
                out = sr.resolver(caminho, form, g, env, args.tempo, args.threads,
                                  args.torneio)
                if out.get("valor_fo") is not None:
                    ok, erros = vs.validar(inst_json, out)
                    out["validado"] = ok
                    out["erros_validacao"] = erros
                else:
                    out["validado"] = None
                with open(arq, "w", encoding="utf-8") as f:
                    json.dump(out, f, ensure_ascii=False, indent=2)
                print(f"[{feito:3d}/{total}] {inst_json['nome']:18s} {form} Γ={gama:3s} "
                      f"{out['status']:11s} FO={out['valor_fo']}  t={out['tempo_s']}s  "
                      f"cen={out.get('cenarios_gerados')} cortes={out.get('cortes_gerados')} "
                      f"valid={out['validado']}", flush=True)
    print(f"Bateria concluída em {time.perf_counter() - t0:.1f}s.")


def consolidar(pasta):
    """Lê todos os JSON de solução e grava experimentos.csv."""
    linhas = []
    for arq in sorted(glob.glob(os.path.join(pasta, "solucoes", "*.json"))):
        with open(arq, encoding="utf-8") as f:
            d = json.load(f)
        d["gama"] = str(d["gama"])
        linhas.append({c: d.get(c) for c in COLUNAS})
    linhas.sort(key=lambda r: (r["instancia"], r["formulacao"],
                               ORDEM_GAMA.index(r["gama"])))
    with open(os.path.join(pasta, "experimentos.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    return linhas


def valor(r):
    """FO para comparações: ótimo, +inf se inviável, None se desconhecido."""
    if r["status"] == "OPTIMAL":
        return float(r["valor_fo"])
    if r["status"] == "INFEASIBLE":
        return math.inf
    return None


def verificar(pasta, linhas, max_cargas_fb=8):
    """Validações cruzadas da SPEC-002 §7."""
    rel = ["# Verificações cruzadas (SPEC-002 §7)", ""]
    problemas = 0

    invalidas = [r for r in linhas if r["validado"] is False]
    rel.append(f"## Validador independente\n\n{sum(r['validado'] is True for r in linhas)} "
               f"soluções válidas, {len(invalidas)} inválidas.")
    for r in invalidas:
        rel.append(f"- ❌ {r['instancia']} {r['formulacao']} Γ={r['gama']}")
    problemas += len(invalidas)

    # RI × PI
    idx = {(r["instancia"], r["formulacao"], r["gama"]): r for r in linhas}
    comp, diverg = 0, []
    for (nome, form, g), r in idx.items():
        if form != "ri" or (nome, "pi", g) not in idx:
            continue
        a, b = valor(r), valor(idx[(nome, "pi", g)])
        if a is None or b is None:
            continue
        comp += 1
        if math.isinf(a) != math.isinf(b) or (
                not math.isinf(a) and abs(a - b) > 1e-4 * max(1.0, abs(a))):
            diverg.append(f"- ❌ {nome} Γ={g}: RI={a} PI={b}")
    rel += ["", f"## RI × PI\n\n{comp} pares comparados (ambos com ótimo/inviabilidade "
            f"provada), {len(diverg)} divergências."] + diverg
    problemas += len(diverg)

    # Monotonicidade
    nao_mono = []
    for nome in sorted({r["instancia"] for r in linhas}):
        for form in ("ri", "pi"):
            seq = [(g, valor(idx[(nome, form, g)])) for g in ORDEM_GAMA
                   if (nome, form, g) in idx and valor(idx[(nome, form, g)]) is not None]
            for (g1, v1), (g2, v2) in zip(seq, seq[1:]):
                if v2 < v1 - 1e-4 * max(1.0, abs(v1)):
                    nao_mono.append(f"- ❌ {nome} {form}: FO(Γ={g1})={v1} > FO(Γ={g2})={v2}")
    rel += ["", f"## Monotonicidade FO(0) ≤ FO(1) ≤ FO(2) ≤ FO(3) ≤ FO(box)\n\n"
            f"{len(nao_mono)} violações."] + nao_mono
    problemas += len(nao_mono)

    # Força bruta (1 navio, até max_cargas_fb cargas)
    rel += ["", "## Força bruta (instâncias de 1 navio)", "",
            "| instância | Γ | força bruta | RI | PI | ok |", "|:--|:--|--:|--:|--:|:--|"]
    for arq in sorted(glob.glob(os.path.join("dados", "inst_*.json"))):
        inst = vs.carregar(arq)
        if len(inst["navios"]) != 1 or len(inst["cargas"]) > max_cargas_fb \
                or inst["nome"] not in {r["instancia"] for r in linhas}:
            continue
        for g in ORDEM_GAMA:
            if (inst["nome"], "ri", g) not in idx and (inst["nome"], "pi", g) not in idx:
                continue
            fb, _ = vs.forca_bruta(inst, g if g == "box" else int(g))
            fb = math.inf if fb is None else fb
            vals = [valor(idx[(inst["nome"], f, g)]) if (inst["nome"], f, g) in idx else None
                    for f in ("ri", "pi")]
            ok = all(v is None or (math.isinf(v) and math.isinf(fb)) or
                     (not math.isinf(v) and abs(v - fb) <= 1e-4 * max(1.0, fb))
                     for v in vals)
            problemas += not ok
            rel.append(f"| {inst['nome']} | {g} | {fb} | {vals[0]} | {vals[1]} | "
                       f"{'✅' if ok else '❌'} |")

    rel += ["", f"**Total de problemas: {problemas}**"]
    with open(os.path.join(pasta, "verificacoes.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(rel) + "\n")
    print(f"Verificações: {problemas} problema(s) — ver {pasta}/verificacoes.md")
    return problemas


def main():
    p = argparse.ArgumentParser(description="Bateria de experimentos (SPEC-002)")
    p.add_argument("--instancias", nargs="*")
    p.add_argument("--cargas", type=int, nargs="*", help="filtrar por nº de cargas")
    p.add_argument("--gamas", nargs="+", default=ORDEM_GAMA)
    p.add_argument("--formulacoes", nargs="+", default=["ri", "pi"])
    p.add_argument("--tempo", type=float, default=300.0)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--torneio", action="store_true")
    p.add_argument("--refazer", action="store_true")
    p.add_argument("--saida", default="resultados")
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()

    executar(args)
    linhas = consolidar(args.saida)
    verificar(args.saida, linhas)


if __name__ == "__main__":
    main()
