# SPEC-005: Relatório final (LaTeX, para o Overleaf)

> **Status:** ✅ CONCLUÍDO — Aprovação 2 em 07/12/2026

---

## 0. Revisão desta spec

A **revisão 1** (Aprovação 1 em 06/12/2026) pedia um artigo em formato de congresso, com no máximo 12 páginas. Ela foi implementada, mas não chegou a ser compilada nem aprovada.

Em 07/12/2026, a aluna trouxe a **estrutura pedida pelo professor** para o relatório final:

> Título do artigo, autores · Nome do aluno · Definição do problema e objetivo · Fundamentos teóricos (teoria, aplicação, algoritmo, descrição da abordagem) · Modelo (parâmetros de entrada, variáveis…) · Resultados (tabelas, gráficos, imagens, listas, performance, limitações…) · Oportunidades para pesquisas futuras · Conclusões · Bibliografia · Apêndices (documentação, incluindo os códigos e fontes web; problemas-teste, dados e exemplos rodados; outros).
>
> **Nota:** colocar o código-fonte numa conta do estudante no GitHub, indicar os links no relatório e incluir um arquivo *read me* com instruções e explicações.

**O que muda em relação à revisão 1:**
1. **Tipo e nome do documento.** Passa a ser um relatório final. A pasta `artigo/` (nunca commitada) foi renomeada para `relatorio/`, e esta spec, de `005-artigo-congresso.md` para `005-relatorio-final.md`.
2. **Seções.** Seguem a ordem e os nomes do professor (§3).
3. **Limite de páginas.** O teto de 12 páginas sai. O corpo do relatório mira cerca de 15 páginas, e os apêndices ficam fora dessa conta. O plano B da revisão 1 deixa de existir.
4. **Novos conteúdos:**
   * apêndice de documentação com o link do GitHub;
   * apêndice com os problemas-teste e um exemplo rodado;
   * F3, F4 e a figura de uma instância, nos apêndices.
5. **O texto da revisão 1 é reaproveitado.** Os números e a discussão já foram conferidos; o texto é redistribuído pelas novas seções.

**Revisão 3 (07/12/2026), pedida pela aluna depois de compilar:** a revisão 2 deu 19 páginas. O novo limite é de **no máximo 10 páginas no total**, contando cabeçalho, bibliografia e apêndices, porque é um trabalho de graduação e não um artigo para publicação. Esta revisão prevalece sobre as §2 e §3 onde elas divergirem:
* **Formato.**
  * Não há página de capa: título, artigo estudado, aluna e resumo curto ficam no topo da página 1.
  * As margens passam a 2,5 cm.
* **Corpo.**
  * Os Fundamentos têm um parágrafo por subseção.
  * No Modelo, as variáveis são descritas em texto, e as formulações ficam numa única subseção, "Formulações".
  * Nos Resultados, saem as tabelas de redução e de cenários e cortes, cujos números ficam no texto ou no quadro H1–H6, e a figura F1.
  * Limitações e Pesquisas futuras viram listas curtas.
* **Apêndices.**
  * Saem o trecho do JSON da instância (a tabela de parâmetros já indica os campos), a árvore de pastas (que está no README) e as figuras F3, F4 e a da instância; o texto aponta as pastas onde elas estão.
  * O exemplo rodado mostra o JSON da solução com um campo por linha. O script confere que o conteúdo é idêntico ao do arquivo original.

---

## 1. Contexto

**Interpretação do cabeçalho.** Em "Título do artigo, autores" seguido de "Nome do aluno", entendo:
* **artigo estudado:** "The robust vehicle routing problem with time windows", de Agra, Christiansen, Figueiredo, Hvattum, Poss e Requejo, *Computers & Operations Research* 40(3):856–866, 2013;
* **aluna:** Ana Beatriz Scalabrini, Universidade Federal de São Paulo (UNIFESP).

