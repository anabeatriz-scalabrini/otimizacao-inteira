#!/usr/bin/env python3
"""
Solver do VRPTW robusto — Agra et al. (2013), formulações (T-RI) e (T-PI).

(T-RI) §4.1: desigualdades de recurso com horários ajustáveis y_i(s) por
       cenário, agregadas sobre navios (Prop. 1), resolvidas por geração de
       linhas e colunas de cenários diagonais (Props. 3, 4, 7) separados pela
       PD da Prop. 10.
(T-PI) §4.2: desigualdades de caminho (26) separadas como lazy constraints
       num branch-and-cut (callback MIPSOL), com MTZ para eliminar subciclos
       e, opcionalmente, desigualdades de torneio.

Uso:
  python solver_robusto.py dados/inst_c05_n1_s42.json --gama 2 --formulacao ri
  python solver_robusto.py dados/inst_c05_n1_s42.json --box --formulacao pi --torneio

Especificação: specs/002-solver-robusto-experimentos.md
"""

import argparse
import json
import time

import gurobipy as gp
from gurobipy import GRB

import robusto_comum as rc

STATUS = {GRB.OPTIMAL: "OPTIMAL", GRB.INFEASIBLE: "INFEASIBLE",
          GRB.INF_OR_UNBD: "INFEASIBLE", GRB.TIME_LIMIT: "TIME_LIMIT",
          GRB.NUMERIC: "NUMERIC", GRB.INTERRUPTED: "INTERRUPTED"}


# --------------------------------------------------------------------------
# Partes comuns do modelo: variáveis x, objetivo (1), restrições (2) e (3)
# --------------------------------------------------------------------------

def modelo_base(inst, env, nome, tempo, threads):
    m = gp.Model(nome, env=env)
    m.Params.Threads = threads
    m.Params.Seed = 0
    m.Params.MIPGap = 1e-6
    m.Params.TimeLimit = tempo
    x = {}
    for k, ak in inst.arcos.items():
        for (i, j), (c, _, _) in ak.items():
            x[k, i, j] = m.addVar(vtype=GRB.BINARY, obj=c, name=f"x[{k},{i},{j}]")
    m.ModelSense = GRB.MINIMIZE

    # (2) atendimento único
    for i in inst.cargas:
        m.addConstr(gp.quicksum(v for (k, a, _), v in x.items() if a == i) == 1,
                    name=f"atende[{i}]")
    # (3) conservação de fluxo por navio
    for k, ak in inst.arcos.items():
        entra = {}
        sai = {}
        for (i, j) in ak:
            sai.setdefault(i, []).append(x[k, i, j])
            entra.setdefault(j, []).append(x[k, i, j])
        m.addConstr(gp.quicksum(sai.get("o", [])) == 1, name=f"parte[{k}]")
        m.addConstr(gp.quicksum(entra.get("d", [])) == 1, name=f"chega[{k}]")
        for i in inst.cargas:
            m.addConstr(gp.quicksum(entra.get(i, [])) == gp.quicksum(sai.get(i, [])),
                        name=f"fluxo[{k},{i}]")
    return m, x


def extrair_rotas(inst, x, valores):
    """Reconstrói a sequência de cargas de cada navio a partir de x."""
    rotas = {}
    for k in inst.navios:
        succ = {i: j for (kk, i, j), v in zip(x.keys(), valores) if kk == k and v > 0.5}
        seq, no = [], "o"
        for _ in range(len(inst.cargas) + 2):
            no = succ.get(no)
            if no is None or no == "d":
                break
            seq.append(no)
        rotas[k] = seq
    return rotas


def caminho(seq):
    return ["o"] + list(seq) + ["d"]


def rotas_robustas(inst, rotas, gama):
    """Aplica a PD da Prop. 10 em cada rota; retorna {k: pd} das violadas."""
    violadas = {}
    for k, seq in rotas.items():
        nos = caminho(seq)
        pd = rc.pd_pior_caso(inst, k, nos, gama)
        if not pd["viavel"]:
            violadas[k] = (nos, pd)
    return violadas


# --------------------------------------------------------------------------
# (T-RI): geração de linhas e colunas
# --------------------------------------------------------------------------

def cenario_inicial(inst, gama):
    """s0: Γ arcos de A_T com maior max_k t̂, sem cauda/cabeça repetidas."""
    if gama >= rc.GAMA_BOX:
        return "BOX"
    pico = {}
    for ak in inst.arcos.values():
        for (i, j), (_, _, th) in ak.items():
            if j != "d":
                pico[(i, j)] = max(pico.get((i, j), 0.0), th)
    D, caudas, cabecas = set(), set(), set()
    for (i, j), _ in sorted(pico.items(), key=lambda p: -p[1]):
        if len(D) >= gama:
            break
        if i in caudas or j in cabecas:
            continue
        D.add((i, j))
        caudas.add(i)
        cabecas.add(j)
    return frozenset(D)


