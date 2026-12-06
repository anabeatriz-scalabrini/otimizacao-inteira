#!/usr/bin/env python3
"""
Verifica e empacota a apresentação para o Overleaf (SPEC-004).

1. Verificações estáticas de main.tex: UTF-8, chaves balanceadas, cada
   \\begin{x} com o seu \\end{x}, todas as figuras citadas existem.
2. Conferência dos números: cada número citado nos slides é procurado na
   fonte em resultados/ (lista NUMEROS abaixo).
3. Gera apresentacao/apresentacao_overleaf.zip com main.tex e figuras/*.png.

Uso (da raiz do repositório):
  python apresentacao/empacotar.py
"""

import os
import re
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "apresentacao")
TEX = os.path.join(PASTA, "main.tex")
ZIP = os.path.join(PASTA, "apresentacao_overleaf.zip")
FIGURAS = [os.path.join(RAIZ, "resultados", "figuras"), os.path.join(RAIZ, "dados", "figuras")]

# (texto como aparece no slide, arquivo-fonte, trecho que precisa existir na fonte)
NUMEROS = [
    ("280 execuções", "specs/002-solver-robusto-experimentos.md", "280 execuções em"),
    ("248 \\texttt{OPTIMAL} e 32 \\texttt{INFEASIBLE}", "specs/002-solver-robusto-experimentos.md",
     "248 `OPTIMAL` e 32 `INFEASIBLE`"),
    ("248 soluções válidas", "resultados/verificacoes.md", "248 soluções válidas, 0 inválidas"),
    ("140 pares, 0 divergências", "resultados/verificacoes.md", "140 pares comparados"),
    ("140 pares, 0 divergências", "resultados/verificacoes.md", "0 divergências"),
    ("0 violações", "resultados/verificacoes.md", "0 violações"),
    ("Total de problemas encontrados: 0", "resultados/verificacoes.md", "**Total de problemas: 0**"),
    ("$2{,}5\\times10^4$", "resultados/comparacao.md", "| nosso \\|C\\|=15, \\|K\\|=3 | 8.83e+06 | 240 | 1.01e+13 | 2.86e+04 | 2.52e+04 |"),
    ("4011,6 kUSD", "resultados/solucoes/inst_c15_n3_s66_ri_g0.json", '"valor_fo": 4011.55'),
    ("4590,4 kUSD", "resultados/solucoes/inst_c15_n3_s66_ri_g3.json", '"valor_fo": 4590.406'),
    ("14,4\\,\\%", "referencia/discussao.md", "14,4 %"),
    ("C4, C5 e C12", "referencia/discussao.md", "C4, C5 e C12"),
    ("0,5 a 4,6\\,\\%", "resultados/comparacao.md", "0.54 (9)"),
    ("0,5 a 4,6\\,\\%", "resultados/comparacao.md", "4.61 (9)"),
    ("0,7 a 3,0\\,\\%", "resultados/comparacao.md", "| artigo \\|N\\|=50 | av | 0.68"),
    ("0,7 a 3,0\\,\\%", "resultados/comparacao.md", "| artigo \\|N\\|=40 | av | 0.94 | 2.57 | 2.99"),
    ("52$\\times$", "resultados/comparacao.md", "| nosso \\|C\\|=15 | 52.02 | 1.37 |"),
    ("56$\\times$ e 2$\\times$", "resultados/comparacao.md", "| artigo \\|N\\|=20 (Tab. 3) | 56.00 | 2.00 |"),
    ("16 de 28", "resultados/comparacao.md", "16 de 28"),
    ("a média das linhas é 1,33 e o ``av'' publicado é 1,6", "resultados/comparacao.md",
     "| tabela4_tempos | 30 | RI | Det | 1.33 | 1.6 |"),
    ("nosso 15 & 2,33 & 3,67 & 5,22", "resultados/comparacao.md", "| nosso \\|C\\|=15 | 2.33 | 3.67 | 5.22 |"),
    ("nosso 15 & 1,55 & 3,57 & 4,61", "resultados/comparacao.md", "1.55 (9) | 3.57 (9) | 4.61 (9)"),
    ("nosso 15 cargas = 12,67; artigo 20 cargas = 762", "resultados/comparacao.md",
     "| nosso \\|C\\|=15 | 3.00 | 6.00 | 11.11 | 12.67 |"),
    ("nosso & 3 & 0,028 & 0,514 & 0,729 & 2,406", "resultados/comparacao.md",
     "| nosso \\|C\\|=15 | 3 | 0.028 | 0.514 | 0.729 | 2.406 |"),
]


def ler(caminho):
    with open(caminho, encoding="utf-8") as fh:
        return fh.read()


def sem_comentarios(tex):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in tex.splitlines())


def verificar_estrutura(tex):
    erros = []
    corpo = sem_comentarios(tex)
    corpo_sem_escapes = re.sub(r"\\[{}]", "", corpo)
    if corpo_sem_escapes.count("{") != corpo_sem_escapes.count("}"):
        erros.append(f"chaves desbalanceadas: {corpo_sem_escapes.count('{')} '{{' × "
                     f"{corpo_sem_escapes.count('}')} '}}'")
    pilha = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", corpo):
        tipo, nome = m.groups()
        linha = corpo.count("\n", 0, m.start()) + 1
        if tipo == "begin":
            pilha.append((nome, linha))
        elif not pilha or pilha[-1][0] != nome:
            erros.append(f"linha {linha}: \\end{{{nome}}} sem \\begin correspondente")
        else:
            pilha.pop()
    erros += [f"linha {l}: \\begin{{{n}}} sem \\end" for n, l in pilha]
    return erros


def figuras_usadas(tex):
    return sorted(set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", sem_comentarios(tex))))


def localizar(nome):
    for pasta in FIGURAS:
        caminho = os.path.join(pasta, nome)
        if os.path.exists(caminho):
            return caminho
    return None


def conferir_numeros(tex):
    erros = []
    for no_slide, fonte, trecho in NUMEROS:
        if no_slide not in tex:
            erros.append(f"número não encontrado no slide: {no_slide!r}")
        caminho = os.path.normpath(os.path.join(RAIZ, fonte))
        if not os.path.exists(caminho) or trecho not in ler(caminho):
            erros.append(f"{no_slide!r}: trecho {trecho!r} não encontrado em {fonte}")
    return erros


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        tex = ler(TEX)
    except UnicodeDecodeError as e:
        sys.exit(f"main.tex não é UTF-8 válido: {e}")

    erros = verificar_estrutura(tex)
    figs = figuras_usadas(tex)
    caminhos = {}
    for nome in figs:
        c = localizar(nome)
        if c is None:
            erros.append(f"figura não encontrada: {nome}")
        caminhos[nome] = c
    erros += conferir_numeros(tex)

    frames = len(re.findall(r"\\begin\{frame\}", sem_comentarios(tex)))
    print(f"main.tex: {frames} frames (+ título), {len(figs)} figuras, "
          f"{len(NUMEROS)} números conferidos")
    if erros:
        print(f"\n{len(erros)} problema(s):")
        for e in erros:
            print("  - " + e)
        sys.exit(1)

    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(TEX, "main.tex")
        for nome, c in caminhos.items():
            z.write(c, f"figuras/{nome}")
    print(f"Pacote gerado: {os.path.relpath(ZIP, RAIZ)} "
          f"({os.path.getsize(ZIP) / 1e6:.1f} MB)")
    print("No Overleaf: New Project → Upload Project → escolha o .zip; compilador pdfLaTeX.")


if __name__ == "__main__":
    main()
