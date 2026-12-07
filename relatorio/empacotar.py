#!/usr/bin/env python3
"""
Verifica e empacota o relatório final para o Overleaf (SPEC-005, revisão 2).

1. Roda relatorio/gerar_apendices.py (tabelas e listagens dos apêndices).
2. Reaproveita as verificações de apresentacao/empacotar.py (estrutura LaTeX,
   figuras e conferência de números) e acrescenta:
   - toda chave \\cite existe em referencias.bib;
   - todo \\input{gerado/...} existe e tem estrutura LaTeX válida;
   - as seções sugeridas pelo professor aparecem no main.tex, na ordem.
3. Gera relatorio/relatorio_overleaf.zip (main.tex, .bib, gerado/, figuras/).

Uso (da raiz do repositório):
  python relatorio/empacotar.py
"""

import importlib.util
import os
import re
import subprocess
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Carrega apresentacao/empacotar.py pelo caminho: os dois scripts têm o mesmo nome.
_spec = importlib.util.spec_from_file_location(
    "empacotar_apresentacao", os.path.join(RAIZ, "apresentacao", "empacotar.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

PASTA = os.path.join(RAIZ, "relatorio")
TEX = os.path.join(PASTA, "main.tex")
BIB = os.path.join(PASTA, "referencias.bib")
ZIP = os.path.join(PASTA, "relatorio_overleaf.zip")
GERADOR = os.path.join(PASTA, "gerar_apendices.py")

# Estrutura sugerida pelo professor: (comando, título), na ordem em que deve aparecer.
ESTRUTURA = [
    ("section", "Definição do problema e objetivo"),
    ("section", "Fundamentos teóricos"),
    ("subsection", "Teoria: otimização robusta"),
    ("subsection", "Aplicação: navegação industrial"),
    ("subsection", "Algoritmos"),
    ("subsection", "Descrição da abordagem adotada"),
    ("section", "Modelo"),
    ("subsection", "Parâmetros de entrada"),
    ("subsection", "Variáveis de decisão"),
    ("subsection", "Formulações"),
    ("section", "Resultados"),
    ("subsection", "Limitações"),
    ("section", "Oportunidades para pesquisas futuras"),
    ("section", "Conclusões"),
    ("bibliography", "referencias"),
    ("appendix", ""),
    ("section", "Documentação"),
    ("section", "Problemas-teste, dados e exemplos rodados"),
    ("section", "Outros"),
]

CMP = "resultados/comparacao.md"
VER = "resultados/verificacoes.md"
# (texto como aparece no relatório, arquivo-fonte, trecho que precisa existir na fonte)
NUMEROS = [
    # Protocolo e validação
    ("totalizando 280 execuções", "specs/002-solver-robusto-experimentos.md", "280 execuções em"),
    ("limite de 300\\,s", "solver_robusto.py", 'p.add_argument("--tempo", type=float, default=300.0)'),
    ("Houve 248 execuções com solução ótima e 32 com inviabilidade provada", "specs/002-solver-robusto-experimentos.md",
     "248 `OPTIMAL` e 32 `INFEASIBLE`"),
    ("As 248 soluções passaram", VER, "248 soluções válidas, 0 inválidas"),
    ("nos 140 pares de execuções", VER, "140 pares comparados (ambos com ótimo/inviabilidade provada), 0 divergências"),
    ("o custo nunca diminuiu com $\\Gamma$", VER, "0 violações"),
    ("Nenhuma verificação apontou problema", VER, "**Total de problemas: 0**"),
    ("busca exaustiva (120 sequências)", "specs/002-solver-robusto-experimentos.md", "5! = 120 sequências"),
    # Gerador de instâncias (valores padrão de gerar_instancias.py)
    ("$6000\\times3000$ milhas náuticas", "gerar_instancias.py", 'p.add_argument("--largura", type=float, default=6000.0'),
    ("velocidades entre 13 e 20 nós", "gerar_instancias.py", 'dest="vel_min", type=float, default=13.0'),
    ("velocidades entre 13 e 20 nós", "gerar_instancias.py", 'dest="vel_max", type=float, default=20.0'),
    ("fator de atraso entre 0,5 e 1,5", "gerar_instancias.py", "rng.uniform(0.5, 1.5)"),
    ("incompatível com probabilidade 0,1", "gerar_instancias.py", 'dest="prob_incompat", type=float, default=0.1'),
    # Quadro de hipóteses
    ("até $4{,}4\\times10^{-3}$; $2{,}4\\times10^{-4}$", CMP, "| 4.37e-03 |"),
    ("até $4{,}4\\times10^{-3}$; $2{,}4\\times10^{-4}$", CMP, "| 2.43e-04 |"),
    ("razão $>1$ em 3 de 12 células; 48 a 1424", CMP, "Inconclusivo (3 de 12 células > 1)"),
    ("razão $>1$ em 3 de 12 células; 48 a 1424", CMP, "| artigo \\|N\\|=20 | 86 | 48 | 99 |"),
    ("razão $>1$ em 3 de 12 células; 48 a 1424", CMP, "| artigo \\|N\\|=40 | 1424 |"),
    ("razão de tempos 0,35 e 3,17--13,16; 0,14 e 1,29--6,22", CMP, "| nosso \\|C\\|=15 \\|K\\|=av | 0.35 | 3.17 | 4.22 | 13.16 |"),
    ("razão de tempos 0,35 e 3,17--13,16; 0,14 e 1,29--6,22", CMP, "| artigo \\|N\\|=20 \\|K\\|=av | 0.14 | 1.29 | 6.22 | 4.00 |"),
    ("crescimento 52 e 1,37; 56 e 2", CMP, "| nosso \\|C\\|=15 | 52.02 | 1.37 |"),
    ("crescimento 52 e 1,37; 56 e 2", CMP, "| artigo \\|N\\|=20 (Tab. 3) | 56.00 | 2.00 |"),
    ("0,54\\% a 4,61\\%; 0,68\\% a 2,99\\%", CMP, "| nosso \\|C\\|=5 | av | 0.54 (9)"),
    ("0,54\\% a 4,61\\%; 0,68\\% a 2,99\\%", CMP, "| nosso \\|C\\|=15 | av | 1.55 (9) | 3.57 (9) | 4.61 (9)"),
    ("0,54\\% a 4,61\\%; 0,68\\% a 2,99\\%", CMP, "| artigo \\|N\\|=50 | av | 0.68"),
    ("0,54\\% a 4,61\\%; 0,68\\% a 2,99\\%", CMP, "| artigo \\|N\\|=40 | av | 0.94 | 2.57 | 2.99"),
    ("Box inviável em 16 de 28; diferença $\\le$ 0,22 p.p.", CMP, "| nosso | 12 de 28 | 0.72 | 4.25 | 16 de 28 |"),
    ("Box inviável em 16 de 28; diferença $\\le$ 0,22 p.p.", CMP, "| artigo | todas | 0.02 | 0.22 | 0 |"),
    # Texto dos resultados
    ("de 1,44 a 3,67 cenários", CMP, "| nosso \\|C\\|=5 | 1.11 | 1.44 |"),
    ("de 1,44 a 3,67 cenários", CMP, "| nosso \\|C\\|=15 | 2.33 | 3.67 |"),
    ("$2{,}52\\times10^4$ que restam", CMP, "| 1.01e+13 | 2.86e+04 | 2.52e+04 |"),
    ("a execução mais longa levou 6,8\\,s", "referencia/discussao.md", "A mais longa levou 6,8 s"),
    ("cresceu 52 vezes do Det ao High, contra 1,37 vez na (T-PI)", CMP, "| nosso \\|C\\|=15 | 52.02 | 1.37 |"),
    ("chega a 20,58\\% com $\\Gamma=3$", CMP, "| nosso \\|C\\|=8 | av | 1.29 (1) | 2.18 (1) | 20.58 (1)"),
    ("inviável em 16 das 28 instâncias, e nas demais custa em média 0,72 ponto", CMP, "| nosso | 12 de 28 | 0.72 | 4.25 | 16 de 28 |"),
    ("perde as janelas das cargas C4, C5 e C12", "referencia/discussao.md", "perde as janelas das cargas C4, C5 e C12"),
    ("custa 14,4\\% a mais (4590,4 contra 4011,6 mil dólares)", "referencia/discussao.md", "custa 14,4 % a mais"),
    ("custa 14,4\\% a mais (4590,4 contra 4011,6 mil dólares)", "resultados/solucoes/inst_c15_n3_s66_ri_g3.json", '"valor_fo": 4590.406'),
    ("custa 14,4\\% a mais (4590,4 contra 4011,6 mil dólares)", "resultados/solucoes/inst_c15_n3_s66_ri_g0.json", '"valor_fo": 4011.55'),
    ("deveriam valer 1,33 e 3,13, mas o artigo publica 1,6 e 3,3", CMP, "| tabela4_tempos | 30 | RI | Low | 3.13 | 3.3 |"),
    ("As outras 34 médias", CMP, "34 batem, 2 não batem"),
    # Tabela de custo da proteção
    ("Nosso, 5 cargas (9)  & 0,54 & 3,10 & 3,10 & 4,68 (6)", CMP, "| nosso \\|C\\|=5 | av | 0.54 (9) | 3.10 (9) | 3.10 (9) | 4.68 (6) |"),
    ("Nosso, 10 cargas (9) & 0,85 & 1,12 & 1,17 & 2,69 (3)", CMP, "| nosso \\|C\\|=10 | av | 0.85 (9) | 1.12 (9) | 1.17 (9) | 2.69 (3) |"),
    ("Nosso, 15 cargas (9) & 1,55 & 3,57 & 4,61 & 7,84 (3)", CMP, "| 1.55 (9) | 3.57 (9) | 4.61 (9) | 7.84 (3) |"),
    ("Artigo, 30 cargas & 0,80 & 2,36 & 2,37 & 2,37", CMP, "| artigo \\|N\\|=30 | av | 0.80 | 2.36 | 2.37 | 2.37 |"),
    ("Artigo, 40 cargas & 0,94 & 2,57 & 2,99 & 2,99", CMP, "| artigo \\|N\\|=40 | av | 0.94 | 2.57 | 2.99 | 2.99 |"),
    ("Artigo, 50 cargas & 0,68 & 2,17 & 2,42 & 2,49", CMP, "| artigo \\|N\\|=50 | av | 0.68 | 2.17 | 2.42 | 2.49 |"),
]


def chaves_bib(bib):
    return set(re.findall(r"@\w+\{([^,\s]+),", bib))


def citacoes(tex):
    out = set()
    for grupo in re.findall(r"\\cite[tp]?\*?(?:\[[^\]]*\])*\{([^}]+)\}", base.sem_comentarios(tex)):
        out |= {c.strip() for c in grupo.split(",")}
    return out


def conferir_estrutura_professor(tex):
    """Cada item de ESTRUTURA aparece depois do anterior."""
    corpo, pos, erros = base.sem_comentarios(tex), 0, []
    if r"\renewcommand{\refname}{Bibliografia}" not in corpo:
        erros.append("a lista de referências não está renomeada para 'Bibliografia'")
    for cmd, titulo in ESTRUTURA:
        alvo = r"\appendix" if cmd == "appendix" else f"\\{cmd}{{{titulo}}}"
        achou = corpo.find(alvo, pos)
        if achou < 0:
            onde = "fora de ordem" if alvo in corpo else "ausente"
            erros.append(f"estrutura do professor: {alvo} {onde}")
        else:
            pos = achou + len(alvo)
    return erros


def entradas_geradas(tex):
    return sorted(set(re.findall(r"\\input\{(gerado/[^}]+)\}", base.sem_comentarios(tex))))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if subprocess.run([sys.executable, GERADOR], cwd=RAIZ).returncode != 0:
        sys.exit("gerar_apendices.py falhou; nada foi empacotado")
    print()
    tex, bib = base.ler(TEX), base.ler(BIB)

    erros = base.verificar_estrutura(tex)
    erros += conferir_estrutura_professor(tex)
    gerados = entradas_geradas(tex)
    for rel in gerados:
        caminho = os.path.join(PASTA, rel)
        if not os.path.exists(caminho):
            erros.append(f"\\input sem arquivo: {rel}")
        else:
            erros += [f"{rel}: {e}" for e in base.verificar_estrutura(base.ler(caminho))]
    figs = base.figuras_usadas(tex)
    origem = {nome: base.localizar(nome) for nome in figs}
    erros += [f"figura não encontrada: {n}" for n, c in origem.items() if c is None]
    faltando = citacoes(tex) - chaves_bib(bib)
    erros += [f"\\cite sem entrada no .bib: {c}" for c in sorted(faltando)]
    base.NUMEROS = NUMEROS
    erros += base.conferir_numeros(tex)

    sem_dolar = base.sem_comentarios(tex).replace(r"\$", "")   # "US\$" quebraria o par de $
    palavras = len(re.findall(r"\w+", re.sub(r"\\[a-zA-Z]+|\$[^$]*\$", " ", sem_dolar)))
    print(f"main.tex: {len(figs)} figuras, {len(gerados)} arquivos gerados, "
          f"{len(citacoes(tex))} referências citadas, {len(NUMEROS)} números conferidos, "
          f"estrutura do professor com {len(ESTRUTURA)} marcos, ~{palavras} palavras")
    if erros:
        print(f"\n{len(erros)} problema(s):")
        for e in erros:
            print("  - " + e)
        sys.exit(1)

    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(TEX, "main.tex")
        z.write(BIB, "referencias.bib")
        for rel in gerados:
            z.write(os.path.join(PASTA, rel), rel)
        for nome, caminho in origem.items():
            z.write(caminho, f"figuras/{nome}")
    print(f"Pacote gerado: {os.path.relpath(ZIP, RAIZ)} ({os.path.getsize(ZIP) / 1e6:.1f} MB)")
    print("No Overleaf: New Project → Upload Project → escolha o .zip; compilador pdfLaTeX.")


if __name__ == "__main__":
    main()