Os dois aparecem na capa, junto com o título do relatório. *Confirmado pela aluna em 07/12/2026.*

**GitHub.** O código já está em https://github.com/anabeatriz-scalabrini/otimizacao-inteira. O repositório é **público**: a página abre sem login (HTTP 200, verificado em 07/12/2026). O `main` remoto está no commit `c2c2292`. O relatório cita esse link na capa e no Apêndice A. O README já existente cumpre o papel de *read me*; a §5 lista os ajustes nele.

**Fora do escopo:** novos experimentos.

---

## 2. Formato

| Item | Decisão |
|:--|:--|
| Classe | `article`, 11 pt, A4, coluna única, `pdflatex`, Times, margens da revisão 1 |
| Capa (primeira página) | Título do relatório; **artigo estudado** (título, autores, periódico); **aluna** e instituição; disciplina; link do GitHub; **Resumo** (cerca de 150 palavras) |
| Páginas | corpo com cerca de 15 páginas, numeradas (a numeração volta, porque é relatório); apêndices sem limite |
| Abstract | removido, porque não consta na lista do professor |
| Referências | `natbib` + `plainnat`, como na revisão 1, com as fontes web acrescentadas (GitHub e documentação do Gurobi) |

---

## 3. Estrutura (na ordem do professor)

| § | Seção do professor | Conteúdo | Origem |
|:--|:--|:--|:--|
| — | Título do artigo, autores; Nome do aluno | Capa (§2) | — |
| 1 | **Definição do problema e objetivo** | O problema em palavras: transporte marítimo industrial, janelas de tempo, atrasos. Por que a rota nominal falha. **Objetivo** do trabalho e contribuições | revisão 1 §1 e §2 |
| 2 | **Fundamentos teóricos** | 2.1 *Teoria*: otimização robusta, de Soyster a Ben-Tal e Nemirovski e Bertsimas e Sim; conjunto orçamentado; recurso ajustável. 2.2 *Aplicação*: navegação industrial e a modelagem carga = nó. 2.3 *Algoritmos*: PD da Prop. 10; geração de linhas e colunas; *branch-and-cut* com *lazy constraints*. 2.4 *Descrição da abordagem*: o que foi implementado, as diferenças em relação ao artigo (sem torneio, separação só inteira), o protocolo de validação e o desenvolvimento orientado a specs | revisão 1 §1–3, SPEC-002 |
| 3 | **Modelo** | 3.1 *Parâmetros de entrada*: tabela de símbolos com unidade e campo do JSON. 3.2 *Variáveis*: tabela com $x$, $y(s)$ e $u$, domínios e significado. 3.3 Restrições comuns (1)–(3). 3.4 Conjunto de incerteza. 3.5 (T-RI). 3.6 (T-PI). 3.7 Pré-processamento | revisão 1 §2–3, SPEC-002 §2–5 |
| 4 | **Resultados** | 4.1 Instâncias e protocolo. 4.2 Validação (0 problemas). 4.3 Cenários e cortes (tabelas). 4.4 *Performance*: tempos (F2). 4.5 Custo da proteção (tabela, F1). 4.6 Exemplo de rota (F5). 4.7 Comparação com o artigo (quadro H1–H6, inconsistência da Tabela 4). 4.8 **Limitações** | revisão 1 §4–5 |
| 5 | **Oportunidades para pesquisas futuras** | Desigualdades de torneio com separação fracionária; instâncias de 20 a 50 cargas, com distâncias reais; gerador com Box viável; orçamento $\Gamma_k$ por navio; a formulação em camadas (T-LF); heurísticas para instâncias grandes; comparação com abordagens estocásticas | revisão 1 §6, ampliada |
| 6 | **Conclusões** | Síntese | revisão 1 §6 |
| — | **Bibliografia** | Revisão 1 + fontes web | §2 |
| A | **Apêndice A — Documentação** | Link do repositório; árvore de pastas; requisitos (Python, Gurobi e licença); **como executar** cada etapa (comandos); papel de cada script; as specs e o fluxo de duas aprovações; fontes web | README, SPECs |
| B | **Apêndice B — Problemas-teste, dados e exemplos rodados** | B.1 Formato do JSON de instância, com um trecho. B.2 **Tabela das 28 instâncias**: cargas, navios, arcos, ótimo com Γ = 0 e com Γ = 3, e status do Box. B.3 **Exemplo rodado**: o comando do solver em `inst_c05_n1_s42` e um trecho da saída JSON. B.4 Figura de uma instância | `dados/`, `resultados/` |
| C | **Apêndice C — Outros** | Tempos completos por (\|C\|, \|K\|, Γ); F3 e F4; conferência da transcrição das tabelas do artigo; tabela da força bruta | `tabelas.md`, `comparacao.md`, `verificacoes.md` |

