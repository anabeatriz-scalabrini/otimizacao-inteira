# SPEC-003: Comparação com Agra et al. (2013) e Figuras dos Resultados

> **Status:** ✅ CONCLUÍDA — Aprovação 1 (06/12/2026) e Aprovação 2 (06/12/2026)

---

## 1. Contexto e Motivação

A SPEC-002 gerou os análogos das Tabelas 1–5 em `resultados/tabelas.md`. Faltam duas coisas para entregar o experimento:

1. **Comparação com os autores.** Os números publicados no artigo não estão no repositório.
2. **Figuras dos resultados.** Hoje só existem figuras das instâncias, em `dados/figuras/`.

**Objetivo:**
* transcrever as tabelas do artigo para um arquivo de dados versionado;
* gerar tabelas lado a lado (nosso resultado × artigo);
* avaliar as afirmações qualitativas do §5.3 com indicadores calculados;
* produzir figuras prontas para o relatório.

**Fonte:** Agra et al. (2013), *Computers & Operations Research* 40, 856–866, §5.2–5.3, pp. 864–866. O texto foi extraído do PDF da aluna com `pdftotext -raw`.

**Fora do escopo:**
* rodar novas instâncias ou instâncias maiores;
* a formulação (T-LF);
* rodar a (T-PI) com torneio. Fica registrado como possível SPEC-004.

---

## 2. Dados do Artigo (transcrição)

### 2.1 Protocolo dos autores (§5.2–5.3)

| Item | Artigo | Nosso (SPEC-002) |
|:--|:--|:--|
| Cargas \|N\| | 20, 30, 40, 50 | 5, 8, 10, 15 |
| Navios \|K\| | 1, 3+(\|N\|−20)/10, 5+(\|N\|−20)/5, ou seja, {1,3,5}, {1,4,7}, {1,5,9} e {1,6,11} | 1, 2, 3 |
| Γ | Det = 0, Low = 1, Mid = 3+(\|N\|−20)/10, High = 5+(\|N\|−20)/5 | 0, 1, 2, 3, Box |
| Instâncias | 5 por (\|N\|, \|K\|), com 56 portos reais | 3 por grupo, sintéticas |
| Solver | Xpress 22.01, Core i5 2,53 GHz, 4 GB | Gurobi 13, 1 thread |
| Limite de tempo | 1800 s | 300 s |
| (T-PI) | desigualdades de **torneio**, separadas também em soluções fracionárias | desigualdade de caminho (26), só em soluções inteiras, **sem torneio** (confirmado nos JSONs: `"torneio": false`) |

### 2.2 Ilustração da §5.3 (instância com 20 nós e 3 navios)

| | Γ = 1 | Γ = 2 |
|:--|--:|--:|
| ext(T_Γ), sem redução | 1,70 × 10⁷ | 2,85 × 10¹⁴ |
| diagonal (Prop. 4) | 2,57 × 10² | 6,62 × 10⁴ |
| após dominância (Props. 2 e 3) | — | 2,96 × 10⁴ |

### 2.3 Tabela 1: média de pontos extremos gerados pela (T-RI)

| \|N\| | Low | Mid | High |
|:--|--:|--:|--:|
| 20 | 2,93 | 7,2 | 7,67 |
| 30 | 3,1 | 9,33 | 9,13 |
| 40 | 6,67 | 20,7 | 21,7 |
| 50 | 7,93 | 22,8 | 23,2 |

### 2.4 Tabela 2: média de cortes gerados pela (T-PI)

| \|N\| | Det | Low | Mid | High |
|:--|--:|--:|--:|--:|
| 20 | 120 | 251 | 346 | 762 |
| 30 | 1210 | 313 | 867 | 795 |
| 40 | 25 097 | 9501 | 17 997 | 17 870 |
| 50 | 17 919 | 10 364 | 24 547 | 25 072 |

### 2.5 Tabela 3: tempo médio (s), \|N\| = 20

| \|K\| | LF Det | LF Low | LF Mid | LF High | RI Det | RI Low | RI Mid | RI High | PI Det | PI Low | PI Mid | PI High |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 21 | 244 | 255 | 162 | 0,1 | 0,1 | 0,1 | 0,1 | 0,1 | 0,1 | 0,1 | 0,1 |
| 3 | 39,9 | 289 | 330 | 242 | 0,1 | 2,5 | 15,2 | 15,5 | 1,2 | 1,7 | 2,2 | 3,8 |
| 5 | 13,6 | 53 | 406 | 177 | 0,1 | 0,2 | 1,6 | 1,3 | 0,8 | 0,4 | 0,5 | 0,6 |
| av | 24,8 | 195 | 330 | 194 | 0,1 | 0,9 | 5,6 | 5,6 | 0,7 | 0,7 | 0,9 | 1,4 |

