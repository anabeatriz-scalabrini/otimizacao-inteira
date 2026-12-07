# SPEC-002: Reprodução dos Experimentos de Agra et al. (2013) — Formulações (T-RI) e (T-PI)

> **Status:** ✅ CONCLUÍDA — Aprovação 1 (18/11/2026) e Aprovação 2 (23/11/2026) — revisão 2

---

## 0. Revisão desta spec (o que mudou em relação à revisão 1)

A revisão 1 propunha uma linearização por dualidade com variáveis $p_{ij}^k, q^k$ e horários $w_i^k$ **fixos** (não ajustáveis). Essa formulação foi descartada porque:

1. **Não é o método do artigo.** Agra et al. (2013) propõem duas formulações: **(T-RI)**, com recurso ajustável e geração de cenários (§4.1), e **(T-PI)**, com desigualdades de caminho e branch-and-cut (§4.2). A dualização estática é justamente a abordagem que o artigo descarta (§3.2: com horários fixos para todos os cenários, o problema "is likely to be infeasible").
2. **Erro matemático na (R7).** A restrição somava $\Gamma q^k + \sum_{(r,s)\in A^k} p_{rs}^k$ (o atraso de pior caso da rota **inteira**) em **cada** arco, em vez de acumular o atraso ao longo do caminho. O resultado não corresponde a nenhum conjunto de incerteza do artigo.

Esta revisão implementa as duas formulações do artigo, os resultados teóricos que elas usam (Props. 1, 2, 3, 4, 7 e 10) e o protocolo experimental da §5.3 (Tabelas 1–5), adaptado às nossas instâncias.

---

## 1. Contexto e Motivação

O artigo resolve o VRPTW com tempos de viagem no **poliedro de incerteza orçamentado** de Bertsimas & Sim. Para cada navio $k$, no máximo $\Gamma$ arcos atingem simultaneamente seu tempo de pico. Uma rota só é aceita se for viável para **todas** as realizações do conjunto de incerteza.

**Objetivo:** implementar (T-RI) e (T-PI), resolver as 28 instâncias de `dados/` e reproduzir as análises das Tabelas 1–5 do artigo: cenários gerados, cortes gerados, tempos de solução e custo da proteção.

**Fora do escopo:**
* a formulação em camadas (T-LF) da Tabela 3, que vem de outro trabalho (ref. [1] do artigo);
* a separação heurística de cortes sobre soluções **fracionárias** (Kallehauge et al.). Separamos apenas soluções inteiras (lazy constraints). Justificativa: as instâncias têm até 15 cargas, e a separação inteira já basta para a corretude.

---

## 2. Notação Comum

### 2.1 Conjuntos

| Símbolo | Descrição |
|:--|:--|
| $C=\{1,\dots,n\}$ | Cargas (cada nó = coleta + entrega, §5.1 do artigo) |
| $K=\{0,\dots,m-1\}$ | Navios |
| $o$, $d$ | Origem e destino artificial. No JSON, são os rótulos `"o"` e `"d"` de cada navio |
| $N = C\cup\{o,d\}$ | Nós |
| $A^k$ | Arcos do navio $k$ (lista `arcos` do JSON, filtrada por `navio == k`); já respeita a compatibilidade navio-carga |
| $A=\bigcup_k A^k$ | Arcos indexados apenas por $(i,j)$, sem o navio. Usado nos cenários diagonais (Prop. 4) |
| $A_T=\{(i,j)\in A: j\neq d\}$ | Arcos com restrição temporal (o nó $d$ não tem janela) |

### 2.2 Parâmetros

| Símbolo | Descrição | JSON |
|:--|:--|:--|
| $c^k_{ij}$ | Custo [kUSD] | `arcos[].custo` |
| $\bar t^k_{ij}$ | Tempo nominal [dias] (inclui serviço e navegação) | `arcos[].t_barra` |
| $\hat t^k_{ij}$ | Atraso máximo [dias] | `arcos[].t_chapeu` |
| $[a_i,b_i]$ | Janela de início de atendimento da carga $i$ | `janela_inicio`, `janela_fim` |
| $a_o=b_o=0$ | Os navios partem da origem no instante 0 | — |
| $\Gamma\in\mathbb{Z}_{\ge0}$ | Orçamento: no máximo $\Gamma$ arcos atrasados por navio | entrada (CLI) |

