# Otimização Inteira: Roteamento Robusto de Navios com Janelas de Tempo (VRPTW Robusto)

Repositório acadêmico de **Pesquisa Operacional e Otimização Inteira**, desenvolvido por **Ana Beatriz Scalabrini**. O projeto aborda o problema de roteamento de veículos com janelas de tempo e tempos de viagem incertos sob condições climáticas adversas na navegação industrial de cabotagem, inspirado na formulação de **Agra et al. (2013)** (*"The robust vehicle routing problem with time windows"*, *Computers & Operations Research*).

## 📄 Entregáveis

| O quê | Onde |
|:--|:--|
| **Relatório final** (LaTeX) | [`relatorio/main.tex`](relatorio/main.tex), com os apêndices gerados em [`relatorio/gerado/`](relatorio/gerado/) |
| Apresentação (Beamer, 15 min) | [`apresentacao/main.tex`](apresentacao/main.tex) e [`apresentacao/roteiro.md`](apresentacao/roteiro.md) |
| Resultados e comparação com o artigo | [`resultados/comparacao.md`](resultados/comparacao.md), [`resultados/tabelas.md`](resultados/tabelas.md), [`resultados/verificacoes.md`](resultados/verificacoes.md) |

**Em resumo:** implementamos as formulações (T-RI), com geração de cenários, e (T-PI), *branch-and-cut* com desigualdades de caminho, do artigo, usando o Gurobi 13. Rodamos 28 instâncias sintéticas com Γ ∈ {0, 1, 2, 3} e o conjunto Box, nas duas formulações (280 execuções). Todas as soluções passaram por um validador independente, e as duas formulações deram o mesmo resultado em todos os casos. Das seis conclusões do artigo, quatro se confirmaram; as duas divergências estão explicadas no relatório (Seção 4).