### 2.6 Tabela 4: tempo médio (s), instâncias maiores

O número entre parênteses é a quantidade de instâncias não resolvidas em 1800 s.

| \|N\| | \|K\| | RI Det | RI Low | RI Mid | RI High | PI Det | PI Low | PI Mid | PI High |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| 30 | 1 | 0,1 | 0,1 | 0,1 | 0,1 | 1 | 1,2 | 4,8 | 2,9 |
| 30 | 4 | 0,6 | 1,1 | 5,3 | 4,1 | 2,9 | 1,6 | 1,7 | 2,1 |
| 30 | 7 | 3,3 | 8,2 | 58,1 | 66,1 | 27,3 | 7,6 | 16,6 | 17 |
| 30 | av | 1,6 | 3,3 | 21,2 | 23,4 | 10,4 | 3,5 | 7,7 | 7,3 |
| 40 | 1 | 0,1 | 0,1 | 0,3 | 1,4 | 1,5 | 2,2 | 5,1 | 24 |
| 40 | 5 | 11,3 | 160 | 640 (2) | 617 (2) | 391 (1) | 30 | 249 | 227 |
| 40 | 9 | 364 (1) | 368 (1) | 477 (1) | 444 (1) | 452 (1) | 391 (1) | 429 (1) | 427 (1) |
| 40 | av | 125 | 176 | 372 | 354 | 281 | 141 | 228 | 226 |
| 50 | 1 | 0,1 | 0,3 | 1,2 | 2,8 | 6,7 | 7,3 | 28,2 | 55,3 |
| 50 | 6 | 13,8 | 31,1 | 537 (1) | 485 (1) | 534 (1) | 216 | 805 (2) | 779 (2) |
| 50 | 11 | 109 | 748 (2) | 1070 (3) | 962 (3) | 1020 (3) | 773 (2) | 1160 (3) | 1150 (3) |
| 50 | av | 41 | 260 | 536 | 483 | 520 | 332 | 664 | 661 |

### 2.7 Tabela 5: custo da proteção (% sobre o determinístico; média geométrica)

| \|N\| | \|K\| | Low | Mid | High | Box |
|:--|:--|--:|--:|--:|--:|
| 30 | 1 | 0,11 | 1,65 | 1,65 | 1,65 |
| 30 | 4 | 2,77 | 3,33 | 3,33 | 3,33 |
| 30 | 7 | 1,71 | 2,38 | 2,41 | 2,41 |
| 30 | av | 0,80 | 2,36 | 2,37 | 2,37 |
| 40 | 1 | 0,17 | 2,07 | 3,27 | 3,27 |
| 40 | 5 | 3,15 | 3,87 | 3,87 | 3,87 |
| 40 | 9 | 1,62 | 2,11 | 2,11 | 2,11 |
| 40 | av | 0,94 | 2,57 | 2,99 | 2,99 |
| 50 | 1 | 0,09 | 1,83 | 2,55 | 2,77 |
| 50 | 6 | 2,04 | 2,44 | 2,44 | 2,44 |
| 50 | 11 | 1,64 | 2,28 | 2,28 | 2,28 |
| 50 | av | 0,68 | 2,17 | 2,42 | 2,49 |

### 2.8 Conferência da transcrição (linhas "av")

O artigo define a linha "av" como a média das três linhas acima dela. Isso permite conferir a transcrição automaticamente:

* **Tabelas 3 e 4:** todas as linhas "av" batem, com tolerância de arredondamento, **exceto** Tabela 4, \|N\| = 30, (T-RI), nas colunas Det e Low:
  * Det: média 1,33 contra av 1,6;
  * Low: média 3,13 contra av 3,3.

  O texto bruto do PDF confirma os valores, então a diferença é uma **inconsistência do próprio artigo**, não um erro de transcrição. Ela será registrada como tal.
* **Tabela 5:** a linha "av" **não** é a média aritmética das linhas. Em \|N\| = 30 e Low, a média das linhas dá 1,53 e o av é 0,80. É coerente com uma média geométrica calculada sobre todas as instâncias com ótimo conhecido. Por isso, essa linha não entra na conferência automática.

---

## 3. Correspondência de Escala e de Γ

As nossas instâncias são de 1,3 a 4 vezes menores que as do artigo. Por isso, a comparação é **qualitativa**: compara tendências e ordens de grandeza, não valores absolutos.

| Nível | Artigo (\|N\| = 20) | Artigo (\|N\| = 30 a 50) | Nosso |
|:--|:--|:--|:--|
| Det | Γ = 0 | Γ = 0 | Γ = 0 |
| Low | Γ = 1 | Γ = 1 | **Γ = 1** (correspondência exata) |
| Mid | Γ = 3 | Γ = 4, 5, 6 | Γ = 2 (nível intermediário da nossa grade) |
| High | Γ = 5 | Γ = 7, 9, 11 | Γ = 3 (maior Γ com viabilidade garantida) |
| Box | Box | Box | Box |

