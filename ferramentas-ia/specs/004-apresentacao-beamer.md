# SPEC-004: Apresentação de 15 minutos (Beamer, para o Overleaf)

> **Status:** ✅ CONCLUÍDA — Aprovação 1 (06/12/2026) e Aprovação 2 (06/12/2026)

---

## 1. Contexto e Motivação

As SPECs 001 a 003 concluíram o modelo, os experimentos e a comparação com Agra et al. (2013). Falta a **apresentação oral de 15 minutos**. Não há modelo exigido pela disciplina.

**Objetivo:** gerar um projeto Beamer completo que se compila no Overleaf sem ajustes, com um roteiro de fala cronometrado.

**Fluxo combinado (opção 1):**
1. a IA gera os arquivos e um `.zip`;
2. a aluna faz **New Project → Upload Project** no Overleaf;
3. os ajustes posteriores voltam para o repositório e geram um novo `.zip`.

**Fora do escopo:**
* sincronização com o Overleaf por Git;
* novos experimentos;
* o relatório escrito.

---

## 2. Público e mensagem

* **Público:** professor e turma de Otimização Inteira. Já conhecem PLI, Big-M e branch-and-cut; não conhecem o artigo.
* **Mensagem central:** *"Reproduzimos as duas formulações robustas de Agra et al. em instâncias próprias, validamos tudo de forma independente e confirmamos 4 das 6 conclusões do artigo. As 2 restantes têm causa identificada."*
* **Ritmo:** cerca de 1 minuto por slide de conteúdo. Fórmulas só onde forem a ideia central: o conjunto de incerteza, a PD e as duas formulações.

---

## 3. Roteiro (16 slides + 3 de reserva)

| # | Slide | Conteúdo | Fonte | Tempo |
|:--|:--|:--|:--|--:|
| 1 | Título | Título, autora, disciplina, data | — | 0:15 |
| 2 | Motivação | Navegação industrial: atrasos por mau tempo propagam pela rota. Uma rota "ótima" pode ficar inviável | §5.1 do artigo | 0:45 |
| 3 | O problema | Cargas como nós (coleta + entrega), frota heterogênea, sem depósito (o → d), janelas de tempo, custo mínimo | SPEC-001 | 1:00 |
| 4 | Incerteza orçamentada | $\mathcal T^k_\Gamma$ (no máximo Γ arcos atrasados por navio) e o caso Box. Intuição: Γ controla a proteção | SPEC-002 §2.3 | 1:00 |
| 5 | Checar uma rota no pior caso | Recorrência α(i, γ) da Prop. 10, em O(rΓ), e o traceback dos arcos atrasados | SPEC-002 §2.4 | 1:00 |
| 6 | (T-RI): geração de cenários | Mestre (1)-(3), (18)-(19) com Big-M justo; laço "resolve → PD → adiciona cenário" | SPEC-002 §3 | 1:15 |
| 7 | (T-PI): branch-and-cut | MTZ + desigualdades de caminho (26) como lazy constraints; menor subcaminho inviável | SPEC-002 §4 | 1:00 |
| 8 | Instâncias | Gerador com plano de referência (viável até Γ = 3); 28 instâncias, 5 a 15 cargas, 1 a 3 navios. Figura de uma instância | SPEC-001, `dados/figuras/inst_c08_n2_s42.png` | 0:45 |
| 9 | Protocolo e validação | 28 instâncias × 5 níveis de Γ × 2 formulações = 280 execuções; validador independente, RI = PI, monotonicidade, força bruta: **0 problemas** | `resultados/verificacoes.md` | 0:45 |
| 10 | Redução de cenários | F4: de ≈ 10¹³ cenários para ≈ 2,5 × 10⁴; a RI usa só de 1 a 5 (H1) | F4, H1 | 0:45 |
| 11 | O que a robustez muda | F5: a rota determinística estoura C4, C5 e C12; a robusta custa 14,4 % a mais e cumpre todas as janelas | F5 | 1:15 |
| 12 | Custo da proteção | F1: custo pequeno, que satura entre Mid e High (H5) | F1, H5 | 1:00 |
| 13 | Tempo RI × PI | F2: a RI é melhor no determinístico e pior com Γ > 0 (H3 e H4) | F2, H3, H4 | 1:00 |
| 14 | Onde divergimos | H2: sem torneio, há bem menos cortes (F3). H6: Box inviável em 16/28 instâncias (efeito do gerador) | F3, H2, H6 | 1:00 |
| 15 | Placar das hipóteses | Tabela H1–H6 com os vereditos; nota sobre o erro de soma na Tabela 4 do artigo | `comparacao.md` | 0:30 |
| 16 | Conclusões | Reprodução bem-sucedida; limitações (escala, sem torneio); próximos passos (torneio, instâncias maiores) | discussão | 0:45 |
| — | **Total** | | | **≈ 14:00** |
| R1 | Reserva: tabelas | Tabelas 1, 2 e 5 lado a lado (nosso × artigo) | `comparacao.md` | — |
| R2 | Reserva: tempos | Tempos completos por (\|C\|, \|K\|) | `tabelas.md` | — |
| R3 | Referências | Agra et al. (2013), Bertsimas & Sim (2004), Ascheuer et al. (2000) | — | — |

