#!/usr/bin/env python3
"""
Compara os resultados da SPEC-002 com os publicados por Agra et al. (2013) e
gera as figuras do relatório (SPEC-003).

Entradas:  resultados/experimentos.csv, resultados/tabelas.md,
           resultados/solucoes/*.json, dados/inst_*.json,
           referencia/agra2013.json (transcrição das tabelas do artigo),
           referencia/discussao.md (texto da discussão, opcional).
Saídas:    resultados/comparacao.md e resultados/figuras/f1..f5*.png

Uso:
  python comparar_artigo.py
  python comparar_artigo.py --sem-figuras

Especificação: specs/003-comparacao-artigo-figuras.md
"""

import argparse
import copy
import glob
import json
import math
import os
import re
import sys
from collections import defaultdict

import robusto_comum as rc
from tabelas_artigo import GAMAS, RESOLVIDO, ler, media
from tabelas_artigo import tabela as _tabela

NIVEIS = ["det", "low", "mid", "high", "box"]
NIVEL_DE_GAMA = dict(zip(GAMAS, NIVEIS))          # "0"→det, ..., "box"→box
ROTULO = {"det": "Det", "low": "Low", "mid": "Mid", "high": "High", "box": "Box"}
INST_EXEMPLO = "inst_c15_n3_s66"
TEMPO_LIM = 300.0
RUIDO_S = 0.1     # tempos médios abaixo disto são dominados pelo overhead do solver


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------

def f(v, casas=2):
    return "—" if v is None else f"{v:.{casas}f}"


def sci(v):
    return "—" if v is None else (f"{v:.2e}" if v >= 1e4 else f"{v:.0f}")


def tabela(cab, corpo):
    """Tabela markdown com as barras verticais do conteúdo escapadas."""
    esc = lambda c: str(c).replace("|", r"\|")
    return _tabela([esc(c) for c in cab], [[esc(c) for c in l] for l in corpo])


def razao(a, b):
    return a / b if a is not None and b not in (None, 0) else None


def gmean_pct(razoes):
    """Média geométrica de (1 + r) − 1, em %, sobre r = opt_Γ/opt_det − 1."""
    if not razoes:
        return None
    return (math.exp(sum(math.log(x) for x in razoes) / len(razoes)) - 1) * 100


# --------------------------------------------------------------------------
# 1. Artigo: leitura e conferência das linhas "av" (SPEC-003 §2.8)
# --------------------------------------------------------------------------

def ler_artigo(caminho):
    with open(caminho, encoding="utf-8") as fh:
        return json.load(fh)


def intervalo(v):
    """Intervalo representado por um valor impresso com d casas decimais."""
    s = repr(float(v))
    d = 0 if s.endswith(".0") else len(s.split(".")[1])
    meio = 0.5 * 10 ** -d
    return v - meio, v + meio


def conferir_av(ref):
    """Para as Tabelas 3 e 4, compara a média das linhas por |K| com a linha "av".

    Cada valor publicado é um intervalo de arredondamento; a linha passa se o
    intervalo da média intersecta o intervalo do "av".
    """
    resultado = []
    for chave in ("tabela3_tempos_n20", "tabela4_tempos"):
        grupos = defaultdict(dict)
        for r in ref[chave]["linhas"]:
            grupos[(r["n"], r["formulacao"], r["nivel"])][r["k"]] = r["valor"]
        for (n, form, nivel), por_k in sorted(grupos.items()):
            ks = [k for k in por_k if k != "av"]
            lo = sum(intervalo(por_k[k])[0] for k in ks) / len(ks)
            hi = sum(intervalo(por_k[k])[1] for k in ks) / len(ks)
            alo, ahi = intervalo(por_k["av"])
            ok = lo <= ahi and alo <= hi
            resultado.append({"tabela": chave, "n": n, "formulacao": form, "nivel": nivel,
                              "media": sum(por_k[k] for k in ks) / len(ks),
                              "av": por_k["av"], "ok": ok})
    return resultado


def artigo_por(ref, chave, **filtro):
    """{(n, k, nivel, formulacao): valor} das linhas que casam com o filtro."""
    out = {}
    for r in ref[chave]["linhas"]:
        if all(r.get(c) == v for c, v in filtro.items()):
            out[(r["n"], r.get("k"), r["nivel"], r.get("formulacao"))] = r
    return out


# --------------------------------------------------------------------------
# 2. Nossos números, recalculados do CSV
# --------------------------------------------------------------------------