* **Comparação de tempos:**
  * o nosso grupo de 15 cargas é comparado com a Tabela 3 (\|N\| = 20, o grupo mais próximo);
  * as tendências por \|N\| são comparadas com a Tabela 4.
* **Ressalva de tempo:**
  * os nossos tempos médios ficam abaixo de 3 s (a execução mais longa levou 6,8 s), e muitos estão na escala de milissegundos, onde o overhead do Gurobi domina;
  * o hardware e o solver são diferentes dos do artigo.

  Por isso, não comparamos valores absolutos de tempo, só razões e tendências, como o quociente RI/PI e o crescimento com Γ.

---

## 4. Hipóteses do artigo a avaliar (§5.3)

Cada hipótese recebe indicadores calculados a partir de `experimentos.csv` e um veredito: **Confirma**, **Diverge** ou **Inconclusivo**. O texto de interpretação é redigido depois que os números saem, e vai para a Aprovação 2.

| # | Afirmação do artigo | Indicador nosso | Indicador do artigo |
|:--|:--|:--|:--|
| H1 | A (T-RI) gera pouquíssimos cenários em relação ao total reduzido | cenários gerados ÷ \|dom\| (Γ = 2), por \|C\| | 7,2 ÷ 2,96 × 10⁴ (20 nós) |
| H2 | A (T-PI) gera muito mais cortes que a (T-RI) gera cenários | razão cortes PI ÷ cenários RI, por (\|C\|, Γ) | Tabela 2 ÷ Tabela 1 |
| H3 | A (T-RI) é mais rápida que a (T-PI) no determinístico e mais lenta quando Γ > 0 | t_RI ÷ t_PI, em Γ = 0 e em Γ > 0, por \|C\| | Tabela 3 (av) e Tabela 4 (av) |
| H4 | O tempo da (T-RI) cresce com Γ; o da (T-PI) quase não muda | t(Γ = 3) ÷ t(Γ = 0), por formulação | t(High) ÷ t(Det) |
| H5 | O custo da proteção é pequeno, cresce de Low para Mid e satura entre Mid e High | Tabela 5 nossa: valores e diferença Γ3 − Γ2 | 0,1 a 3,9 %; Mid ≈ High |
| H6 | Box ≈ High, então "vale resolver o Box quando a proteção é alta" | Box − Γ3 nas instâncias com Box viável, e nº de Box inviáveis | Box − High ≤ 0,22 p.p. |

**Divergências esperadas e o que as explica** (vão para o texto):
* **H2:** a nossa (T-PI) não usa torneio nem separação fracionária, então deve gerar **muito menos** cortes. A comparação é de tendência, não de magnitude.
* **H6:** no artigo, o Box sempre é viável. No nosso gerador, as janelas são construídas para Γ ≤ 3, e 16 das 28 instâncias ficam inviáveis no Box. Isso é uma propriedade do gerador, não do método.

---

## 5. Figuras (`resultados/figuras/`, PNG a 200 dpi)

A identidade visual segue a skill `dataviz`:
* cores fixas por formulação (RI e PI) e por grupo de cargas;
* rótulos em pt-BR;
* fonte de cada série identificada na legenda ("nosso" ou "Agra et al. 2013").

| Arquivo | Conteúdo | Formato |
|:--|:--|:--|
| `f1_custo_protecao.png` | Custo da proteção (%) por nível Det/Low/Mid/High/Box | 2 painéis com o mesmo eixo y: nosso (linhas por \|C\|) e artigo (linhas por \|N\|) |
| `f2_tempo_ri_pi.png` | Tempo médio RI × PI por Γ | 2 painéis com eixo y em log: nosso (\|C\| = 15, por \|K\|) e artigo (Tabela 3, \|N\| = 20) |
| `f3_cenarios_cortes.png` | Cenários gerados pela RI e cortes da PI por Γ | 2 painéis com eixo y em log: nosso e artigo |
| `f4_reducao_cenarios.png` | ext → diag → dom em Γ = 2, com o ponto do artigo (20 nós, 3 navios) destacado | barras em escala log |
| `f5_rotas_<inst>.png` | Mapa e janelas de tempo da **solução ótima** com Γ = 0 e com Γ = 3, lado a lado, em uma instância-exemplo (`inst_c15_n3_s66`, a de maior custo de proteção entre as de 15 cargas: 14,4 % em Γ = 3) | reaproveita `desenhar_mapa` e `desenhar_janelas` de `visualizar_instancia.py` |

**Reaproveitamento na F5:** as funções de `visualizar_instancia.py` desenham `inst["plano_referencia"]`. A F5 passa uma cópia da instância com `plano_referencia` substituído pelas `rotas` do JSON da solução, de `resultados/solucoes/`. Assim o visualizador não precisa mudar.