**Regra de conteúdo:** como antes, todo número sai de `resultados/`, `dados/` ou das specs. As tabelas grandes dos apêndices (B.2 e C) são **geradas por script** a partir do CSV e dos JSONs, para não digitar centenas de números à mão.

---

## 4. Arquivos

| Arquivo | Ação | Conteúdo |
|:--|:--|:--|
| `relatorio/main.tex` | reescrever | Relatório na estrutura da §3; os apêndices incluem os `.tex` gerados com `\input` |
| `relatorio/referencias.bib` | editar | Acrescentar o repositório GitHub e a documentação do Gurobi |
| `relatorio/gerar_apendices.py` | novo | Lê `resultados/experimentos.csv`, `resultados/tabelas.md` e `dados/*.json` e gera `relatorio/gerado/tab_instancias.tex`, `tab_tempos.tex` e `exemplo_saida.tex` (trecho real do JSON de solução) |
| `relatorio/gerado/*.tex` | gerado | Versionado, para o `.zip` e o Overleaf funcionarem sem rodar Python |
| `relatorio/empacotar.py` | editar | Roda `gerar_apendices.py`; confere estrutura, figuras, citações e números; inclui `gerado/` e as figuras novas no `.zip`; gera `relatorio/relatorio_overleaf.zip` |
| `.gitignore` | editar | Trocar `artigo/artigo_overleaf.zip` por `relatorio/relatorio_overleaf.zip` |
| `README.md` | editar | (i) seção de abertura dizendo o que o projeto é e onde está o relatório; (ii) o passo 9 passa a "Gerar o relatório final"; (iii) a árvore de pastas é atualizada; (iv) seção "Reproduzir todos os resultados", com a ordem dos comandos |

**PDF no repositório (confirmado pela aluna em 07/12/2026):** depois de compilar, a aluna pode baixar o PDF do Overleaf e salvar como `relatorio/relatorio_final.pdf`. Assim o professor encontra o PDF direto no GitHub, e o README aponta para ele.

---

## 5. Plano de Validação

- [x] **`gerar_apendices.py`:** a tabela B.2 tem 28 linhas. Os ótimos batem com `experimentos.csv` (RI = PI); o número de Box inviáveis na tabela é 16; o trecho do exemplo rodado é idêntico ao JSON de origem.
- [x] **`empacotar.py`:** estrutura LaTeX; figuras (agora 6); citações; números do corpo conferidos com as fontes.
- [x] **Cobertura da estrutura:** o script confere que todos os títulos de seção do professor aparecem no `main.tex`, na ordem.
- [x] **Overleaf:** a aluna compila e informa erros, avisos e o número de páginas.
- [ ] **GitHub:** depois do commit e do *push* (só com ordem da aluna), o link do relatório abre o repositório com o README atualizado.
- [x] **Revisão da aluna:** texto, correção técnica e autoria.

---

## 6. Notas de implementação (07/12/2026)

**Arquivos.** `relatorio/main.tex` foi reescrito; `referencias.bib`, `empacotar.py`, `.gitignore` e `README.md` foram editados; `relatorio/gerar_apendices.py` e `relatorio/gerado/*.tex` são novos.