def nossos_numeros(linhas):
    cen, cort = defaultdict(list), defaultdict(list)
    tempos = defaultdict(list)
    opt, info = {}, {}
    box_inviavel = defaultdict(int)
    for r in linhas:
        n, k, g, form = r["n_cargas"], r["n_navios"], r["gama"], r["formulacao"]
        info[r["instancia"]] = (n, k)
        if r["status"] in ("OPTIMAL", "TIME_LIMIT"):
            if form == "ri" and g != "0":
                cen[(n, g)].append(float(r["cenarios_gerados"]))
            if form == "pi":
                cort[(n, g)].append(float(r["cortes_gerados"]))
        res = r["status"] in RESOLVIDO
        t = float(r["tempo_s"]) if (r["tempo_s"] and res) else TEMPO_LIM
        tempos[(n, k, form, g)].append((t, res))
        if r["status"] == "OPTIMAL":
            opt[(r["instancia"], g)] = float(r["valor_fo"])
        if g == "box" and form == "ri" and r["status"] == "INFEASIBLE":
            box_inviavel[(n, k)] += 1

    ns = sorted({v[0] for v in info.values()})
    ks_de = {n: sorted({v[1] for v in info.values() if v[0] == n}) for n in ns}

    tempo = {}
    for n in ns:
        for k in ks_de[n] + ["av"]:
            kk = ks_de[n] if k == "av" else [k]
            for form in ("ri", "pi"):
                for g in GAMAS:
                    lista = [e for x in kk for e in tempos[(n, x, form, g)]]
                    if lista:
                        tempo[(n, k, form, g)] = (media([t for t, _ in lista]),
                                                  sum(not s for _, s in lista))

    prot, prot_n, prot_inst = {}, {}, {}
    for n in ns:
        for k in ks_de[n] + ["av"]:
            grupo = [i for i, v in info.items() if v[0] == n and (k == "av" or v[1] == k)]
            base = [i for i in grupo if all((i, g) in opt for g in GAMAS[:4])]
            box = [i for i in base if (i, "box") in opt]
            for g in GAMAS[1:]:
                insts = box if g == "box" else base
                prot[(n, k, g)] = gmean_pct([opt[(i, g)] / opt[(i, "0")] for i in insts])
                prot_n[(n, k, g)] = len(insts)
            prot_inst[(n, k)] = base
    return {"ns": ns, "ks_de": ks_de, "info": info, "opt": opt,
            "cen": {key: media(v) for key, v in cen.items()},
            "cort": {key: media(v) for key, v in cort.items()},
            "tempo": tempo, "prot": prot, "prot_n": prot_n,
            "box_inviavel": box_inviavel}


def contagens_cenarios():
    """Contagem analítica ext/diag/dom por instância (mesma de tabelas_artigo.py)."""
    out = {}
    for arq in sorted(glob.glob(os.path.join("dados", "inst_*.json"))):
        inst = rc.carregar_instancia(arq)
        out[inst.nome] = {g: rc.contagem_cenarios(inst, g) for g in (1, 2)}
    return out


# --------------------------------------------------------------------------
# 3. Consistência interna com resultados/tabelas.md (SPEC-003 §7)
# --------------------------------------------------------------------------

def tabelas_md(caminho):
    """{título da seção: [linhas de células]} de um markdown com tabelas."""
    secoes, atual = {}, None
    with open(caminho, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if ln.startswith("## "):
                atual = ln[3:]
                secoes[atual] = []
            elif atual and ln.startswith("|") and not ln.startswith("|:"):
                celulas = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip("|"))]
                secoes[atual].append(celulas)
    return secoes


def conferir_tabelas_md(nos, caminho):
    """Compara nossos números (recalculados) com os já publicados em tabelas.md."""
    secoes = tabelas_md(caminho)
    problemas = []

    def secao(prefixo):
        for t, linhas in secoes.items():
            if t.startswith(prefixo):
                return linhas
        problemas.append(f"seção '{prefixo}' não encontrada em {caminho}")
        return []

    def checar(onde, esperado, achado):
        if esperado != achado:
            problemas.append(f"{onde}: recalculado {esperado!r} × tabelas.md {achado!r}")

    for nome, campo, gamas in (("Tabela 1", "cen", GAMAS[1:]), ("Tabela 2", "cort", GAMAS)):
        for row in secao(nome)[1:]:
            n = int(row[0])
            for g, cel in zip(gamas, row[1:]):
                checar(f"{nome} |C|={n} Γ={g}", f(nos[campo].get((n, g))), cel)

    for row in secao("Tabelas 3 e 4")[1:]:
        n, k = int(row[0]), (row[1] if row[1] == "av" else int(row[1]))
        cols = [(form, g) for form in ("ri", "pi") for g in GAMAS]
        for (form, g), cel in zip(cols, row[2:]):
            t, nr = nos["tempo"][(n, k, form, g)]
            esperado = f(t, 3) + (f" ({nr})" if nr else "")
            checar(f"Tempos |C|={n} |K|={k} {form} Γ={g}", esperado, cel)

    for row in secao("Tabela 5")[1:]:
        n, k = int(row[0]), (row[1] if row[1] == "av" else int(row[1]))
        for g, cel in zip(GAMAS[1:], row[2:6]):
            v = nos["prot"][(n, k, g)]
            esperado = "—" if v is None else f"{v:.2f} ({nos['prot_n'][(n, k, g)]})"
            checar(f"Tabela 5 |C|={n} |K|={k} Γ={g}", esperado, cel)
    return problemas


# --------------------------------------------------------------------------
# 4. Hipóteses H1–H6 (SPEC-003 §4)
# --------------------------------------------------------------------------

