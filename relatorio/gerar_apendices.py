#!/usr/bin/env python3
"""
Gera as tabelas e listagens dos apêndices do relatório (SPEC-005, revisão 2)
a partir dos resultados, para que nenhum número seja digitado à mão.

Saídas em relatorio/gerado/:
  tab_instancias.tex   B.1  as 28 instâncias: tamanho, ótimos e status do Box
  exemplo_saida.tex    B.2  saída real do solver (resultados/solucoes/), um campo por linha
  tab_tempos.tex       C    tempos médios completos (resultados/tabelas.md)
  tab_forca_bruta.tex  C    conferência por força bruta (resultados/verificacoes.md)

Uso (da raiz do repositório):
  python relatorio/gerar_apendices.py
"""

import csv
import json
import os
import re
import sys
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "relatorio", "gerado")
INST_EXEMPLO = "inst_c05_n1_s42"
SOL_EXEMPLO = f"{INST_EXEMPLO}_ri_g2.json"
CABECALHO = "% Gerado por relatorio/gerar_apendices.py — não editar à mão.\n"


def caminho(*partes):
    return os.path.join(RAIZ, *partes)


def num(v, casas=3):
    """Número com vírgula decimal."""
    return f"{v:.{casas}f}".replace(".", ",")


def esc(txt):
    return str(txt).replace("_", r"\_").replace("%", r"\%")


