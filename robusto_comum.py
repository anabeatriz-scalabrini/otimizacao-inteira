#!/usr/bin/env python3
"""
Utilidades comuns às formulações (T-RI) e (T-PI) de Agra et al. (2013).

Conteúdo (SPEC-002, §2, §3.4 e §5):
  - leitura da instância JSON gerada por gerar_instancias.py;
  - pré-processamento de arcos inviáveis;
  - programação dinâmica da Proposição 10 (pior chegada com até Γ atrasos),
    com traceback do conjunto de arcos atrasados;
  - menor subcaminho inviável (usado nos cortes da (T-PI));
  - contagem analítica de cenários (ext, diag e após dominância);
  - criação do ambiente Gurobi a partir do .env.

Convenções: os nós são "o", "d" e os inteiros das cargas, como no JSON.
O Box é representado por gama = GAMA_BOX (todos os arcos podem atrasar).
"""

import json
import math
import os
from math import comb

EPS = 1e-5          # tolerância de viabilidade temporal (dias)
GAMA_BOX = 10 ** 9  # Γ "infinito": equivale ao conjunto Box (Prop. 2)


# --------------------------------------------------------------------------
# Instância
# --------------------------------------------------------------------------

class Instancia:
    """Dados da instância no formato do artigo.

    arcos[k][(i, j)] = (custo, t_barra, t_chapeu)
    a[i], b[i]: janelas das cargas; a["o"] = b["o"] = 0; "d" não tem janela.
    """

    def __init__(self, dados):
        self.nome = dados["nome"]
        self.cargas = [c["id"] for c in dados["cargas"]]
        self.navios = [n["id"] for n in dados["navios"]]
        self.a = {c["id"]: float(c["janela_inicio"]) for c in dados["cargas"]}
        self.b = {c["id"]: float(c["janela_fim"]) for c in dados["cargas"]}
        self.a["o"], self.b["o"] = 0.0, 0.0
        self.a["d"], self.b["d"] = 0.0, math.inf
        self.arcos = {k: {} for k in self.navios}
        for arco in dados["arcos"]:
            self.arcos[arco["navio"]][(arco["de"], arco["para"])] = (
                float(arco["custo"]), float(arco["t_barra"]), float(arco["t_chapeu"]))

    @property
    def n_arcos(self):
        return sum(len(v) for v in self.arcos.values())

    def arcos_uniao(self):
        """A = ∪_k A^k, indexado apenas por (i, j)."""
        return sorted({ij for ak in self.arcos.values() for ij in ak}, key=str)


def carregar_instancia(caminho):
    with open(caminho, encoding="utf-8") as f:
        return Instancia(json.load(f))


def preprocessar(inst, gama):
    """Remove arcos (i, j), j != d, inviáveis por janela (SPEC-002 §5).

    Nominal: a_i + t̄ > b_j. Com Γ >= 1 (ou Box): a_i + t̄ + t̂ > b_j.
    Altera inst.arcos e retorna o número de arcos removidos.
    """
    removidos = 0
    for k, ak in inst.arcos.items():
        for (i, j), (_, tb, th) in list(ak.items()):
            if j == "d":
                continue
            atraso = th if gama >= 1 else 0.0
            if inst.a[i] + tb + atraso > inst.b[j] + EPS:
                del ak[(i, j)]
                removidos += 1
    return removidos


# --------------------------------------------------------------------------
# Programação dinâmica da Proposição 10
# --------------------------------------------------------------------------

def pd_pior_caso(inst, k, nos, gama, inicio=None):
    """Pior chegada ao longo do caminho `nos` do navio k com até Γ atrasos.

    α(i_0, γ) = s0 para todo γ;
    α(i_j, γ) = max{a_ij, α(i_{j-1}, γ) + t̄, α(i_{j-1}, γ-1) + t̄ + t̂}.

    Retorna um dicionário com:
      alpha[j][g], escolha[j][g] ("atraso" | "nominal" | "janela"),
      G (= min(Γ, r)), viavel, violado (índice do 1º nó violado ou None).
    """
    ak = inst.arcos[k]
    r = len(nos) - 1
    G = min(gama, r)
    s0 = inst.a[nos[0]] if inicio is None else inicio
    alpha = [[s0] * (G + 1)]
    escolha = [[None] * (G + 1)]
    violado = None
    for j in range(1, r + 1):
        _, tb, th = ak[(nos[j - 1], nos[j])]
        aj = inst.a[nos[j]]
        ant = alpha[-1]
        linha, esc = [], []
        for g in range(G + 1):
            cand = [(ant[g] + tb, "nominal"), (aj, "janela")]
            if g >= 1:
                cand.insert(0, (ant[g - 1] + tb + th, "atraso"))
            val, ch = max(cand, key=lambda c: c[0])  # empate: 1ª opção da lista
            linha.append(val)
            esc.append(ch)
        alpha.append(linha)
        escolha.append(esc)
        if violado is None and linha[G] > inst.b[nos[j]] + EPS:
            violado = j
    return {"alpha": alpha, "escolha": escolha, "G": G,
            "viavel": violado is None, "violado": violado}