Para reproduzir tudo do zero, veja [Reproduzir todos os resultados](#-reproduzir-todos-os-resultados).

---

## 🎯 Metodologia: Spec-Driven Development (SDD)

Este repositório adota estritamente o paradigma **Spec-Driven Development** em conjunto com a assistência de Inteligência Artificial. 

### Regra de Ouro: As 2 Aprovações Obrigatórias

Mesmo sendo um projeto individual conduzido em branch única (`main`), nenhuma alteração de código é executada sem passar pelo protocolo de duas etapas:

```text
[Nova Demanda/Etapa]
        │
        ▼
┌──────────────────────────────────────────────┐
│ 1. Especificação em specs/                   │
│    (Definição formal, conjuntos e modelo)    │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
          🛑 APROVAÇÃO 1: DOCUMENTAL
          (Aluna revisa e aprova a spec)
                       │
                       ▼
┌──────────────────────────────────────────────┐
│ 2. Implementação e Testes                    │
│    (Código, execução e validação)            │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
        🛑 APROVAÇÃO 2: IMPLEMENTAÇÃO
        (Aluna valida os testes e resultados)
                       │
                       ▼
              [Commit / Entrega]
```

1. **Aprovação 1 (Documental):** A IA redige ou atualiza a especificação em [`specs/`](specs/) detalhando conjuntos, variáveis, restrições e casos de teste. O código **só** começa a ser escrito após aprovação formal da aluna.
2. **Aprovação 2 (Implementação):** O código é implementado e submetido a baterias de testes e validação independente de viabilidade. Apenas após a confirmação e validação pela aluna a etapa é finalizada.

---

## 🤖 Uso de ferramentas de IA

O desenvolvimento contou com assistentes de IA generativa na escrita de código, especificações e texto. A aluna definiu o escopo e o método, aprovou cada especificação antes da implementação e revisou o código, os resultados e o texto. A correção não depende da IA: um validador independente confere todas as soluções (`validar_solucao.py`), e um script confere cada número do relatório com os arquivos de resultados (`relatorio/empacotar.py`).

As regras dadas aos assistentes e os guias de boas práticas estão em [`ferramentas-ia/`](ferramentas-ia/). Os commits feitos com ajuda de um assistente trazem a linha `Co-Authored-By`.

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
├── relatorio/                 # Relatório final na estrutura pedida pelo professor (SPEC-005)
│   ├── main.tex               # Texto (A4, Times 11): seções 1–6, Bibliografia, Apêndices A–C
│   ├── referencias.bib        # Bibliografia (natbib, autor-ano), com as fontes web
│   ├── gerar_apendices.py     # Gera as tabelas e listagens dos apêndices a partir dos resultados
│   ├── gerado/                # Saída de gerar_apendices.py (incluída com \input)
│   └── empacotar.py           # Confere o .tex/.bib/números e gera o .zip para o Overleaf
│
├── apresentacao/              # Slides Beamer de 15 min (SPEC-004)
│   ├── main.tex               # Slides (tema metropolis, 16:9)
│   ├── roteiro.md             # Fala sugerida e tempo por slide
│   └── empacotar.py           # Confere o .tex e gera o .zip para o Overleaf
│
├── referencia/                # Dados do artigo (SPEC-003)
│   ├── agra2013.json          # Transcrição das Tabelas 1–5 e da ilustração da §5.3
│   └── discussao.md           # Texto da discussão incluído em comparacao.md
│
├── specs/                     # Especificações funcionais e modelos matemáticos
│   ├── TEMPLATE.md            # Modelo padrão para novas especificações
│   ├── 001-vrptw-robusto...   # Formalização do problema e instâncias base
│   ├── 002-solver-robusto...  # Formulações (T-RI)/(T-PI) e plano de experimentos
│   ├── 003-comparacao-art...  # Comparação com o artigo e figuras dos resultados
│   ├── 004-apresentacao-...   # Apresentação de 15 minutos (Beamer)
│   ├── 005-relatorio-final.md # Relatório final (estrutura do professor)
│   └── 006-declaracao-ia...   # Declaração do uso de IA e organização da raiz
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

## 🚀 Como Executar o Projeto

### 1. Clonar e Acessar o Repositório
```bash
git clone https://github.com/anabeatriz-scalabrini/otimizacao-inteira.git
cd "otimizacao-inteira"
```

### 2. Configurar o Ambiente Virtual (`.venv`)
No Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Instale as dependências:
```powershell
pip install -r requirements.txt
```

Configure a licença do Gurobi num arquivo `.env` na raiz (já está no `.gitignore`):
```env
# Opção A: arquivo de licença local
GRB_LICENSE_FILE=C:/caminho/para/gurobi.lic
# Opção B: licença WLS
# WLSACCESSID=...
# WLSSECRET=...
# LICENSEID=...
```

### 3. Gerar Novas Instâncias
O gerador calcula previamente um plano de referência viável, garantindo que toda instância possua solução viável sob incerteza $\Gamma$:
```powershell
# Gerar uma instância com 8 cargas e 2 navios:
python gerar_instancias.py --cargas 8 --navios 2

# Gerar uma bateria completa de instâncias:
python gerar_instancias.py --cargas 5 10 15 --navios 1 2 3 --replicas 3 --saida dados
```

### 4. Visualizar Rotas e Janelas de Tempo
Gera figuras em PNG com o mapa dos portos (origem/destino/lastro) e o gráfico de janelas de tempo nominais vs. pior caso sob incerteza:
```powershell
# Visualizar uma instância específica e exibir na tela:
python visualizar_instancia.py dados/inst_c08_n2_s42.json --gama 2 --mostrar

# Gerar imagens para todas as instâncias da pasta:
python visualizar_instancia.py dados/
```

### 5. Resolver o VRPTW Robusto (SPEC-002)
Duas formulações de Agra et al. (2013): **(T-RI)**, com geração de cenários, e **(T-PI)**, branch-and-cut com desigualdades de caminho:
```powershell
# Uma instância, Γ = 2, formulação RI, salvando a solução:
python solver_robusto.py dados/inst_c05_n1_s42.json --gama 2 --formulacao ri --saida sol.json

# Conjunto Box (todos os arcos podem atrasar), formulação PI com torneio:
python solver_robusto.py dados/inst_c05_n1_s42.json --box --formulacao pi --torneio

# Validar a solução de forma independente:
python validar_solucao.py dados/inst_c05_n1_s42.json sol.json
```

### 6. Reproduzir os Experimentos do Artigo
```powershell
# Bateria completa: 28 instâncias × Γ ∈ {0,1,2,3,box} × {RI, PI} (retoma execuções já feitas)
python rodar_experimentos.py
# Só as instâncias de 5 cargas:
python rodar_experimentos.py --cargas 5

# Gerar as Tabelas 1–5 em resultados/tabelas.md:
python tabelas_artigo.py
```

### 7. Comparar com o Artigo e Gerar as Figuras
Lê `resultados/experimentos.csv` e a transcrição `referencia/agra2013.json`, confere a transcrição e a consistência com `tabelas.md`, avalia as hipóteses H1–H6 do artigo e gera as figuras:
```powershell
# resultados/comparacao.md + resultados/figuras/f1..f5*.png
python comparar_artigo.py
# Só o markdown:
python comparar_artigo.py --sem-figuras
```

### 8. Gerar a Apresentação para o Overleaf
Confere o `main.tex` (estrutura, figuras e números citados) e gera `apresentacao/apresentacao_overleaf.zip`:
```powershell
python apresentacao/empacotar.py
```
No Overleaf: **New Project → Upload Project**, escolha o `.zip` e compile com **pdfLaTeX**. A fala sugerida está em `apresentacao/roteiro.md`.

### 9. Gerar o Relatório Final
Roda `relatorio/gerar_apendices.py` (tabelas dos apêndices a partir de `resultados/` e `dados/`), confere o `main.tex` (estrutura LaTeX, ordem das seções pedidas pelo professor, figuras, citações e números citados) e gera `relatorio/relatorio_overleaf.zip`:
```powershell
python relatorio/empacotar.py
```
No Overleaf, envie o `.zip` como na apresentação e compile com **pdfLaTeX** (o BibTeX roda automaticamente).

---

## 🔁 Reproduzir todos os resultados

Da raiz do repositório, com o ambiente e a licença configurados (passo 2), nesta ordem:
```powershell
# 1. Instâncias (já versionadas em dados/; regerar dá os mesmos arquivos, pois as sementes são fixas)
python gerar_instancias.py --cargas 5 10 15 --navios 1 2 3 --replicas 3 --saida dados
python gerar_instancias.py --cargas 8 --navios 2
python visualizar_instancia.py dados/

# 2. Experimentos: 28 instâncias × 5 níveis × 2 formulações = 280 execuções + verificações
python rodar_experimentos.py --refazer

# 3. Tabelas, comparação com o artigo e figuras
python tabelas_artigo.py
python comparar_artigo.py

# 4. Apêndices e pacote do relatório
python relatorio/empacotar.py
```
Os valores ótimos e as inviabilidades se reproduzem. Os tempos mudam de uma máquina para outra, e o número de cenários e de cortes pode variar um pouco se a versão do Gurobi ou o hardware forem outros, porque o caminho do *branch-and-bound* muda.

---

## 📚 Referência Bibliográfica
* **Agra, A., Christiansen, M., Figueiredo, R., Hvattum, L. M., Poss, M., & Requejo, C. (2013).** *The robust vehicle routing problem with time windows.* Computers & Operations Research, 40(3), 856–866.