### 2.3 Conjunto de incerteza (§4 e §4.1.2 do artigo)

$$\mathcal T^k_\Gamma=\Big\{t^k:\ t^k_{ij}=\bar t^k_{ij}+\delta^k_{ij}\hat t^k_{ij},\ 0\le\delta^k_{ij}\le1,\ \textstyle\sum_{ij}\delta^k_{ij}\le\Gamma\Big\},\qquad \mathcal T_\Gamma=\textstyle\prod_k\mathcal T^k_\Gamma .$$

* **Box** (Tabela 5): $\mathcal T_{box}=\prod_{k,(i,j)}[\bar t^k_{ij},\bar t^k_{ij}+\hat t^k_{ij}]$. Pela Prop. 2, ele equivale ao cenário único $\{\bar t+\hat t\}$.
* **Cenário diagonal** (Props. 4 e 7): um conjunto $D\subseteq A$ com $|D|\le\Gamma$ define $t^k_{ij}(D)=\bar t^k_{ij}+\hat t^k_{ij}\cdot[(i,j)\in D]$ para **todo** $k$. Vale $t(D)\in\mathcal T_\Gamma$, porque cada navio sofre no máximo $|D|\le\Gamma$ atrasos.
* **Dominância (Prop. 3):** basta considerar conjuntos $D$ sem dois arcos com a mesma cauda ou a mesma cabeça.

### 2.4 Verificação robusta de um caminho — PD da Proposição 10

Considere o caminho $p=(i_0,i_1,\dots,i_r)$ do navio $k$, com início em $i_0$ no instante $s_0$: $s_0=0$ se $i_0=o$, ou $s_0=a_{i_0}$ para um subcaminho.

$$\alpha(i_0,\gamma)=s_0,\qquad
\alpha(i_j,\gamma)=\max\Big\{a_{i_j},\ \alpha(i_{j-1},\gamma)+\bar t,\ \alpha(i_{j-1},\gamma-1)+\bar t+\hat t\Big\}$$