def traceback_atrasos(nos, pd, ate):
    """Conjunto D* de arcos atrasados que realiza α(nos[ate], G) (§2.4)."""
    D = set()
    j, g = ate, pd["G"]
    while j > 0:
        ch = pd["escolha"][j][g]
        if ch == "janela":
            break
        if ch == "atraso":
            D.add((nos[j - 1], nos[j]))
            g -= 1
        j -= 1
    return frozenset(D)


def menor_subcaminho_inviavel(inst, k, nos, gama, pd=None):
    """Menor subcaminho inviável de um caminho inviável (SPEC-002 §4.3).

    l2 = 1º nó violado; l1 = maior índice tal que a PD iniciando em a_{i_l1}
    com orçamento Γ ainda é inviável. Retorna a lista de nós do subcaminho.
    """
    if pd is None:
        pd = pd_pior_caso(inst, k, nos, gama)
    l2 = pd["violado"]
    if l2 is None:
        return None
    for l1 in range(l2 - 1, -1, -1):
        sub = nos[l1:l2 + 1]
        if not pd_pior_caso(inst, k, sub, gama)["viavel"]:
            return sub
    return nos[:l2 + 1]  # inalcançável: l1 = 0 reproduz a PD original


def subcaminho_inviavel_para(inst, k, sub, gama):
    """True se o navio k possui todos os arcos de `sub` e ele é inviável."""
    ak = inst.arcos[k]
    if any((i, j) not in ak for i, j in zip(sub[:-1], sub[1:])):
        return False
    return not pd_pior_caso(inst, k, sub, gama)["viavel"]


def chegadas(inst, k, nos, gama):
    """Chegadas (início de atendimento) nominais e de pior caso nas cargas."""
    nom = pd_pior_caso(inst, k, nos, 0)["alpha"]
    pior = pd_pior_caso(inst, k, nos, gama)
    G = pior["G"]
    cn, cp = {}, {}
    for j, v in enumerate(nos):
        if v in ("o", "d"):
            continue
        cn[str(v)] = round(nom[j][0], 4)
        cp[str(v)] = round(pior["alpha"][j][G], 4)
    return cn, cp


def torneio_valido(inst, k):
    """Condição suficiente (SPEC-002 §4.3) para validade dos cortes de torneio.

    (a) t̄_ih + t̄_hj >= t̄_ij  e  (b) t̄_ih + t̄_hj + max(t̂_ih, t̂_hj) >= t̄_ij + t̂_ij
    para toda tripla com os três arcos em A^k, i ∈ C ∪ {o}, h, j ∈ C.
    """
    ak = inst.arcos[k]
    origens = ["o"] + inst.cargas
    for i in origens:
        for h in inst.cargas:
            if h == i or (i, h) not in ak:
                continue
            _, tb1, th1 = ak[(i, h)]
            for j in inst.cargas:
                if j in (i, h) or (h, j) not in ak or (i, j) not in ak:
                    continue
                _, tb2, th2 = ak[(h, j)]
                _, tb, th = ak[(i, j)]
                if tb1 + tb2 < tb - 1e-9:
                    return False
                if tb1 + tb2 + max(th1, th2) < tb + th - 1e-9:
                    return False
    return True


# --------------------------------------------------------------------------
# Contagem de cenários (SPEC-002 §3.4)
# --------------------------------------------------------------------------

def contagem_cenarios(inst, gama):
    """|ext(T_Γ)|, |diag| (Props. 4 e 7) e |diag| após dominância (Prop. 3)."""
    ext = 1
    for ak in inst.arcos.values():
        ext *= sum(comb(len(ak), i) for i in range(gama + 1))
    A = inst.arcos_uniao()
    diag = comb(len(A), gama)
    if gama == 1:
        dom = len(A)
    elif gama == 2:
        saida, entrada = {}, {}
        for i, j in A:
            saida[i] = saida.get(i, 0) + 1
            entrada[j] = entrada.get(j, 0) + 1
        dom = (comb(len(A), 2) - sum(comb(v, 2) for v in saida.values())
               - sum(comb(v, 2) for v in entrada.values()))
    else:
        dom = None
    return {"ext": ext, "diag": diag, "dominancia": dom}


# --------------------------------------------------------------------------
# Ambiente Gurobi
# --------------------------------------------------------------------------

def criar_ambiente(verbose=False):
    """Cria gp.Env lendo a licença do .env (WLS ou GRB_LICENSE_FILE)."""
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
    except ImportError:
        pass
    import gurobipy as gp
    env = gp.Env(empty=True)
    env.setParam("OutputFlag", 1 if verbose else 0)
    wls = {p: os.environ.get(p) for p in ("WLSACCESSID", "WLSSECRET", "LICENSEID")}
    if all(wls.values()):
        env.setParam("WLSACCESSID", wls["WLSACCESSID"])
        env.setParam("WLSSECRET", wls["WLSSECRET"])
        env.setParam("LICENSEID", int(wls["LICENSEID"]))
    env.start()
    return env
