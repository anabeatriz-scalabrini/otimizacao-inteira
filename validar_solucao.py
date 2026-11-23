#!/usr/bin/env python3
"""
Validador INDEPENDENTE de soluções do VRPTW robusto (SPEC-002 §7).

Não importa nada do solver nem de robusto_comum: relê o JSON da instância e
verifica a solução por ENUMERAÇÃO EXAUSTIVA dos cenários de atraso (método
diferente da PD da Prop. 10 usada pelo solver).

Verificações:
  1. cada carga atendida exatamente uma vez, por navio compatível (arco existe);
  2. cada navio tem um único caminho o -> d, sem repetições/subciclos;
  3. programação nominal com espera: a_i <= w_i <= b_i;
  4. pior caso: todo subconjunto de min(Γ, r) arcos da rota atrasados
     (Box: todos os arcos atrasados) respeita as janelas;
  5. custo recalculado = valor da FO.

Também oferece forca_bruta(): ótimo exato por enumeração de permutações para
instâncias de 1 navio (usado como teste de sanidade do solver).

Uso:
  python validar_solucao.py dados/inst_c05_n1_s42.json resultados/solucoes/x.json
"""

import itertools
import json
import math
import sys

TOL = 1e-5


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _indices(inst):
    arcos = {(a["navio"], a["de"], a["para"]): a for a in inst["arcos"]}
    janelas = {c["id"]: (c["janela_inicio"], c["janela_fim"]) for c in inst["cargas"]}
    return arcos, janelas


def _simular(nos, tempos, janelas):
    """Programação com espera; retorna lista de violações (nó, início, b)."""
    t, viol = 0.0, []
    for no, dt in zip(nos[1:], tempos):
        t += dt
        if no == "d":
            continue
        a, b = janelas[no]
        t = max(t, a)
        if t > b + TOL:
            viol.append((no, t, b))
    return viol


def rota_viavel(nos, arcos_rota, janelas, gama):
    """Viabilidade robusta por enumeração de todos os conjuntos de atrasos."""
    r = len(arcos_rota)
    g = r if gama == "box" else min(int(gama), r)
    for D in itertools.combinations(range(r), g):
        tempos = [a["t_barra"] + (a["t_chapeu"] if idx in D else 0.0)
                  for idx, a in enumerate(arcos_rota)]
        viol = _simular(nos, tempos, janelas)
        if viol:
            return False, D, viol
    return True, None, []


def validar(inst, sol):
    """Retorna (ok, lista_de_erros)."""
    erros = []
    if sol.get("valor_fo") is None:
        return False, ["solução sem valor de FO (nada a validar)"]
    arcos, janelas = _indices(inst)
    gama = sol["gama"]
    navios = {n["id"] for n in inst["navios"]}
    rotas = {r["navio"]: r["sequencia"] for r in sol["rotas"]}

    # 1. atendimento único
    vistos = [c for seq in rotas.values() for c in seq]
    for c in janelas:
        if vistos.count(c) != 1:
            erros.append(f"carga {c} atendida {vistos.count(c)} vez(es)")
    for c in set(vistos) - set(janelas):
        erros.append(f"carga inexistente {c}")

    custo = 0.0
    for k in navios:
        seq = rotas.get(k, [])
        nos = ["o"] + list(seq) + ["d"]
        # 2. caminho simples o -> d com arcos existentes
        if len(set(seq)) != len(seq):
            erros.append(f"navio {k}: rota com carga repetida {seq}")
        arcos_rota = []
        for i, j in zip(nos[:-1], nos[1:]):
            a = arcos.get((k, i, j))
            if a is None:
                erros.append(f"navio {k}: arco ({i},{j}) inexistente (incompatível?)")
            else:
                arcos_rota.append(a)
        if len(arcos_rota) != len(nos) - 1:
            continue
        custo += sum(a["custo"] for a in arcos_rota)
        # 3. nominal
        for no, t, b in _simular(nos, [a["t_barra"] for a in arcos_rota], janelas):
            erros.append(f"navio {k}: nominal viola janela da carga {no} ({t:.4f} > {b})")
        # 4. pior caso por enumeração
        ok, D, viol = rota_viavel(nos, arcos_rota, janelas, gama)
        if not ok:
            no, t, b = viol[0]
            erros.append(f"navio {k}: pior caso (atrasos nos arcos {D}) viola carga "
                         f"{no} ({t:.4f} > {b})")

    # 5. custo
    fo = sol["valor_fo"]
    if abs(custo - fo) > 1e-6 * max(1.0, abs(fo)):
        erros.append(f"custo recalculado {custo:.6f} != FO {fo:.6f}")
    return not erros, erros


def forca_bruta(inst, gama):
    """Ótimo exato para instâncias com 1 navio (enumera n! sequências)."""
    if len(inst["navios"]) != 1:
        raise ValueError("força bruta só para 1 navio")
    arcos, janelas = _indices(inst)
    k = inst["navios"][0]["id"]
    melhor, melhor_seq = math.inf, None
    for perm in itertools.permutations(sorted(janelas)):
        nos = ["o"] + list(perm) + ["d"]
        rota = [arcos.get((k, i, j)) for i, j in zip(nos[:-1], nos[1:])]
        if any(a is None for a in rota):
            continue
        custo = sum(a["custo"] for a in rota)
        if custo >= melhor:
            continue
        if rota_viavel(nos, rota, janelas, gama)[0]:
            melhor, melhor_seq = custo, list(perm)
    return (None, None) if melhor_seq is None else (melhor, melhor_seq)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    ok, erros = validar(carregar(sys.argv[1]), carregar(sys.argv[2]))
    print("VÁLIDA" if ok else "INVÁLIDA")
    for e in erros:
        print("  -", e)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