O último termo só existe para $\gamma\ge1$, e $\bar t,\hat t$ são os do arco $(i_{j-1},i_j)$. O caminho é **robusto-viável** se e somente se $\alpha(i_j,\Gamma')\le b_{i_j}+\varepsilon$ para **todo** $j$ com $i_j\ne d$, onde $\Gamma'=\min\{\Gamma,r\}$ e $\varepsilon=10^{-6}$. O artigo escreve o teste apenas no último nó, mas é preciso testar todos. A complexidade é $O(r\Gamma)$.

**Rastreamento (traceback):** quando há violação, recuperamos o conjunto $D^*$ de até $\Gamma$ arcos que realizam o pior caso até o primeiro nó violado. Esse conjunto é usado pela geração de cenários da (T-RI).

---

## 3. Formulação (T-RI): Desigualdades de Recurso com Recurso Ajustável (§2.1 e §4.1)

### 3.1 Variáveis

| Variável | Domínio | Interpretação |
|:--|:--|:--|
| $x^k_{ij}$ | $\{0,1\}$ | Navio $k$ percorre $(i,j)\in A^k$ (1º estágio) |
| $y_i(s)$ | $[a_i,b_i]$ | Início de atendimento de $i$ no cenário $s\in S$ (2º estágio, **ajustável**). Pela Prop. 1, sem índice $k$ |

### 3.2 Modelo mestre $(S\text{-RI})$ para um conjunto finito de cenários $S$

$$\min\ \sum_{k\in K}\sum_{(i,j)\in A^k}c^k_{ij}x^k_{ij}\tag{1}$$

$$\sum_{k\in K}\sum_{j:(i,j)\in A^k}x^k_{ij}=1\qquad \forall i\in C\tag{2}$$

$$\sum_{j:(j,i)\in A^k}x^k_{ji}-\sum_{j:(i,j)\in A^k}x^k_{ij}=\begin{cases}-1&i=o\\ \ \ 1&i=d\\ \ \ 0&i\in C\end{cases}\qquad\forall k\in K\tag{3}$$

$$a_i\le y_i(s)\le b_i\qquad\forall i\in C,\ s\in S\tag{18}$$

$$y_i(s)-y_j(s)+\sum_{k:(i,j)\in A^k}\max\{b_i+t^k_{ij}(s)-a_j,\,0\}\,x^k_{ij}\le b_i-a_j\qquad\forall (i,j)\in A_T,\ s\in S\tag{19}$$

com $y_o(s)\equiv 0$, ou seja, $a_o=b_o=0$.

* **Big-M justo:** $M^k_{ij}(s)=\max\{b_i+t^k_{ij}(s)-a_j,0\}$, calculado por arco, navio e cenário. Nenhuma constante genérica.
* **Validade:** quando $x^k_{ij}=1$, a (19) impõe $y_j\ge y_i+t^k_{ij}(s)$, e a espera é permitida. Quando $x=0$, ela é implicada pelas janelas. A agregação em $k$ (Prop. 1) é válida porque, pela (2), no máximo um navio usa o arco $(i,j)$.
* A (19) **não** é escrita para arcos que chegam em $d$ nem para o arco $(o,d)$ (navio parado).

### 3.3 Geração de linhas e colunas (§4.1.3)

```
S ← { s0 }                  # s0 = Γ arcos de A com maior max_k t̂ (sem cauda/cabeça repetidas)
repita:
    resolver (S-RI) até a otimalidade (tempo restante do limite global)
    para cada navio k: reconstruir a rota e aplicar a PD da Prop. 10 com Γ
    se todas as rotas forem robusto-viáveis: PARE (ótimo robusto)
    para cada rota violada: D* ← traceback da PD; S ← S ∪ { t(D*) }
```

* Cada cenário adicionado corta a solução corrente, e o número de cenários é finito. Logo, o algoritmo termina.
* Os conjuntos $D^*$ vêm de caminhos e por isso nunca repetem cauda ou cabeça: são cenários não dominados (Prop. 3).
* **Limites:** o valor ótimo de cada mestre é um **limite inferior** válido para o problema robusto. Se o tempo esgotar no meio do laço, reportamos `TIME_LIMIT` e o limite dual do último mestre. O incumbente só é reportado se a PD o certificar como robusto.
* **Casos especiais:** $\Gamma=0$ ⇒ $S=\{\varnothing\}$ (determinístico, uma iteração). **Box** ⇒ $S=\{\bar t+\hat t\}$ (uma iteração, Prop. 2).

### 3.4 Contagem de cenários (reprodução da ilustração da §5.3)

Para cada instância e $\Gamma\in\{1,2\}$, calculamos analiticamente:

* $|\mathrm{ext}(\mathcal T_\Gamma)|=\prod_k\sum_{i=0}^{\Gamma}\binom{|A^k|}{i}$ (sem redução);
* $|\mathrm{diag}(\overline{\mathcal T}_\Gamma)|=\binom{|A|}{\Gamma}$ (Prop. 4 + Prop. 7);
* o número de conjuntos sem cauda ou cabeça repetidas (Prop. 3), por inclusão–exclusão:
  * $\Gamma=1$: $|A|$;
  * $\Gamma=2$: $\binom{|A|}{2}-\sum_v\binom{\deg^+_v}{2}-\sum_v\binom{\deg^-_v}{2}$.

---

## 4. Formulação (T-PI): Desigualdades de Caminho com Branch-and-Cut (§2.2 e §4.2)

### 4.1 Variáveis

| Variável | Domínio | Interpretação |
|:--|:--|:--|
| $x^k_{ij}$ | $\{0,1\}$ | Navio $k$ percorre $(i,j)$ |
| $u_i$ | $[1,n]$ | Ordem MTZ, usada apenas para eliminar subciclos (8) |

### 4.2 Modelo

$$\min (1)\quad \text{s.a.}\ (2),(3),$$

$$u_i-u_j+1\le n\Big(1-\sum_{k:(i,j)\in A^k}x^k_{ij}\Big)\qquad\forall i\ne j\in C\tag{8 – MTZ}$$

$$\sum_{(i,j)\in p}x^k_{ij}\le|p|-1\qquad\forall p\in\mathcal P^k_{\Gamma},\ k\in K\tag{26}$$

$\mathcal P^k_\Gamma$ é o conjunto de caminhos inviáveis sob $\mathcal T^k_\Gamma$, geridos de forma **implícita** (lazy constraints). O MTZ usa o Big-M justo $n$.

### 4.3 Separação (callback `MIPSOL` do Gurobi)

Para cada solução inteira e cada navio $k$:
1. Reconstrua a rota $p=(o,i_1,\dots,i_r,d)$ e aplique a PD (§2.4).
2. Se houver violação no nó $i_{l_2}$ (o primeiro violado), encontre o **menor subcaminho inviável** $i_{l_1},\dots,i_{l_2}$: o maior $l_1$ tal que a PD, iniciando em $a_{i_{l_1}}$ com orçamento $\Gamma$, ainda viole. Isso é válido porque o início real é $\ge a_{i_{l_1}}$ e o adversário pode concentrar os $\Gamma$ atrasos no subcaminho.
3. Adicione a (26) para esse subcaminho. A mesma desigualdade é adicionada para **todo** navio $k'$ que possui todos os arcos do subcaminho e para o qual a PD também acusa inviabilidade.
4. **Desigualdades de torneio** (Ascheuer et al., usadas pelo artigo), opcionais pela flag `--torneio`:
   $\sum_{1\le h<l\le r}x^k_{v_hv_l}\le r-2$.
   Elas só são válidas se inserir nós não reduzir a pior chegada. Por isso o código verifica, por navio, a condição suficiente
   (a) $\bar t_{ih}+\bar t_{hj}\ge\bar t_{ij}$ e (b) $\bar t_{ih}+\bar t_{hj}+\max(\hat t_{ih},\hat t_{hj})\ge\bar t_{ij}+\hat t_{ij}$
   para todas as triplas. Se a condição falhar, o código usa a desigualdade (26) e registra o motivo no log.

---

## 5. Pré-processamento (comum às duas formulações)

* Remover o arco $(i,j)\in A^k$, com $j\ne d$, se $a_i+\bar t^k_{ij}>b_j$ (inviável mesmo no nominal).
* Remover o arco se $\Gamma\ge1$ e $a_i+\bar t^k_{ij}+\hat t^k_{ij}>b_j$ (inviável com um único atraso).
* O número de arcos removidos é registrado no CSV. A flag `--sem-preproc` desliga o pré-processamento.

---

## 6. Decisões de Implementação

### 6.1 Solver e licença

| Item | Valor |
|:--|:--|
| Biblioteca | `gurobipy` (lazy constraints via callback) |
| Licença | Acadêmica. Se `.env` contiver `WLSACCESSID`/`WLSSECRET`/`LICENSEID`, cria-se `gp.Env(params=...)`; senão, usa-se `GRB_LICENSE_FILE` ou o padrão do Gurobi |
| Parâmetros | `MIPGap=1e-6` (para comparar RI × PI), `Seed=0`, `Threads` configurável (padrão 1, para reprodutibilidade de tempo), `TimeLimit` global por execução |

> ⚠️ A licença gratuita do `pip install gurobipy` é limitada a 2000 variáveis e 2000 restrições. A (T-PI) cabe nela em todas as instâncias. A (T-RI), com vários cenários nas instâncias `c15_n3` (~600 restrições (19) por cenário), **precisa da licença acadêmica completa**. Sem ela, essas execuções serão registradas com status `LICENSE_LIMIT`, sem quebrar a bateria.

### 6.2 Arquivos

| Arquivo | Conteúdo |
|:--|:--|
| `robusto_comum.py` | Leitura da instância, pré-processamento, PD da Prop. 10 com traceback, menor subcaminho inviável, contagem de cenários (§3.4), carregamento da licença |
| `solver_robusto.py` | `resolver_ri(...)`, `resolver_pi(...)` e CLI: `python solver_robusto.py dados/inst_c05_n1_s42.json --gama 2 --formulacao ri\|pi [--box] [--torneio] [--tempo 300]` |
| `validar_solucao.py` | Validador **independente** (só biblioteca padrão, sem importar `robusto_comum`) |
| `rodar_experimentos.py` | Bateria: instâncias × $\Gamma$ × formulações → `resultados/experimentos.csv` + `resultados/solucoes/*.json`. Retoma execuções já feitas |
| `tabelas_artigo.py` | Lê o CSV e gera `resultados/tabelas.md` com os análogos das Tabelas 1–5 e da contagem de cenários |
| `requirements.txt` | `matplotlib`, `gurobipy`, `python-dotenv` |
| `README.md` | Atualizado com as instruções do solver e dos experimentos (somente na etapa de implementação) |

### 6.3 Saída por execução (`resultados/solucoes/<inst>_<form>_g<Γ|box>.json`)

```json
{
  "instancia": "inst_c05_n1_s42", "formulacao": "ri", "gama": 2,
  "status": "OPTIMAL", "valor_fo": 1234.56, "limite_dual": 1234.56,
  "gap_pct": 0.0, "tempo_s": 1.23, "nos_bb": 45,
  "iteracoes_ri": 3, "cenarios_gerados": 3, "cortes_gerados": 0,
  "arcos_removidos_preproc": 4,
  "rotas": [{"navio": 0, "sequencia": [3, 4, 2, 1, 5]}],
  "chegadas_nominais": {"1": 53.5}, "chegadas_pior_caso": {"1": 56.2}
}
```

O CSV tem uma linha por execução com as mesmas métricas escalares, além de `n_cargas`, `n_navios`, `n_arcos` e `validado` (resultado do validador independente).

`tempo_s` é o tempo de relógio total. Na RI, ele soma todos os mestres e as verificações por PD. O Gurobi reporta `Runtime` em tempo de relógio, e não CPU. O artigo também reporta tempo de solução.

---

## 7. Validação Independente (`validar_solucao.py`)

Para cada solução com status `OPTIMAL` ou com incumbente robusto:

- [ ] Cada carga é atendida exatamente uma vez, por um navio compatível (o arco existe no JSON)
- [ ] Cada navio tem um único caminho $o\to d$, sem subciclos (reconstrução por sucessores)
- [ ] Programação nominal com espera: $a_i\le w_i\le b_i$
- [ ] **Pior caso por enumeração exaustiva:** todos os subconjuntos de até $\Gamma$ arcos da rota, ou todos os arcos no caso Box. É um método diferente da PD, o que garante independência
- [ ] Custo recalculado bate com a FO: $|\Delta|\le10^{-6}\cdot\max(1,|FO|)$

Validações cruzadas em `rodar_experimentos.py`:
- [ ] **RI × PI:** quando ambos são `OPTIMAL`, $|FO_{RI}-FO_{PI}|\le10^{-4}\max(1,|FO|)$
- [ ] **Preço da robustez monotônico:** $FO(0)\le FO(1)\le FO(2)\le FO(3)\le FO(box)$
- [ ] **Força bruta** em `inst_c05_n1_s42` (5! = 120 sequências): o ótimo exato bate com o solver para cada $\Gamma$

---

## 8. Plano de Experimentos

### 8.1 Protocolo

| Parâmetro | Valor | Artigo |
|:--|:--|:--|
| Instâncias | as 28 de `dados/` (5, 8, 10 e 15 cargas; 1 a 3 navios) | 20 a 50 cargas, 1 a 11 navios |
| $\Gamma$ | $\{0,1,2,3\}$ + **Box** | 0, low, mid, high (+ Box na Tab. 5) |
| Formulações | (T-RI) e (T-PI) | (T-LF), (T-RI), (T-PI) |
| Time limit | 300 s por execução | 1800 s |
| Total | 28 × 5 × 2 = **280 execuções** | — |

As instâncias são menores que as do artigo, porque o gerador garante viabilidade apenas até $\Gamma_{\max}=3$. O Box **não** tem viabilidade garantida, e uma instância Box inviável é um resultado válido (`INFEASIBLE`), não uma falha.

### 8.2 Tabelas reproduzidas (`resultados/tabelas.md`)

| Tabela do artigo | Nosso análogo |
|:--|:--|
| Ilustração §5.3 (redução de cenários) | $|\mathrm{ext}|$, $|\mathrm{diag}|$ e o número após dominância, para $\Gamma=1,2$, por instância |
| Tabela 1 | Média de cenários gerados pela (T-RI) por (nº de cargas, $\Gamma$) |
| Tabela 2 | Média de cortes gerados pela (T-PI) por (nº de cargas, $\Gamma$) |
| Tabelas 3/4 | Tempo médio RI × PI por (cargas, navios, $\Gamma$), com o nº de não resolvidas entre parênteses (contadas como 300 s na média) |
| Tabela 5 | Custo da proteção $(opt_\Gamma-opt_{det})/opt_{det}$ em %, média geométrica de $(1+r)$ menos 1, apenas sobre instâncias com todos os ótimos conhecidos |

### 8.3 Gradualismo

1. **Fase 1 (sanidade):** `inst_c05_n1_s42`, $\Gamma=0$, RI e PI, validador e força bruta.
2. **Fase 2 (robustez):** a mesma instância com $\Gamma\in\{0,1,2,3\}$ e Box. Verificar a monotonicidade e RI = PI.
3. **Fase 3:** as 9 instâncias de 5 cargas (90 execuções).
4. **Fase 4:** bateria completa (280 execuções) e geração das tabelas.

Ao fim de cada fase, apresento os resultados. A Aprovação 2 é pedida ao final da Fase 4. Se algo inesperado aparecer em uma fase intermediária, paro antes de seguir.

---

## 9. Notas da Implementação

Ajustes feitos durante a implementação, sem alterar o modelo:

* **Gurobi 13:** a licença acadêmica é da versão 13, por isso `gurobipy>=13,<14`.
* **Tolerância temporal:** usamos $\varepsilon=10^{-5}$ na PD e no validador, em vez de $10^{-6}$. Na (T-RI), o mestre roda com `IntFeasTol=1e-9` e `FeasibilityTol=1e-8`, para que um $x\approx1$ multiplicado pelo Big-M não gere uma folga que a PD acuse como violação. Se um cenário que já está em $S$ voltar a ser violado, o status vira `NUMERIC`, em vez de entrar em laço infinito.
* **Força bruta:** feita nas instâncias de 1 navio com até 8 cargas, ou seja, as 3 instâncias `c05_n1`. As de 10 cargas teriam 10! sequências cada.
* **Resultado da bateria completa:** 280 execuções em 16,7 s, todas resolvidas (248 `OPTIMAL` e 32 `INFEASIBLE`, estas todas no Box: 16 instâncias × 2 formulações); 0 problemas em `resultados/verificacoes.md`.

---

## 10. Histórico de Aprovações

| Etapa | Responsável | Status | Data |
|:------|:------------|:-------|:-----|
| **Aprovação 1: Documental (Spec & Modelo)** | Aluna (Ana Beatriz) | `Aprovado` | 18/11/2026 |
| **Aprovação 2: Implementação (Código & Resultados)** | Aluna (Ana Beatriz) | `Aprovado` | 23/11/2026 |
