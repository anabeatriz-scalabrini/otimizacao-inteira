# Otimização Inteira: Roteamento Robusto de Navios com Janelas de Tempo (VRPTW Robusto)

Repositório acadêmico de **Pesquisa Operacional e Otimização Inteira**, desenvolvido por **Ana Beatriz Scalabrini**. O projeto aborda o problema de roteamento de veículos com janelas de tempo e tempos de viagem incertos sob condições climáticas adversas na navegação industrial de cabotagem, inspirado na formulação de **Agra et al. (2013)** (*"The robust vehicle routing problem with time windows"*, *Computers & Operations Research*).


**Em resumo:** implementamos as formulações (T-RI), com geração de cenários, e (T-PI), *branch-and-cut* com desigualdades de caminho, do artigo, usando o Gurobi 13. Rodamos 28 instâncias sintéticas com Γ ∈ {0, 1, 2, 3} e o conjunto Box, nas duas formulações (280 execuções). Todas as soluções passaram por um validador independente, e as duas formulações deram o mesmo resultado em todos os casos. Das seis conclusões do artigo, quatro se confirmaram; as duas divergências estão explicadas no relatório (Seção 4).

---


## Uso de ferramentas de IA

O desenvolvimento contou com assistentes de IA generativa na escrita de código, especificações e texto. Foram definidos escopo e método, cada especificação passou por aprovação antes da implementação e ao final houve revisão do código, dos resultados e do texto. A correção não dependeu da IA: um validador independente confere todas as soluções (`validar_solucao.py`), e um script confere cada número do relatório com os arquivos de resultados (`relatorio/empacotar.py`).

---

## 📂 Estrutura do Repositório

```text
Otimização Inteira/
├── README.md                  # Documentação principal do projeto
├── .gitignore                 # Arquivos ignorados pelo Git (venv, logs de solvers, etc.)
│
├── requirements.txt           # Dependências (matplotlib, gurobipy 13, python-dotenv)
├── .env                       # Licença do Gurobi (NÃO versionado)
│
├── gerar_instancias.py        # Gerador sintético de instâncias do problema
├── visualizar_instancia.py    # Visualizador de mapas de rotas e janelas de tempo
├── robusto_comum.py           # PD da Prop. 10, pré-processamento, contagem de cenários
├── solver_robusto.py          # Formulações (T-RI) e (T-PI) de Agra et al. (2013)
├── validar_solucao.py         # Validador independente (enumeração exaustiva + força bruta)
├── rodar_experimentos.py      # Bateria instâncias × Γ × formulações + verificações cruzadas
├── tabelas_artigo.py          # Análogos das Tabelas 1–5 do artigo
├── comparar_artigo.py         # Comparação com os números do artigo + figuras (SPEC-003)
│
├── ferramentas-ia/            # Configuração dos assistentes de IA (não é necessária para rodar)
│   ├── GEMINI.md              # Regras do projeto para os assistentes
│   ├── AGENTS.md              # Resumo das regras, apontando para o GEMINI.md
│   └── skills/                # Boas práticas: modelagem, validação e experimentos
│
├── dados/                     # Instâncias de teste geradas e gráficos
│   ├── resumo.csv             # Tabela com métricas consolidadas das instâncias
│   ├── inst_*.json            # Arquivos de instâncias em JSON
│   └── figuras/               # Gráficos com mapas de rotas e janelas de tempo
│
└── resultados/                # Saídas dos experimentos (SPEC-002)
    ├── solucoes/*.json        # Uma solução por (instância, formulação, Γ)
    ├── experimentos.csv       # Métricas consolidadas
    ├── verificacoes.md        # Validador, RI × PI, monotonicidade e força bruta
    ├── tabelas.md             # Tabelas 1–5 reproduzidas
    ├── comparacao.md          # Nosso × artigo, hipóteses H1–H6 e discussão (SPEC-003)
    └── figuras/               # F1–F5: proteção, tempos, cenários/cortes, redução, rotas
```
---

## 📚 Referência Bibliográfica
* **Agra, A., Christiansen, M., Figueiredo, R., Hvattum, L. M., Poss, M., & Requejo, C. (2013).** *The robust vehicle routing problem with time windows.* Computers & Operations Research, 40(3), 856–866.