---

## 6. Arquitetura e Arquivos

| Arquivo | Ação | Conteúdo |
|:--|:--|:--|
| `referencia/agra2013.json` | novo | Transcrição da §2. Cada tabela é uma lista de linhas `{n, k, nivel, formulacao, valor, nao_resolvidas}`, mais os metadados do protocolo (§2.1) e a página de origem |
| `comparar_artigo.py` | novo | (a) confere as linhas "av" (§2.8); (b) gera `resultados/comparacao.md` com as tabelas lado a lado e os indicadores H1–H6; (c) gera as figuras F1–F5. Flag `--sem-figuras`. Reaproveita `ler()`, `media()` e `tabela()` de `tabelas_artigo.py` e `contagem_cenarios()` de `robusto_comum.py` |
| `resultados/comparacao.md` | gerado | Tabelas e indicadores, com uma seção "Discussão" preenchida depois da revisão dos números |
| `resultados/figuras/*.png` | gerado | F1–F5 |
| `README.md` | editar | Novo passo 7: "Comparar com o artigo e gerar figuras" |

**Dependências:** nenhuma nova; `matplotlib` já está no `requirements.txt`.

**O que não muda:**
* o solver, o CSV e o `tabelas_artigo.py`, que só são importados;
* as soluções da SPEC-002 continuam sendo a única fonte dos nossos números.

---

## 7. Plano de Validação

- [ ] **Transcrição:** a conferência automática das linhas "av" passa, e a única exceção é a da Tabela 4 (\|N\| = 30, RI Det/Low), listada como inconsistência do artigo.
- [ ] **Releitura manual:** a aluna confere uma amostra do JSON contra o PDF, com pelo menos uma linha de cada tabela.
- [ ] **Consistência interna:** os nossos números em `comparacao.md` são iguais aos de `tabelas.md`. O script compara os dois e falha se houver diferença.
- [ ] **F5:** as rotas desenhadas são as do JSON da solução, e o custo exibido bate com `valor_fo`.
- [ ] **Reprodutibilidade:** rodar `python comparar_artigo.py` duas vezes gera `comparacao.md` idêntico.
- [ ] **Revisão visual:** em cada figura, os eixos têm unidade, a escala log está indicada e a legenda separa "nosso" de "artigo".

---

## 8. Notas da Implementação

Ajustes feitos durante a implementação, sem alterar o escopo:

* **Conferência das linhas "av" por intervalos.** Cada valor publicado foi tratado como o intervalo de arredondamento das suas casas decimais. Uma linha passa quando o intervalo da média intersecta o do "av". Resultado: 34 de 36 linhas batem, e as 2 exceções são as previstas em §2.8.
* **Vereditos com regra explícita.** Cada hipótese tem uma regra numérica, impressa junto do veredito em `comparacao.md`:
  * na H2, o veredito "Inconclusivo" informa quantas células confirmam;
  * na H3 e na H4, o veredito usa só o grupo de 15 cargas, porque os tempos dos grupos menores ficam abaixo de 0,1 s;
  * na H5, ficam fora do veredito os grupos com uma só instância (8 cargas).
* **Discussão em arquivo separado.** O texto fica em `referencia/discussao.md` e é incluído em `comparacao.md` a cada execução. Assim, rodar o script de novo não apaga o texto.
* **Figuras.** A paleta é a de referência da skill `dataviz`, nas posições 1 a 4. Não deu para rodar o validador, porque não há `node` na máquina; a skill documenta essa ordem como validada para séries adjacentes. Os rótulos diretos foram retirados porque colidiam, e as legendas identificam todas as séries. A F3 usa escala linear nos painéis "nosso" e logarítmica nos do artigo, por causa da diferença de magnitude (nota no rodapé da figura).
* **Instância da F5.** `inst_c15_n3_s66` é a de maior custo de proteção entre as de 15 cargas (14,4 %); no conjunto todo, a maior é `inst_c05_n2_s47` (21,1 %). O custo recalculado a partir das rotas bate com `valor_fo` nas duas soluções.
* **Resultado.** H1, H3, H4 e H5 confirmam; H2 é inconclusiva (3 de 12 células); H6 diverge (16 de 28 instâncias são inviáveis no Box). Duas execuções seguidas geram `comparacao.md` idêntico.

---

## 9. Histórico de Aprovações

| Etapa | Responsável | Status | Data |
|:------|:------------|:-------|:-----|
| **Aprovação 1: Documental (Spec & Modelo)** | Aluna (Ana Beatriz) | `Aprovado` | 06/12/2026 |
| **Aprovação 2: Implementação (Código & Resultados)** | Aluna (Ana Beatriz) | `Aprovado` | 06/12/2026 |