def hipoteses(nos, ref, cont):
    H = []
    art_t1 = artigo_por(ref, "tabela1_cenarios_ri")
    art_t2 = artigo_por(ref, "tabela2_cortes_pi")
    art_t3 = artigo_por(ref, "tabela3_tempos_n20", k="av")
    art_t5 = artigo_por(ref, "tabela5_protecao", k="av")
    ilu = ref["ilustracao_cenarios"]

    # H1 — cenários gerados ÷ cenários após dominância (Γ = 2)
    linhas = []
    todas = []
    for n in nos["ns"]:
        doms = [c[2]["dominancia"] for nome, c in cont.items() if nos["info"].get(nome, (0,))[0] == n]
        dom = media(doms)
        r = razao(nos["cen"].get((n, "2")), dom)
        todas.append(r)
        linhas.append([f"nosso |C|={n}", f(nos["cen"].get((n, "2"))), sci(dom), f"{r:.2e}"])
    ra = art_t1[(20, None, "mid", "ri")]["valor"] / ilu["gama_2"]["dom"]
    linhas.append(["artigo |N|=20 (Mid, Γ=3; dom de Γ=2)",
                   f(art_t1[(20, None, "mid", "ri")]["valor"]), sci(ilu["gama_2"]["dom"]), f"{ra:.2e}"])
    ver = "Confirma" if all(x < 0.01 for x in todas) else "Diverge"
    H.append(("H1", "A (T-RI) gera pouquíssimos cenários em relação ao total reduzido",
              ["origem", "cenários gerados (Γ=2)", "|dom| Γ=2", "razão"], linhas,
              ver, "regra: razão < 1 % em todos os grupos de cargas"))

    # H2 — cortes da PI ÷ cenários da RI
    linhas, sinais = [], []
    for n in nos["ns"]:
        rs = [razao(nos["cort"].get((n, g)), nos["cen"].get((n, g))) for g in GAMAS[1:4]]
        sinais += [x > 1 for x in rs if x is not None]
        linhas.append([f"nosso |C|={n}"] + [f(x) for x in rs])
    for n in ref["protocolo"]["cargas"]:
        rs = [art_t2[(n, None, nv, "pi")]["valor"] / art_t1[(n, None, nv, "ri")]["valor"]
              for nv in ("low", "mid", "high")]
        linhas.append([f"artigo |N|={n}"] + [f(x, 0) for x in rs])
    if all(sinais):
        ver = "Confirma"
    elif not any(sinais):
        ver = "Diverge"
    else:
        ver = f"Inconclusivo ({sum(sinais)} de {len(sinais)} células > 1)"
    H.append(("H2", "A (T-PI) gera muito mais cortes do que a (T-RI) gera cenários",
              ["origem", "Low", "Mid", "High"], linhas, ver,
              "regra: razão cortes ÷ cenários > 1 em todas as células com Γ ≥ 1"))

    # H3 — t_RI ÷ t_PI em Γ = 0 e Γ > 0 (|C| = 15 contra a Tabela 3, |N| = 20)
    linhas = []
    n = max(nos["ns"])
    for k in nos["ks_de"][n] + ["av"]:
        rs = [razao(nos["tempo"][(n, k, "ri", g)][0], nos["tempo"][(n, k, "pi", g)][0])
              for g in GAMAS[:4]]
        linhas.append([f"nosso |C|={n} |K|={k}"] + [f(x) for x in rs])
    for k in (1, 3, 5, "av"):
        a3 = artigo_por(ref, "tabela3_tempos_n20", k=k)
        rs = [a3[(20, k, nv, "ri")]["valor"] / a3[(20, k, nv, "pi")]["valor"]
              for nv in ("det", "low", "mid", "high")]
        linhas.append([f"artigo |N|=20 |K|={k}"] + [f(x) for x in rs])
    av = [razao(nos["tempo"][(n, "av", "ri", g)][0], nos["tempo"][(n, "av", "pi", g)][0])
          for g in GAMAS[:4]]
    ok = av[0] < 1 and all(x > 1 for x in av[1:])
    ver = "Confirma" if ok else "Diverge"
    H.append(("H3", "A (T-RI) é mais rápida que a (T-PI) no determinístico e mais lenta com Γ > 0",
              ["origem", "Det", "Low", "Mid", "High"], linhas, ver,
              f"regra: na linha av de |C|={n}, razão t_RI/t_PI < 1 em Det e > 1 em Low, Mid e High. "
              f"Só |C|={n} entra no veredito: nos grupos menores os tempos médios ficam abaixo de "
              f"{RUIDO_S} s e são dominados pelo overhead do solver"))

    # H4 — crescimento do tempo com Γ, por formulação
    linhas = []
    for n in nos["ns"]:
        ri = razao(nos["tempo"][(n, "av", "ri", "3")][0], nos["tempo"][(n, "av", "ri", "0")][0])
        pi = razao(nos["tempo"][(n, "av", "pi", "3")][0], nos["tempo"][(n, "av", "pi", "0")][0])
        linhas.append([f"nosso |C|={n}", f(ri), f(pi)])
    ri = art_t3[(20, "av", "high", "ri")]["valor"] / art_t3[(20, "av", "det", "ri")]["valor"]
    pi = art_t3[(20, "av", "high", "pi")]["valor"] / art_t3[(20, "av", "det", "pi")]["valor"]
    linhas.append(["artigo |N|=20 (Tab. 3)", f(ri), f(pi)])
    for na in (30, 40, 50):
        a4 = artigo_por(ref, "tabela4_tempos", k="av")
        ri = a4[(na, "av", "high", "ri")]["valor"] / a4[(na, "av", "det", "ri")]["valor"]
        pi = a4[(na, "av", "high", "pi")]["valor"] / a4[(na, "av", "det", "pi")]["valor"]
        linhas.append([f"artigo |N|={na} (Tab. 4)", f(ri), f(pi)])
    n = max(nos["ns"])
    ri_n = razao(nos["tempo"][(n, "av", "ri", "3")][0], nos["tempo"][(n, "av", "ri", "0")][0])
    pi_n = razao(nos["tempo"][(n, "av", "pi", "3")][0], nos["tempo"][(n, "av", "pi", "0")][0])
    ver = "Confirma" if ri_n > 2 * pi_n else "Diverge"
    H.append(("H4", "O tempo da (T-RI) cresce com Γ; o da (T-PI) quase não muda",
              ["origem", "RI: t(High)/t(Det)", "PI: t(High)/t(Det)"], linhas, ver,
              f"regra: em |C|={n}, o crescimento da RI é mais que o dobro do da PI"))

    # H5 — custo da proteção pequeno e saturando entre Mid e High
    linhas, ok, excluidos = [], True, []
    for n in nos["ns"]:
        low, mid, high = (nos["prot"][(n, "av", g)] for g in ("1", "2", "3"))
        ninst = nos["prot_n"][(n, "av", "1")]
        sat = (high - mid) <= (mid - low)
        linhas.append([f"nosso |C|={n} ({ninst} inst.)", f(low), f(mid), f(high),
                       "sim" if sat else "não"])
        if ninst < 3:
            excluidos.append(n)
        else:
            ok = ok and sat and high <= 5.0
    for na in (30, 40, 50):
        low, mid, high = (art_t5[(na, "av", nv, None)]["valor"] for nv in ("low", "mid", "high"))
        linhas.append([f"artigo |N|={na}", f(low), f(mid), f(high),
                       "sim" if (high - mid) <= (mid - low) else "não"])
    ver = "Confirma" if ok else "Diverge"
    nota = ("regra: em cada grupo com ≥ 3 instâncias, custo em High ≤ 5 % e "
            "(High − Mid) ≤ (Mid − Low)")
    if excluidos:
        nota += f"; fora do veredito por ter 1 instância só: |C| = {', '.join(map(str, excluidos))}"
    H.append(("H5", "O custo da proteção é pequeno e satura entre Mid e High",
              ["origem", "Low (%)", "Mid (%)", "High (%)", "satura?"], linhas, ver, nota))

    # H6 — Box ≈ High
    dif = []
    for (i, g), v in nos["opt"].items():
        if g == "box" and (i, "3") in nos["opt"] and (i, "0") in nos["opt"]:
            base = nos["opt"][(i, "0")]
            dif.append((v - nos["opt"][(i, "3")]) / base * 100)
    n_inv = sum(nos["box_inviavel"].values())
    n_inst = len(nos["info"])
    art_dif = []
    for r in ref["tabela5_protecao"]["linhas"]:
        if r["nivel"] == "box":
            hi = artigo_por(ref, "tabela5_protecao", n=r["n"], k=r["k"], nivel="high")
            art_dif.append(r["valor"] - next(iter(hi.values()))["valor"])
    linhas = [["nosso", f"{len(dif)} de {n_inst}", f(media(dif)), f(max(dif) if dif else None),
               f"{n_inv} de {n_inst}"],
              ["artigo", "todas", f(media(art_dif)), f(max(art_dif)), "0"]]
    ver = ("Confirma" if n_inv == 0 and dif and max(dif) <= 0.5 else
           "Diverge" if n_inv > 0 else "Inconclusivo")
    H.append(("H6", "Box ≈ High: vale resolver o Box quando a proteção é alta",
              ["origem", "inst. com Box viável", "Box − High médio (p.p.)",
               "Box − High máximo (p.p.)", "Box inviável"], linhas, ver,
              "regra: Confirma se nenhum Box for inviável e Box − High ≤ 0,5 p.p. em todas; "
              "nas nossas linhas, High = Γ = 3 e a diferença é relativa ao custo determinístico"))
    return H