def adicionar_cenario(m, inst, x, s, idx):
    """Adiciona y(s) e as restrições (18)-(19) do cenário s ao mestre."""
    y = {i: m.addVar(lb=inst.a[i], ub=inst.b[i], name=f"y[{idx},{i}]")
         for i in inst.cargas}                                    # (18)
    termos = {}
    for k, ak in inst.arcos.items():
        for (i, j), (_, tb, th) in ak.items():
            if j == "d":
                continue
            atrasado = s == "BOX" or (i, j) in s
            t = tb + (th if atrasado else 0.0)
            M = max(inst.b[i] + t - inst.a[j], 0.0)           # Big-M justo
            if M > 0:
                termos.setdefault((i, j), []).append(M * x[k, i, j])
    for (i, j), soma in termos.items():                          # (19)
        yi = 0.0 if i == "o" else y[i]
        m.addConstr(yi - y[j] + gp.quicksum(soma) <= inst.b[i] - inst.a[j],
                    name=f"rec[{idx},{i},{j}]")


def resolver_ri(inst, gama, env, tempo=300.0, threads=1):
    inicio = time.perf_counter()
    m, x = modelo_base(inst, env, f"RI_{inst.nome}", tempo, threads)
    m.Params.IntFeasTol = 1e-9      # Big-M: evita x≈1 "folgado" violar a PD
    m.Params.FeasibilityTol = 1e-8

    S = [cenario_inicial(inst, gama)] if gama > 0 else [frozenset()]
    adicionar_cenario(m, inst, x, S[0], 0)
    res = {"iteracoes_ri": 0, "nos_bb": 0}

    while True:
        restante = tempo - (time.perf_counter() - inicio)
        if restante <= 0:
            status = "TIME_LIMIT"
            break
        m.Params.TimeLimit = restante
        m.optimize()
        res["iteracoes_ri"] += 1
        res["nos_bb"] += int(m.NodeCount)
        status = STATUS.get(m.Status, f"GRB_{m.Status}")
        if status != "OPTIMAL":
            break
        rotas = extrair_rotas(inst, x, m.getAttr("X", list(x.values())))
        violadas = rotas_robustas(inst, rotas, gama)
        if not violadas:
            break
        novos = []
        for k, (nos, pd) in violadas.items():
            D = rc.traceback_atrasos(nos, pd, pd["violado"])
            if D not in S and D not in novos:
                novos.append(D)
        if not novos:   # cenário já presente e ainda violado: problema numérico
            status = "NUMERIC"
            break
        for D in novos:
            S.append(D)
            adicionar_cenario(m, inst, x, D, len(S) - 1)

    res["cenarios_gerados"] = len(S)
    res["cortes_gerados"] = 0
    return finalizar(inst, m, x, gama, status, inicio, res, certificar=True)


# --------------------------------------------------------------------------
# (T-PI): branch-and-cut com desigualdades de caminho
# --------------------------------------------------------------------------

def resolver_pi(inst, gama, env, tempo=300.0, threads=1, torneio=False):
    inicio = time.perf_counter()
    m, x = modelo_base(inst, env, f"PI_{inst.nome}", tempo, threads)
    n = len(inst.cargas)

    # (8) MTZ com Big-M justo n
    u = {i: m.addVar(lb=1, ub=n, name=f"u[{i}]") for i in inst.cargas}
    pares = {}
    for (k, i, j), v in x.items():
        if i in u and j in u:
            pares.setdefault((i, j), []).append(v)
    for (i, j), vs in pares.items():
        m.addConstr(u[i] - u[j] + 1 <= n * (1 - gp.quicksum(vs)), name=f"mtz[{i},{j}]")

    usar_torneio = {k: torneio and rc.torneio_valido(inst, k) for k in inst.navios}
    xv = list(x.values())
    m._cortes = 0
    m._vistos = set()

    def corte(k, sub):
        if usar_torneio[k]:
            termos = [x[k, sub[h], sub[l]] for h in range(len(sub))
                      for l in range(h + 1, len(sub)) if (k, sub[h], sub[l]) in x]
            return gp.quicksum(termos) <= len(sub) - 2
        arcs = [x[k, i, j] for i, j in zip(sub[:-1], sub[1:])]
        return gp.quicksum(arcs) <= len(arcs) - 1                  # (26)

    def callback(model, onde):
        if onde != GRB.Callback.MIPSOL:
            return
        rotas = extrair_rotas(inst, x, model.cbGetSolution(xv))
        for k, (nos, pd) in rotas_robustas(inst, rotas, gama).items():
            sub = rc.menor_subcaminho_inviavel(inst, k, nos, gama, pd)
            for k2 in inst.navios:
                # o corte de k é sempre (re)enviado; os de outros navios, uma vez
                if k2 != k and (k2, tuple(sub)) in model._vistos:
                    continue
                if k2 == k or rc.subcaminho_inviavel_para(inst, k2, sub, gama):
                    model.cbLazy(corte(k2, sub))
                    model._vistos.add((k2, tuple(sub)))
                    model._cortes += 1

    m.Params.LazyConstraints = 1
    m.optimize(callback)
    status = STATUS.get(m.Status, f"GRB_{m.Status}")
    res = {"iteracoes_ri": 0, "nos_bb": int(m.NodeCount),
           "cenarios_gerados": 0, "cortes_gerados": m._cortes,
           "torneio": {str(k): v for k, v in usar_torneio.items()}}
    return finalizar(inst, m, x, gama, status, inicio, res, certificar=False)


