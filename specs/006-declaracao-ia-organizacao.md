# SPEC-006: Declaração do uso de IA e organização da raiz do repositório

> **Status:** ✅ CONCLUÍDO — Aprovação 2 em 07/12/2026

---

## 1. Contexto e Motivação

O trabalho foi desenvolvido com assistentes de IA generativa, no fluxo de duas aprovações descrito no README. O repositório vai ser avaliado pelo professor. A aluna decidiu (07/12/2026):
1. **declarar o uso de IA** no README e no relatório final, de forma clara;
2. **organizar a raiz** do repositório: os arquivos de configuração dos assistentes saem da raiz e vão para uma pasta própria. **Nada é apagado do histórico**, e a pasta fica visível no GitHub.

**Fora do escopo:** reescrever o histórico do Git e esconder arquivos. Os commits continuam com a linha `Co-Authored-By`, coerente com a declaração.

---

## 2. Mudanças

| Item | Antes | Depois |
|:--|:--|:--|
| Regras do projeto para os assistentes | `GEMINI.md`, `AGENTS.md` na raiz | `ferramentas-ia/GEMINI.md`, `ferramentas-ia/AGENTS.md` |
| Habilidades dos assistentes | `skills/` e a cópia idêntica `.agents/skills/` | só `ferramentas-ia/skills/`; a cópia duplicada sai (o `diff -r` não mostra diferenças) |
| Links internos | `AGENTS.md` aponta para `GEMINI.md` por caminho absoluto `file:///c:/...` | link relativo |
| Explicação da pasta | — | `ferramentas-ia/README.md` |
| README principal | árvore com os arquivos na raiz | árvore atualizada e nova seção **"Uso de ferramentas de IA"** |
| Relatório (§2.4) | — | um parágrafo de declaração |
| PDF do relatório | o README apontava para `relatorio/relatorio_final.pdf` | menções retiradas: o PDF vai ao professor por e-mail (decisão da aluna, 07/12/2026) |

**Texto da declaração (README e relatório):**
> O desenvolvimento contou com assistentes de IA generativa na escrita de código, especificações e texto. A aluna definiu o escopo e o método, aprovou cada especificação antes da implementação e revisou o código, os resultados e o texto. A correção não depende da IA: um validador independente confere todas as soluções, e um script confere cada número do relatório com os arquivos de resultados.

**Efeito colateral:** com `AGENTS.md` e `GEMINI.md` fora da raiz, os assistentes deixam de carregar essas regras sozinhos. A regra de duas aprovações e a proibição de commit sem ordem continuam valendo e passam a ser lembradas por quem conduz a sessão.

---

## 3. Plano de Validação

- [x] `git status` mostra os arquivos como movidos (`R`), não apagados, exceto a cópia duplicada em `.agents/`.
- [x] Nenhuma referência quebrada: `grep` por `GEMINI.md`, `AGENTS.md` e `skills/` fora de `ferramentas-ia/`.
- [x] `python relatorio/empacotar.py` passa, e o relatório continua com no máximo 10 páginas (a aluna confere no Overleaf).
- [x] Revisão da aluna sobre o texto da declaração (por exemplo, se quer citar os assistentes pelo nome).

---

## 4. Histórico de Aprovações

| Etapa | Responsável | Status | Data |
|:------|:------------|:-------|:-----|
| **Aprovação 1: Documental** | Aluna (Ana Beatriz) | `Aprovado` (proposta aceita na conversa: "pode fazer o 1 e o 2") | 07/12/2026 |
| **Aprovação 2: Implementação** | Aluna (Ana Beatriz) | `Aprovado` | 07/12/2026 |