# --------------------------------------------------------------------------
# 5. Markdown
# --------------------------------------------------------------------------

def gerar_md(nos, ref, cont, av, H, problemas_md, saida):
    md = ["# Comparação com Agra et al. (2013)", "",
          "Gerado por `comparar_artigo.py` a partir de `resultados/experimentos.csv` e de "
          "`referencia/agra2013.json` (SPEC-003). A comparação é **qualitativa**: as nossas "
          "instâncias têm 5 a 15 cargas e as do artigo 20 a 50; o solver e o hardware também "
          "são outros (SPEC-003 §3).", "",
          "Correspondência de níveis: Det = Γ 0; Low = Γ 1 (igual ao artigo); "
          "Mid = nosso Γ 2 (artigo: 3 a 6); High = nosso Γ 3 (artigo: 5 a 11); Box.", ""]

    # conferência da transcrição
    falhas = [x for x in av if not x["ok"]]
    md += ["## Conferência da transcrição (linhas \"av\" das Tabelas 3 e 4)", "",
           f"{len(av)} linhas \"av\" conferidas contra a média das linhas por |K|, "
           f"considerando o arredondamento de cada valor impresso: "
           f"{len(av) - len(falhas)} batem, {len(falhas)} não batem.", ""]
    if falhas:
        md += ["As divergências abaixo existem no próprio artigo (o texto do PDF foi conferido):", ""]
        md += tabela(["tabela", "|N|", "formulação", "nível", "média das linhas", "av publicado"],
                     [[x["tabela"], x["n"], x["formulacao"].upper(), ROTULO[x["nivel"]],
                       f(x["media"]), f(x["av"], 1)] for x in falhas])
        md += [""]
    md += ["A linha \"av\" da Tabela 5 não é a média aritmética das linhas (é a média geométrica "
           "sobre as instâncias) e por isso não é conferida.", ""]

    # consistência interna
    md += ["## Consistência com `resultados/tabelas.md`", "",
           "Os nossos números abaixo foram recalculados do CSV e comparados célula a célula com "
           "`tabelas.md`: " + ("**nenhuma diferença**." if not problemas_md else
                               f"**{len(problemas_md)} diferenças** (ver saída do script)."), ""]

    # redução de cenários
    md += ["## Redução do número de cenários (ilustração da §5.3)", "",
           "Médias das instâncias com 3 navios, para comparar com a instância do artigo "
           "(20 nós, 3 navios).", ""]
    corpo = []
    for n in nos["ns"]:
        cs = [c for nome, c in cont.items() if nos["info"].get(nome) == (n, 3)]
        if not cs:
            continue
        corpo.append([f"nosso |C|={n}, |K|=3"] +
                     [sci(media([c[g][campo] for c in cs])) for g, campo in
                      ((1, "ext"), (1, "diag"), (2, "ext"), (2, "diag"), (2, "dominancia"))])
    ilu = ref["ilustracao_cenarios"]
    corpo.append(["artigo |N|=20, |K|=3", sci(ilu["gama_1"]["ext"]), sci(ilu["gama_1"]["diag"]),
                  sci(ilu["gama_2"]["ext"]), sci(ilu["gama_2"]["diag"]), sci(ilu["gama_2"]["dom"])])
    md += tabela(["origem", "ext Γ=1", "diag Γ=1", "ext Γ=2", "diag Γ=2", "dom Γ=2"], corpo) + [""]

    # Tabelas 1 e 2 lado a lado
    t1 = artigo_por(ref, "tabela1_cenarios_ri")
    t2 = artigo_por(ref, "tabela2_cortes_pi")
    md += ["## Tabela 1 — Cenários gerados pela (T-RI)", ""]
    corpo = [[f"nosso |C|={n}"] + [f(nos["cen"].get((n, g))) for g in GAMAS[1:4]] for n in nos["ns"]]
    corpo += [[f"artigo |N|={n}"] + [f(t1[(n, None, nv, "ri")]["valor"])
                                     for nv in ("low", "mid", "high")] for n in ref["protocolo"]["cargas"]]
    md += tabela(["origem", "Low", "Mid", "High"], corpo) + [""]
    md += ["## Tabela 2 — Cortes gerados pela (T-PI)", "",
           "Os nossos cortes são desigualdades de caminho (26) só em soluções inteiras; os do "
           "artigo são de torneio, separados também em soluções fracionárias.", ""]
    corpo = [[f"nosso |C|={n}"] + [f(nos["cort"].get((n, g))) for g in GAMAS[:4]] for n in nos["ns"]]
    corpo += [[f"artigo |N|={n}"] + [f(t2[(n, None, nv, "pi")]["valor"], 0)
                                     for nv in ("det", "low", "mid", "high")]
              for n in ref["protocolo"]["cargas"]]
    md += tabela(["origem", "Det", "Low", "Mid", "High"], corpo) + [""]

    # Tempos
    md += ["## Tabelas 3 e 4 — Tempo médio (s)", "",
           f"Nosso grupo de {max(nos['ns'])} cargas ao lado da Tabela 3 (|N| = 20), e as linhas "
           "\"av\" de cada grupo ao lado das da Tabela 4. Entre parênteses, execuções não "
           "resolvidas no limite de tempo.", ""]

    def tcel(t, nr, casas=None):
        txt = f"{t:g}" if casas is None else f(t, casas)      # artigo: como publicado
        return txt + (f" ({nr})" if nr else "")

    def nossa(nn, k):
        return [f"nosso |C|={nn}", k] + [tcel(*nos["tempo"][(nn, k, form, g)], 3)
                                         for form in ("ri", "pi") for g in GAMAS[:4]]

    n = max(nos["ns"])
    corpo = [nossa(n, k) for k in nos["ks_de"][n] + ["av"]]
    corpo += [nossa(nn, "av") for nn in nos["ns"][:-1]]
    for chave, nn, ks in (("tabela3_tempos_n20", [20], (1, 3, 5, "av")),
                          ("tabela4_tempos", [30, 40, 50], ("av",))):
        for na in nn:
            for k in ks:
                a = artigo_por(ref, chave, n=na, k=k)
                corpo.append([f"artigo |N|={na}", k] +
                             [tcel(a[(na, k, nv, form)]["valor"], a[(na, k, nv, form)]["nao_resolvidas"])
                              for form in ("ri", "pi") for nv in ("det", "low", "mid", "high")])
    cab = ["origem", "|K|"] + [f"{form.upper()} {ROTULO[nv]}" for form in ("ri", "pi")
                               for nv in ("det", "low", "mid", "high")]
    md += tabela(cab, corpo) + [""]

    # Tabela 5
    t5 = artigo_por(ref, "tabela5_protecao")
    md += ["## Tabela 5 — Custo da proteção (% sobre o determinístico)", "",
           "Média geométrica; entre parênteses, nº de instâncias usadas (nosso).", ""]
    corpo = []
    for n in nos["ns"]:
        for k in nos["ks_de"][n] + ["av"]:
            corpo.append([f"nosso |C|={n}", k] +
                         [("—" if nos["prot"][(n, k, g)] is None else
                           f"{nos['prot'][(n, k, g)]:.2f} ({nos['prot_n'][(n, k, g)]})")
                          for g in GAMAS[1:]])
    for (na, k, nv, _), r in t5.items():
        if nv == "low":
            corpo.append([f"artigo |N|={na}", k] + [f(t5[(na, k, x, None)]["valor"])
                                                    for x in ("low", "mid", "high", "box")])
    md += tabela(["origem", "|K|", "Low", "Mid", "High", "Box"], corpo) + [""]

    # Hipóteses
    md += ["## Hipóteses do artigo (§5.3)", "",
           "| # | afirmação | veredito |", "|:--|:--|:--|"]
    md += [f"| {h} | {txt} | **{ver}** |" for h, txt, _, _, ver, _ in H] + [""]
    for h, txt, cab, corpo, ver, nota in H:
        md += [f"### {h} — {txt}", "", f"**Veredito: {ver}.** {nota[0].upper() + nota[1:]}.", ""]
        md += tabela(cab, corpo) + [""]

    # Figuras
    md += ["## Figuras", "",
           "Em `resultados/figuras/`:", "",
           "* `f1_custo_protecao.png` — custo da proteção por nível (nosso × artigo);",
           "* `f2_tempo_ri_pi.png` — tempo médio RI × PI por nível (nosso × artigo);",
           "* `f3_cenarios_cortes.png` — cenários da RI e cortes da PI por nível;",
           "* `f4_reducao_cenarios.png` — redução ext → diag → dom (Γ = 2);",
           f"* `f5_rotas_{INST_EXEMPLO}.png` — solução ótima com Γ = 0 e com Γ = 3.", ""]

    # Discussão
    disc = os.path.join("referencia", "discussao.md")
    md += ["## Discussão", ""]
    if os.path.exists(disc):
        with open(disc, encoding="utf-8") as fh:
            md += [fh.read().rstrip("\n")]
    else:
        md += ["*(a redigir em `referencia/discussao.md`)*"]

    with open(saida, "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")