# --------------------------------------------------------------------------
# Saída
# --------------------------------------------------------------------------

def finalizar(inst, m, x, gama, status, inicio, res, certificar):
    """Monta o dicionário de saída (SPEC-002 §6.3).

    Na RI, um incumbente de mestre interrompido só é reportado se a PD o
    certificar como robusto (certificar=True). Na PI, toda solução inteira
    passou pelo callback e é robusta por construção.
    """
    out = {"status": status, "valor_fo": None, "limite_dual": None,
           "gap_pct": None, "rotas": [], "chegadas_nominais": {},
           "chegadas_pior_caso": {}}
    out.update(res)
    try:
        if abs(m.ObjBound) < GRB.INFINITY:
            out["limite_dual"] = round(m.ObjBound, 6)
    except gp.GurobiError:
        pass
    if m.SolCount > 0 and status in ("OPTIMAL", "TIME_LIMIT"):
        rotas = extrair_rotas(inst, x, m.getAttr("X", list(x.values())))
        robusta = not rotas_robustas(inst, rotas, gama)
        if robusta or not certificar:
            out["valor_fo"] = round(m.ObjVal, 6)
            for k, seq in rotas.items():
                out["rotas"].append({"navio": k, "sequencia": seq})
                cn, cp = rc.chegadas(inst, k, caminho(seq), gama)
                out["chegadas_nominais"].update(cn)
                out["chegadas_pior_caso"].update(cp)
            if out["limite_dual"] is not None:
                out["gap_pct"] = round(abs(out["valor_fo"] - out["limite_dual"])
                                       / (abs(out["valor_fo"]) + 1e-10) * 100, 6)
    out["tempo_s"] = round(time.perf_counter() - inicio, 4)
    return out


def resolver(caminho_inst, formulacao, gama, env, tempo=300.0, threads=1,
             torneio=False, preproc=True):
    """Resolve uma instância e devolve o dicionário de resultado completo."""
    inst = rc.carregar_instancia(caminho_inst)
    g = rc.GAMA_BOX if gama == "box" else int(gama)
    n_arcos = inst.n_arcos
    removidos = rc.preprocessar(inst, g) if preproc else 0
    base = {"instancia": inst.nome, "formulacao": formulacao, "gama": gama,
            "n_cargas": len(inst.cargas), "n_navios": len(inst.navios),
            "n_arcos": n_arcos, "arcos_removidos_preproc": removidos}
    try:
        if formulacao == "ri":
            out = resolver_ri(inst, g, env, tempo, threads)
        elif formulacao == "pi":
            out = resolver_pi(inst, g, env, tempo, threads, torneio)
        else:
            raise ValueError(f"formulação desconhecida: {formulacao}")
    except gp.GurobiError as e:
        status = "LICENSE_LIMIT" if e.errno == 10010 else f"GUROBI_ERROR_{e.errno}"
        out = {"status": status, "erro": str(e), "valor_fo": None,
               "limite_dual": None, "gap_pct": None, "tempo_s": None, "rotas": []}
    base.update(out)
    return base


def main():
    p = argparse.ArgumentParser(description="VRPTW robusto (Agra et al., 2013)")
    p.add_argument("instancia")
    p.add_argument("--gama", type=int, default=0)
    p.add_argument("--box", action="store_true", help="conjunto Box (ignora --gama)")
    p.add_argument("--formulacao", choices=["ri", "pi"], default="ri")
    p.add_argument("--tempo", type=float, default=300.0)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--torneio", action="store_true")
    p.add_argument("--sem-preproc", dest="preproc", action="store_false")
    p.add_argument("--verbose", action="store_true")
    p.add_argument("--saida", help="arquivo JSON para salvar a solução")
    args = p.parse_args()

    env = rc.criar_ambiente(args.verbose)
    gama = "box" if args.box else args.gama
    out = resolver(args.instancia, args.formulacao, gama, env, args.tempo,
                   args.threads, args.torneio, args.preproc)
    texto = json.dumps(out, ensure_ascii=False, indent=2)
    if args.saida:
        with open(args.saida, "w", encoding="utf-8") as f:
            f.write(texto)
    print(texto)


if __name__ == "__main__":
    main()