**Saída de `python relatorio/empacotar.py`:**
* `gerar_apendices.py`:
  * B.2 com 28 instâncias, 16 com Box inviável;
  * RI = PI conferido em Γ = 0, Γ = 3 e Box;
  * B.3 é o JSON de `inst_c05_n1_s42_ri_g2.json` sem alterações;
  * 14 linhas de tempos;
  * força bruta com 15 linhas, todas conferindo.
* `main.tex`: 6 figuras, 5 arquivos gerados, 11 referências citadas, **68 números conferidos** contra as fontes, 18 marcos da estrutura do professor na ordem, cerca de 5000 palavras.
* O `.zip` tem `main.tex`, `referencias.bib`, `gerado/` (5 arquivos) e `figuras/` (6 PNGs), com 1,4 MB.

**Decisões tomadas na implementação:**
* **Estrutura.**
  * Os títulos das subseções de Fundamentos são "Teoria: otimização robusta", "Aplicação: navegação industrial", "Algoritmos" e "Descrição da abordagem adotada".
  * As referências viram "Bibliografia" com `\addto\captionsbrazil`.
  * A capa fica na primeira página, sem número; as demais páginas são numeradas.
* **Fontes web.**
  * `@misc{repositorio}` aponta para o GitHub.
  * `@manual{gurobi}` passa a apontar para https://docs.gurobi.com, com data de acesso.
* **Precisão do texto.**
  * O resumo e as conclusões dizem "o mesmo resultado (o mesmo ótimo ou a mesma inviabilidade provada)", e não "o mesmo ótimo", porque 32 execuções são inviáveis.
  * O Apêndice A cita a opção `--torneio` do solver e deixa claro que ela não foi usada nos experimentos.
* **Números conferidos.** A lista `NUMEROS` cobre:
  * todas as linhas das tabelas de cenários e cortes e de custo da proteção;
  * os parâmetros do gerador citados na Seção 4.1, conferidos com os valores padrão de `gerar_instancias.py`.
* **Reprodutibilidade.** Os comandos de geração da seção "Reproduzir todos os resultados" do README foram rodados numa pasta temporária. Os 28 JSONs gerados são idênticos byte a byte aos de `dados/`.

**Resultado da compilação da revisão 2 no Overleaf:** 19 páginas, o que motivou a revisão 3 (§0).

**Revisão 3, saída de `python relatorio/empacotar.py`:**
* `main.tex`:
  * 2 figuras (F2 e F5), 4 arquivos gerados e 10 referências citadas;
  * **47 números conferidos** contra as fontes;
  * 19 marcos da estrutura do professor, na ordem;
  * cerca de 2500 palavras, metade da revisão 2.
* O `.zip` tem 0,7 MB.
* Estimativa a partir das alturas das figuras e tabelas: de 8 a 9 páginas. O número real só se confirma na compilação.

**Pendente:**
* ~~compilar no Overleaf~~ feito: a aluna compilou a revisão 3 e aprovou;
* salvar o PDF baixado do Overleaf como `relatorio/relatorio_final.pdf` (o README aponta para ele);
* ~~revisão da aluna~~ feita;
* commit feito com ordem da aluna; *push* só com nova ordem.

---

## 7. Histórico de Aprovações

| Etapa | Responsável | Status | Data |
|:------|:------------|:-------|:-----|
| Aprovação 1 — revisão 1 (artigo de congresso) | Aluna (Ana Beatriz) | `Aprovado` (substituída pela revisão 2) | 06/12/2026 |
| **Aprovação 1 — revisão 2 (relatório final)** | Aluna (Ana Beatriz) | `Aprovado` | 07/12/2026 |
| **Aprovação 2: Implementação (Texto & Validação)** | Aluna (Ana Beatriz) | `Aprovado` | 07/12/2026 |