Sobra cerca de 1 minuto de margem para perguntas no meio. Os slides de reserva ficam depois de `\appendix`, para o caso de perguntas.

**Regra de conteúdo:** todo número nos slides sai de `resultados/` (comparacao.md, tabelas.md e verificacoes.md). Nenhum número é digitado de memória.

---

## 4. Decisões de forma

| Item | Decisão |
|:--|:--|
| Classe | `beamer`, 16:9 (`aspectratio=169`), `pdflatex` (padrão do Overleaf) |
| Tema | `metropolis`, já incluído no TeX Live do Overleaf, com `progressbar=frametitle` e a cor de destaque `#257de0` (a mesma azul das figuras) |
| Idioma | `babel` `brazil`, `inputenc` utf8 |
| Pacotes | `amsmath`, `booktabs`, `graphicx`, `tikz` (só para o diagrama do laço da RI no slide 6, se couber; senão, uma lista) |
| Texto | No máximo cerca de 4 itens por slide; a fala fica no roteiro |
| Figuras | As PNGs de `resultados/figuras/` sem alteração, mais `dados/figuras/inst_c08_n2_s42.png` |

---

## 5. Arquivos

| Arquivo | Ação | Conteúdo |
|:--|:--|:--|
| `apresentacao/main.tex` | novo | Os slides 1 a 16 e R1 a R3 |
| `apresentacao/roteiro.md` | novo | Fala sugerida por slide, com o tempo acumulado |
| `apresentacao/empacotar.py` | novo | Monta `apresentacao/apresentacao_overleaf.zip` com `main.tex` e as figuras usadas (lidas dos `\includegraphics`), sem duplicar PNGs no repositório; falha se faltar alguma figura |
| `apresentacao/apresentacao_overleaf.zip` | gerado | Arquivo enviado ao Overleaf. Fica no `.gitignore` e é regenerado sob demanda |
| `.gitignore` | editar | Ignorar o `.zip` |
| `README.md` | editar | Passo 8: gerar o pacote da apresentação |

---

## 6. Plano de Validação

Não há LaTeX instalado na máquina, então a compilação definitiva acontece no Overleaf.

- [ ] **Verificações estáticas** (em `empacotar.py`):
  - todo `\begin{...}` tem o seu `\end{...}` e as chaves estão balanceadas;
  - toda figura citada existe;
  - nenhum caractere fora de UTF-8.
- [ ] **Conferência dos números:** cada número dos slides é procurado em `resultados/*.md` por uma lista de checagem no próprio `empacotar.py`. Se algum não for encontrado, o script avisa.
- [ ] **Compilação no Overleaf:** a aluna sobe o `.zip` e informa se houve erro ou aviso, e manda um print se algo estiver estranho. A IA corrige e gera um novo `.zip`.
- [ ] **Tempo:** a soma do roteiro fica entre 13 e 15 min; a aluna faz um ensaio cronometrado.
- [ ] **Revisão visual:** a aluna revisa no PDF do Overleaf se há texto saindo do slide e se as figuras estão legíveis.

*Alternativa, se a aluna quiser:* instalar o TinyTeX ou o MiKTeX localmente, para a IA compilar e revisar o PDF antes de enviar. Isso é opcional e exige autorização, porque instala software.

---

## 7. Notas da Implementação

* **Slides:** 16 slides de conteúdo, mais um slide "Obrigada! Perguntas?" (estilo `standout` do metropolis) e 3 de reserva depois de `\appendix`, sem numeração no contador principal (`appendixnumberbeamer`). O laço da RI (slide 6) virou uma lista numerada, sem TikZ, para reduzir o risco de erro de compilação.
* **Verificações (`empacotar.py`):**
  * estrutura: chaves e `\begin`/`\end` balanceados. Testei com erros introduzidos de propósito, e os dois tipos são acusados;
  * as 6 figuras existem;
  * 24 números dos slides foram conferidos nas fontes em `resultados/`, `referencia/` e `specs/`. Na primeira execução, a conferência apontou uma fonte errada, que foi corrigida: o custo de Γ = 0 é 4011,55, arredondado para 4011,6 no slide.
* **Compilação:** não foi feita localmente, porque não há LaTeX instalado. A aluna compilou no Overleaf (pdfLaTeX) sem erros em 06/12/2026.
* **Fato apurado no PDF:** os autores do artigo são Agra, Christiansen, Figueiredo, Hvattum, Poss e Requejo. Os slides usam essa lista. A referência no `README.md`, que citava "Lagergren" e "Neves", foi corrigida.

---

## 8. Histórico de Aprovações

| Etapa | Responsável | Status | Data |
|:------|:------------|:-------|:-----|
| **Aprovação 1: Documental (Spec & Roteiro)** | Aluna (Ana Beatriz) | `Aprovado` | 06/12/2026 |
| **Aprovação 2: Implementação (Slides & Validação)** | Aluna (Ana Beatriz) | `Aprovado` | 06/12/2026 |