def gravar(nome, conteudo):
    with open(os.path.join(SAIDA, nome), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(CABECALHO + conteudo)


def secoes_md(arquivo):
    """{título da seção ##: [linhas de células]} de um markdown com tabelas."""
    secoes, atual = {}, None
    with open(arquivo, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if ln.startswith("## "):
                atual = ln[3:]
                secoes[atual] = []
            elif atual and ln.startswith("|") and not ln.startswith("|:"):
                secoes[atual].append([c.strip() for c in re.split(r"(?<!\\)\|", ln.strip("|"))])
    return secoes


def secao(secoes, prefixo):
    for titulo, linhas in secoes.items():
        if titulo.startswith(prefixo):
            return linhas
    raise SystemExit(f"seção '{prefixo}' não encontrada")


# --------------------------------------------------------------------------

def tab_instancias():
    """B.2: uma linha por instância; confere RI = PI e conta os Box inviáveis."""
    with open(caminho("resultados", "experimentos.csv"), encoding="utf-8") as fh:
        linhas = list(csv.DictReader(fh))
    info, res = {}, defaultdict(dict)
    for r in linhas:
        info[r["instancia"]] = (int(r["n_cargas"]), int(r["n_navios"]), int(r["n_arcos"]))
        res[(r["instancia"], r["gama"])][r["formulacao"]] = (r["status"], r["valor_fo"])
    corpo, n_box_inv = [], 0
    for nome in sorted(info, key=lambda i: (info[i][0], info[i][1], i)):
        valores = {}
        for g in ("0", "3", "box"):
            ri, pi = res[(nome, g)]["ri"], res[(nome, g)]["pi"]
            if ri[0] != pi[0] or (ri[0] == "OPTIMAL" and abs(float(ri[1]) - float(pi[1])) > 1e-4 * max(1, abs(float(ri[1])))):
                raise SystemExit(f"RI ≠ PI em {nome}, Γ={g}: {ri} × {pi}")
            valores[g] = ri
        n, k, a = info[nome]
        fo0, fo3 = float(valores["0"][1]), float(valores["3"][1])
        if valores["box"][0] == "OPTIMAL":
            box = num(float(valores["box"][1]), 1)
        else:
            box, n_box_inv = "inviável", n_box_inv + 1
        corpo.append(f"{esc(nome)} & {n} & {k} & {a} & {num(fo0, 1)} & {num(fo3, 1)} & "
                     f"{num((fo3 / fo0 - 1) * 100, 2)} & {box} \\\\")
    tex = ("\\begin{tabular}{@{}lrrrrrrr@{}}\n\\toprule\n"
           "Instância & $|C|$ & $|K|$ & $|A|$ & Ótimo $\\Gamma=0$ & Ótimo $\\Gamma=3$ & "
           "Proteção (\\%) & Box \\\\\n\\midrule\n" + "\n".join(corpo) +
           "\n\\bottomrule\n\\end{tabular}\n")
    gravar("tab_instancias.tex", tex)
    return len(corpo), n_box_inv


def exemplo_saida():
    """B.2: o JSON de solução, com um campo por linha (mesmo conteúdo, menos linhas)."""
    with open(caminho("resultados", "solucoes", SOL_EXEMPLO), encoding="utf-8") as fh:
        original = json.load(fh)
    linhas = [f' "{k}": {json.dumps(v, ensure_ascii=True, separators=(", ", ": "))}'
              for k, v in original.items()]
    compacto = "{\n" + ",\n".join(linhas) + "\n}"
    if json.loads(compacto) != original:
        raise SystemExit(f"a versão compacta de {SOL_EXEMPLO} difere do original")
    gravar("exemplo_saida.tex", "\\begin{verbatim}\n" + compacto + "\n\\end{verbatim}\n")
    return compacto


def tab_tempos():
    """C: Tabelas 3 e 4 completas de resultados/tabelas.md."""
    linhas = secao(secoes_md(caminho("resultados", "tabelas.md")), "Tabelas 3 e 4")
    corpo = []
    for row in linhas[1:]:
        cel = [c.replace(".", ",") for c in row]
        if cel[1] == "av":
            cel[1] = "média"
        corpo.append(" & ".join(cel) + " \\\\" + ("\n\\midrule" if row[1] == "av" else ""))
    if corpo[-1].endswith("\n\\midrule"):
        corpo[-1] = corpo[-1][: -len("\n\\midrule")]
    gamas = ["0", "1", "2", "3", "Box"]
    tex = ("\\begin{tabular}{@{}rr" + "r" * 10 + "@{}}\n\\toprule\n"
           " & & \\multicolumn{5}{c}{(T-RI)} & \\multicolumn{5}{c}{(T-PI)} \\\\\n"
           "\\cmidrule(lr){3-7}\\cmidrule(l){8-12}\n"
           "$|C|$ & $|K|$ & " + " & ".join(f"$\\Gamma={g}$" if g != "Box" else "Box" for g in gamas * 2) +
           " \\\\\n\\midrule\n" + "\n".join(corpo) + "\n\\bottomrule\n\\end{tabular}\n")
    gravar("tab_tempos.tex", tex)
    return len(corpo)


def tab_forca_bruta():
    """C: tabela da força bruta de resultados/verificacoes.md."""
    linhas = secao(secoes_md(caminho("resultados", "verificacoes.md")), "Força bruta")
    corpo = []
    for inst, g, fb, ri, pi, ok in linhas[1:]:
        conv = lambda v: "inviável" if v == "inf" else v.replace(".", ",")
        corpo.append(f"{esc(inst)} & {g} & {conv(fb)} & {conv(ri)} & {conv(pi)} & "
                     f"{'sim' if ok == '✅' else 'NÃO'} \\\\")
    tex = ("\\begin{tabular}{@{}llrrrc@{}}\n\\toprule\n"
           "Instância & $\\Gamma$ & Força bruta & (T-RI) & (T-PI) & Confere \\\\\n\\midrule\n" +
           "\n".join(corpo) + "\n\\bottomrule\n\\end{tabular}\n")
    gravar("tab_forca_bruta.tex", tex)
    return len(corpo), sum("NÃO" in c for c in corpo)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(SAIDA, exist_ok=True)
    n_inst, n_inv = tab_instancias()
    exemplo_saida()
    n_tempos = tab_tempos()
    n_fb, fb_falhas = tab_forca_bruta()

    erros = []
    if n_inst != 28:
        erros.append(f"B.1 tem {n_inst} instâncias, esperado 28")
    if n_inv != 16:
        erros.append(f"B.1 tem {n_inv} Box inviáveis, esperado 16")
    if n_fb != 15 or fb_falhas:
        erros.append(f"força bruta: {n_fb} linhas, {fb_falhas} sem conferir")
    print(f"B.1 {n_inst} instâncias, {n_inv} com Box inviável (RI = PI conferido em Γ = 0, 3 e Box)")
    print(f"B.2 saída de {SOL_EXEMPLO} (conteúdo idêntico ao original)")
    print(f"C   {n_tempos} linhas de tempos; força bruta {n_fb} linhas, todas conferem: {not fb_falhas}")
    if erros:
        print("\n".join("ERRO: " + e for e in erros))
        sys.exit(1)
    print(f"Arquivos em {os.path.relpath(SAIDA, RAIZ)}/")


if __name__ == "__main__":
    main()