# --------------------------------------------------------------------------
# 6. Figuras
# --------------------------------------------------------------------------

def gerar_figuras(nos, ref, cont, pasta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    import visualizar_instancia as vi          # também aplica o estilo (rcParams)

    os.makedirs(pasta, exist_ok=True)
    # Paleta categórica de referência da skill dataviz (ordem fixa, validada p/ pares adjacentes)
    SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
    COR_FORM = {"ri": SERIES[0], "pi": SERIES[1]}
    X = {nv: i for i, nv in enumerate(NIVEIS)}

    def estilo(ax, titulo, ylabel, log=False):
        ax.set_title(titulo, loc="left", fontsize=11)
        ax.set_ylabel(ylabel)
        ax.set_xticks(range(len(NIVEIS)))
        ax.set_xticklabels([ROTULO[nv] for nv in NIVEIS])
        ax.set_xlim(-0.4, len(NIVEIS) - 0.4)
        ax.grid(axis="y", color=vi.GRADE, linewidth=0.6)
        ax.set_axisbelow(True)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        if log:
            ax.set_yscale("log")

    def serie(ax, pontos, cor, rotulo, rot_direto=False):
        """pontos: {nível: valor}. Det..High em linha cheia; Box ligado por pontilhado."""
        cheio = [(X[nv], v) for nv, v in pontos.items() if nv != "box" and v is not None]
        if cheio:
            xs, ys = zip(*cheio)
            ax.plot(xs, ys, color=cor, lw=2, marker="o", ms=8, mec=vi.FUNDO, mew=2, zorder=3)
        if pontos.get("box") is not None and pontos.get("high") is not None:
            ax.plot([X["high"], X["box"]], [pontos["high"], pontos["box"]], color=cor, lw=1.5,
                    ls=(0, (2, 2)), zorder=2)
            ax.plot(X["box"], pontos["box"], color=cor, marker="D", ms=8, mec=vi.FUNDO, mew=2, zorder=3)
        if rot_direto and cheio:
            ax.annotate(rotulo, (cheio[-1][0], cheio[-1][1]), xytext=(-6, 8),
                        textcoords="offset points", fontsize=8.5, color=vi.TEXTO_2, ha="right")

    def legenda(ax, itens, titulo=None):
        hs = [Line2D([], [], color=c, lw=2, marker="o", ms=7, label=r) for r, c in itens]
        ax.legend(handles=hs, title=titulo, frameon=False, fontsize=8.5, title_fontsize=8.5,
                  loc="best")

    rodape_niveis = ("Níveis — nosso: Det = Γ0, Low = Γ1, Mid = Γ2, High = Γ3.  "
                     "Artigo: Low = Γ1, Mid = 3+(|N|−20)/10, High = 5+(|N|−20)/5.")

    # F1 — custo da proteção
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    itens = []
    for i, n in enumerate(nos["ns"]):
        pts = {"det": 0.0, **{NIVEL_DE_GAMA[g]: nos["prot"][(n, "av", g)] for g in GAMAS[1:]}}
        rot = f"{n} cargas" + (" (1 inst.)" if nos["prot_n"][(n, "av", "1")] < 3 else "")
        serie(a1, pts, SERIES[i], rot)
        itens.append((rot, SERIES[i]))
    legenda(a1, itens, "|C|")
    t5 = artigo_por(ref, "tabela5_protecao", k="av")
    itens = []
    for i, na in enumerate((30, 40, 50)):
        pts = {"det": 0.0, **{nv: t5[(na, "av", nv, None)]["valor"] for nv in ("low", "mid", "high", "box")}}
        serie(a2, pts, SERIES[i], f"{na} cargas")
        itens.append((f"{na} cargas", SERIES[i]))
    legenda(a2, itens, "|N|")
    estilo(a1, "Nosso (média geométrica, linha av)", "custo da proteção (% sobre Det)")
    estilo(a2, "Agra et al. (2013), Tabela 5", "")
    a2.tick_params(labelleft=True)
    fig.suptitle("Custo da proteção por nível de incerteza", x=0.01, ha="left", fontsize=13)
    fig.text(0.01, 0.01, rodape_niveis + "  Losango: Box (só instâncias com Box viável).",
             fontsize=8, color=vi.TEXTO_2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(os.path.join(pasta, "f1_custo_protecao.png"), dpi=200)
    plt.close(fig)

    # F2 — tempo RI × PI
    n = max(nos["ns"])
    a3 = artigo_por(ref, "tabela3_tempos_n20", k="av")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8))
    for form in ("ri", "pi"):
        pts = {NIVEL_DE_GAMA[g]: nos["tempo"][(n, "av", form, g)][0] for g in GAMAS}
        serie(a1, pts, COR_FORM[form], f"(T-{form.upper()})")
        pts = {nv: a3[(20, "av", nv, form)]["valor"] for nv in ("det", "low", "mid", "high")}
        serie(a2, pts, COR_FORM[form], f"(T-{form.upper()})")
    for ax in (a1, a2):
        legenda(ax, [("(T-RI)", COR_FORM["ri"]), ("(T-PI)", COR_FORM["pi"])])
    estilo(a1, f"Nosso: {n} cargas, média de |K| = 1, 2, 3", "tempo médio (s, escala log)", log=True)
    estilo(a2, "Agra et al. (2013), Tabela 3: 20 cargas, linha av", "tempo médio (s, escala log)", log=True)
    fig.suptitle("Tempo de solução: (T-RI) × (T-PI)", x=0.01, ha="left", fontsize=13)
    fig.text(0.01, 0.01, rodape_niveis + "  Nosso: Gurobi 13, 1 thread. Artigo: Xpress, Core i5.",
             fontsize=8, color=vi.TEXTO_2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(os.path.join(pasta, "f2_tempo_ri_pi.png"), dpi=200)
    plt.close(fig)

    # F3 — cenários (RI) e cortes (PI): small multiples 2 × 2
    t1 = artigo_por(ref, "tabela1_cenarios_ri")
    t2 = artigo_por(ref, "tabela2_cortes_pi")
    fig, axs = plt.subplots(2, 2, figsize=(12, 8.4))
    for i, nn in enumerate(nos["ns"]):
        serie(axs[0][0], {NIVEL_DE_GAMA[g]: nos["cen"].get((nn, g)) for g in GAMAS[1:]},
              SERIES[i], f"{nn}", rot_direto=False)
        serie(axs[0][1], {NIVEL_DE_GAMA[g]: nos["cort"].get((nn, g)) for g in GAMAS},
              SERIES[i], f"{nn}", rot_direto=False)
    for i, na in enumerate(ref["protocolo"]["cargas"]):
        serie(axs[1][0], {nv: t1[(na, None, nv, "ri")]["valor"] for nv in ("low", "mid", "high")},
              SERIES[i], f"{na}", rot_direto=False)
        serie(axs[1][1], {nv: t2[(na, None, nv, "pi")]["valor"] for nv in ("det", "low", "mid", "high")},
              SERIES[i], f"{na}", rot_direto=False)
    estilo(axs[0][0], "Nosso — cenários gerados pela (T-RI)", "média por instância")
    estilo(axs[0][1], "Nosso — cortes gerados pela (T-PI)", "média por instância")
    estilo(axs[1][0], "Agra et al. — cenários (Tabela 1)", "média (escala log)", log=True)
    estilo(axs[1][1], "Agra et al. — cortes de torneio (Tabela 2)", "média (escala log)", log=True)
    for ax in axs[0]:
        legenda(ax, [(f"{nn} cargas", SERIES[i]) for i, nn in enumerate(nos["ns"])], "|C|")
    for ax in axs[1]:
        legenda(ax, [(f"{na} cargas", SERIES[i]) for i, na in enumerate(ref["protocolo"]["cargas"])], "|N|")
    fig.suptitle("Cenários da (T-RI) e cortes da (T-PI) por nível de incerteza",
                 x=0.01, ha="left", fontsize=13)
    fig.text(0.01, 0.01, rodape_niveis + "  Escalas diferentes: nosso em escala linear, artigo em log.",
             fontsize=8, color=vi.TEXTO_2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(os.path.join(pasta, "f3_cenarios_cortes.png"), dpi=200)
    plt.close(fig)

    # F4 — redução de cenários, Γ = 2, instâncias com 3 navios
    grupos, valores = [], []
    for nn in nos["ns"]:
        cs = [c for nome, c in cont.items() if nos["info"].get(nome) == (nn, 3)]
        if cs:
            grupos.append(f"nosso\n{nn} cargas, 3 navios")
            valores.append([media([c[2][campo] for c in cs]) for campo in ("ext", "diag", "dominancia")])
    ilu = ref["ilustracao_cenarios"]["gama_2"]
    grupos.append("Agra et al.\n20 cargas, 3 navios")
    valores.append([ilu["ext"], ilu["diag"], ilu["dom"]])
    fig, ax = plt.subplots(figsize=(11, 5))
    larg = 0.26
    nomes = ["ext(T_Γ) — sem redução", "diagonal (Prop. 4)", "após dominância (Prop. 3)"]
    for j in range(3):
        xs = [i + (j - 1) * (larg + 0.02) for i in range(len(grupos))]
        ys = [v[j] for v in valores]
        ax.bar(xs, ys, width=larg, color=SERIES[j], label=nomes[j], zorder=2)
        for x, y in zip(xs, ys):
            ax.annotate(f"{y:.1e}", (x, y), xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=7.5, color=vi.TEXTO_2)
    ax.set_yscale("log")
    ax.set_xticks(range(len(grupos)))
    ax.set_xticklabels(grupos)
    ax.set_ylabel("nº de cenários (escala log)")
    ax.grid(axis="y", color=vi.GRADE, linewidth=0.6)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.set_title("Redução do número de cenários com Γ = 2", loc="left", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(pasta, "f4_reducao_cenarios.png"), dpi=200)
    plt.close(fig)

    # F5 — rotas ótimas Γ = 0 × Γ = 3 (reaproveita visualizar_instancia.py)
    with open(os.path.join("dados", INST_EXEMPLO + ".json"), encoding="utf-8") as fh:
        inst = json.load(fh)
    arcos = vi.indexar_arcos(inst)
    sols = {}
    for g in ("0", "3"):
        with open(os.path.join("resultados", "solucoes", f"{INST_EXEMPLO}_ri_g{g}.json"),
                  encoding="utf-8") as fh:
            sol = json.load(fh)
        copia = copy.deepcopy(inst)
        copia["plano_referencia"] = sol["rotas"]
        custo = sum(arcos[(r["navio"], str(de), str(para))]["custo"]
                    for r in sol["rotas"] if r["sequencia"]
                    for de, para in zip(["o"] + r["sequencia"], r["sequencia"] + ["d"]))
        # rotas vazias: navio parado (o → d)
        custo += sum(arcos[(r["navio"], "o", "d")]["custo"] for r in sol["rotas"]
                     if not r["sequencia"] and (r["navio"], "o", "d") in arcos)
        if abs(custo - sol["valor_fo"]) > 1e-3 * max(1.0, abs(sol["valor_fo"])):
            raise SystemExit(f"F5: custo recalculado {custo:.3f} ≠ valor_fo {sol['valor_fo']} (Γ={g})")
        sols[g] = (copia, sol["valor_fo"])

    ncar = len(inst["cargas"])
    fig, axs = plt.subplots(2, 2, figsize=(19, 8.5 + 0.28 * ncar),
                            gridspec_kw={"height_ratios": [1.35, max(0.6, 0.12 * ncar)]})
    for col, g in enumerate(("0", "3")):
        copia, fo = sols[g]
        vi.desenhar_mapa(axs[0][col], copia)
        axs[0][col].set_title(f"Solução ótima com Γ = {g}: custo {fo:.1f} kUSD", loc="left", fontsize=11)
        cheg = vi.chegadas(copia, 3)
        vi.desenhar_janelas(axs[1][col], copia, cheg, 3)
        axs[1][col].set_title(f"Rota ótima de Γ = {g} sob até 3 atrasos por navio",
                              loc="left", fontsize=11)
    xmin = min(ax.get_xlim()[0] for ax in axs[1])
    xmax = max(ax.get_xlim()[1] for ax in axs[1])
    for ax in axs[1]:
        ax.set_xlim(xmin, xmax)
    p = inst["parametros"]
    fo0, fo3 = sols["0"][1], sols["3"][1]
    fig.suptitle(f"{INST_EXEMPLO}  ·  {p['cargas']} cargas, {p['navios']} navios  ·  "
                 f"custo da proteção com Γ = 3: {(fo3 / fo0 - 1) * 100:.1f} %",
                 x=0.01, ha="left", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(os.path.join(pasta, f"f5_rotas_{INST_EXEMPLO}.png"), dpi=200)
    plt.close(fig)


# --------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Comparação com Agra et al. (2013) — SPEC-003")
    p.add_argument("--resultados", default="resultados")
    p.add_argument("--referencia", default=os.path.join("referencia", "agra2013.json"))
    p.add_argument("--sem-figuras", action="store_true")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    ref = ler_artigo(a.referencia)
    av = conferir_av(ref)
    linhas = ler(a.resultados)
    nos = nossos_numeros(linhas)
    cont = contagens_cenarios()
    problemas = conferir_tabelas_md(nos, os.path.join(a.resultados, "tabelas.md"))
    H = hipoteses(nos, ref, cont)

    saida = os.path.join(a.resultados, "comparacao.md")
    gerar_md(nos, ref, cont, av, H, problemas, saida)
    print(f"Comparação gravada em {saida}")
    falhas = [x for x in av if not x["ok"]]
    print(f"Linhas av: {len(av) - len(falhas)}/{len(av)} batem")
    for x in falhas:
        print(f"  ≠ {x['tabela']} |N|={x['n']} {x['formulacao']} {x['nivel']}: "
              f"média {x['media']:.2f}, av {x['av']}")
    for h, _, _, _, ver, _ in H:
        print(f"{h}: {ver}")
    if not a.sem_figuras:
        pasta = os.path.join(a.resultados, "figuras")
        gerar_figuras(nos, ref, cont, pasta)
        print(f"Figuras gravadas em {pasta}/")
    if problemas:
        print(f"\n{len(problemas)} diferença(s) em relação a tabelas.md:")
        for x in problemas:
            print("  " + x)
        sys.exit(1)


if __name__ == "__main__":
    main()
