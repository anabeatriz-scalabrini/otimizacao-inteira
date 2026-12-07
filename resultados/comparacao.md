# Comparação com Agra et al. (2013)

Gerado por `comparar_artigo.py` a partir de `resultados/experimentos.csv` e de `referencia/agra2013.json` (SPEC-003). A comparação é **qualitativa**: as nossas instâncias têm 5 a 15 cargas e as do artigo 20 a 50; o solver e o hardware também são outros (SPEC-003 §3).

Correspondência de níveis: Det = Γ 0; Low = Γ 1 (igual ao artigo); Mid = nosso Γ 2 (artigo: 3 a 6); High = nosso Γ 3 (artigo: 5 a 11); Box.

## Conferência da transcrição (linhas "av" das Tabelas 3 e 4)

36 linhas "av" conferidas contra a média das linhas por |K|, considerando o arredondamento de cada valor impresso: 34 batem, 2 não batem.

As divergências abaixo existem no próprio artigo (o texto do PDF foi conferido):

| tabela | \|N\| | formulação | nível | média das linhas | av publicado |
|:--|--:|--:|--:|--:|--:|
| tabela4_tempos | 30 | RI | Det | 1.33 | 1.6 |
| tabela4_tempos | 30 | RI | Low | 3.13 | 3.3 |

A linha "av" da Tabela 5 não é a média aritmética das linhas (é a média geométrica sobre as instâncias) e por isso não é conferida.

## Consistência com `resultados/tabelas.md`

Os nossos números abaixo foram recalculados do CSV e comparados célula a célula com `tabelas.md`: **nenhuma diferença**.

## Redução do número de cenários (ilustração da §5.3)

Médias das instâncias com 3 navios, para comparar com a instância do artigo (20 nós, 3 navios).

| origem | ext Γ=1 | diag Γ=1 | ext Γ=2 | diag Γ=2 | dom Γ=2 |
|:--|--:|--:|--:|--:|--:|
| nosso \|C\|=5, \|K\|=3 | 2.32e+04 | 31 | 6.76e+07 | 465 | 335 |
| nosso \|C\|=10, \|K\|=3 | 8.76e+05 | 111 | 1.10e+11 | 6105 | 5095 |
| nosso \|C\|=15, \|K\|=3 | 8.83e+06 | 240 | 1.01e+13 | 2.86e+04 | 2.52e+04 |
| artigo \|N\|=20, \|K\|=3 | 1.70e+07 | 257 | 2.85e+14 | 6.62e+04 | 2.96e+04 |

## Tabela 1 — Cenários gerados pela (T-RI)

| origem | Low | Mid | High |
|:--|--:|--:|--:|
| nosso \|C\|=5 | 1.11 | 1.44 | 1.44 |
| nosso \|C\|=8 | 2.00 | 3.00 | 4.00 |
| nosso \|C\|=10 | 1.33 | 1.67 | 1.78 |
| nosso \|C\|=15 | 2.33 | 3.67 | 5.22 |
| artigo \|N\|=20 | 2.93 | 7.20 | 7.67 |
| artigo \|N\|=30 | 3.10 | 9.33 | 9.13 |
| artigo \|N\|=40 | 6.67 | 20.70 | 21.70 |
| artigo \|N\|=50 | 7.93 | 22.80 | 23.20 |

## Tabela 2 — Cortes gerados pela (T-PI)

Os nossos cortes são desigualdades de caminho (26) só em soluções inteiras; os do artigo são de torneio, separados também em soluções fracionárias.

| origem | Det | Low | Mid | High |
|:--|--:|--:|--:|--:|
| nosso \|C\|=5 | 1.00 | 0.11 | 0.44 | 0.44 |
| nosso \|C\|=8 | 0.00 | 1.00 | 2.00 | 4.00 |
| nosso \|C\|=10 | 1.44 | 0.89 | 1.33 | 1.33 |
| nosso \|C\|=15 | 3.00 | 6.00 | 11.11 | 12.67 |
| artigo \|N\|=20 | 120 | 251 | 346 | 762 |
| artigo \|N\|=30 | 1210 | 313 | 867 | 795 |
| artigo \|N\|=40 | 25097 | 9501 | 17997 | 17870 |
| artigo \|N\|=50 | 17919 | 10364 | 24547 | 25072 |

## Tabelas 3 e 4 — Tempo médio (s)

Nosso grupo de 15 cargas ao lado da Tabela 3 (|N| = 20), e as linhas "av" de cada grupo ao lado das da Tabela 4. Entre parênteses, execuções não resolvidas no limite de tempo.

| origem | \|K\| | RI Det | RI Low | RI Mid | RI High | PI Det | PI Low | PI Mid | PI High |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| nosso \|C\|=15 | 1 | 0.005 | 0.006 | 0.014 | 0.012 | 0.016 | 0.017 | 0.018 | 0.021 |
| nosso \|C\|=15 | 2 | 0.014 | 0.032 | 0.044 | 0.049 | 0.030 | 0.034 | 0.035 | 0.033 |
| nosso \|C\|=15 | 3 | 0.028 | 0.514 | 0.729 | 2.406 | 0.090 | 0.123 | 0.133 | 0.133 |
| nosso \|C\|=15 | av | 0.016 | 0.184 | 0.262 | 0.822 | 0.046 | 0.058 | 0.062 | 0.062 |
| nosso \|C\|=5 | av | 0.005 | 0.004 | 0.006 | 0.005 | 0.006 | 0.005 | 0.005 | 0.005 |
| nosso \|C\|=8 | av | 0.005 | 0.010 | 0.009 | 0.014 | 0.011 | 0.009 | 0.005 | 0.007 |
| nosso \|C\|=10 | av | 0.008 | 0.015 | 0.011 | 0.013 | 0.014 | 0.009 | 0.009 | 0.010 |
| artigo \|N\|=20 | 1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 |
| artigo \|N\|=20 | 3 | 0.1 | 2.5 | 15.2 | 15.5 | 1.2 | 1.7 | 2.2 | 3.8 |
| artigo \|N\|=20 | 5 | 0.1 | 0.2 | 1.6 | 1.3 | 0.8 | 0.4 | 0.5 | 0.6 |
| artigo \|N\|=20 | av | 0.1 | 0.9 | 5.6 | 5.6 | 0.7 | 0.7 | 0.9 | 1.4 |
| artigo \|N\|=30 | av | 1.6 | 3.3 | 21.2 | 23.4 | 10.4 | 3.5 | 7.7 | 7.3 |
| artigo \|N\|=40 | av | 125 | 176 | 372 | 354 | 281 | 141 | 228 | 226 |
| artigo \|N\|=50 | av | 41 | 260 | 536 | 483 | 520 | 332 | 664 | 661 |

## Tabela 5 — Custo da proteção (% sobre o determinístico)

Média geométrica; entre parênteses, nº de instâncias usadas (nosso).

| origem | \|K\| | Low | Mid | High | Box |
|:--|--:|--:|--:|--:|--:|
| nosso \|C\|=5 | 1 | 0.00 (3) | 0.00 (3) | 0.00 (3) | — |
| nosso \|C\|=5 | 2 | 1.64 (3) | 6.59 (3) | 6.59 (3) | 6.59 (3) |
| nosso \|C\|=5 | 3 | 0.00 (3) | 2.81 (3) | 2.81 (3) | 2.81 (3) |
| nosso \|C\|=5 | av | 0.54 (9) | 3.10 (9) | 3.10 (9) | 4.68 (6) |
| nosso \|C\|=8 | 2 | 1.29 (1) | 2.18 (1) | 20.58 (1) | — |
| nosso \|C\|=8 | av | 1.29 (1) | 2.18 (1) | 20.58 (1) | — |
| nosso \|C\|=10 | 1 | 0.00 (3) | 0.33 (3) | 0.33 (3) | — |
| nosso \|C\|=10 | 2 | 1.75 (3) | 1.75 (3) | 1.91 (3) | — |
| nosso \|C\|=10 | 3 | 0.81 (3) | 1.28 (3) | 1.28 (3) | 2.69 (3) |
| nosso \|C\|=10 | av | 0.85 (9) | 1.12 (9) | 1.17 (9) | 2.69 (3) |
| nosso \|C\|=15 | 1 | 0.13 (3) | 0.57 (3) | 1.38 (3) | — |
| nosso \|C\|=15 | 2 | 1.30 (3) | 2.30 (3) | 2.53 (3) | 3.56 (1) |
| nosso \|C\|=15 | 3 | 3.25 (3) | 8.00 (3) | 10.14 (3) | 10.05 (2) |
| nosso \|C\|=15 | av | 1.55 (9) | 3.57 (9) | 4.61 (9) | 7.84 (3) |
| artigo \|N\|=30 | 1 | 0.11 | 1.65 | 1.65 | 1.65 |
| artigo \|N\|=30 | 4 | 2.77 | 3.33 | 3.33 | 3.33 |
| artigo \|N\|=30 | 7 | 1.71 | 2.38 | 2.41 | 2.41 |
| artigo \|N\|=30 | av | 0.80 | 2.36 | 2.37 | 2.37 |
| artigo \|N\|=40 | 1 | 0.17 | 2.07 | 3.27 | 3.27 |
| artigo \|N\|=40 | 5 | 3.15 | 3.87 | 3.87 | 3.87 |
| artigo \|N\|=40 | 9 | 1.62 | 2.11 | 2.11 | 2.11 |
| artigo \|N\|=40 | av | 0.94 | 2.57 | 2.99 | 2.99 |
| artigo \|N\|=50 | 1 | 0.09 | 1.83 | 2.55 | 2.77 |
| artigo \|N\|=50 | 6 | 2.04 | 2.44 | 2.44 | 2.44 |
| artigo \|N\|=50 | 11 | 1.64 | 2.28 | 2.28 | 2.28 |
| artigo \|N\|=50 | av | 0.68 | 2.17 | 2.42 | 2.49 |

## Hipóteses do artigo (§5.3)

| # | afirmação | veredito |
|:--|:--|:--|
| H1 | A (T-RI) gera pouquíssimos cenários em relação ao total reduzido | **Confirma** |
| H2 | A (T-PI) gera muito mais cortes do que a (T-RI) gera cenários | **Inconclusivo (3 de 12 células > 1)** |
| H3 | A (T-RI) é mais rápida que a (T-PI) no determinístico e mais lenta com Γ > 0 | **Confirma** |
| H4 | O tempo da (T-RI) cresce com Γ; o da (T-PI) quase não muda | **Confirma** |
| H5 | O custo da proteção é pequeno e satura entre Mid e High | **Confirma** |
| H6 | Box ≈ High: vale resolver o Box quando a proteção é alta | **Diverge** |

### H1 — A (T-RI) gera pouquíssimos cenários em relação ao total reduzido

**Veredito: Confirma.** Regra: razão < 1 % em todos os grupos de cargas.

| origem | cenários gerados (Γ=2) | \|dom\| Γ=2 | razão |
|:--|--:|--:|--:|
| nosso \|C\|=5 | 1.44 | 330 | 4.37e-03 |
| nosso \|C\|=8 | 3.00 | 2108 | 1.42e-03 |
| nosso \|C\|=10 | 1.67 | 5014 | 3.32e-04 |
| nosso \|C\|=15 | 3.67 | 2.52e+04 | 1.45e-04 |
| artigo \|N\|=20 (Mid, Γ=3; dom de Γ=2) | 7.20 | 2.96e+04 | 2.43e-04 |

### H2 — A (T-PI) gera muito mais cortes do que a (T-RI) gera cenários

**Veredito: Inconclusivo (3 de 12 células > 1).** Regra: razão cortes ÷ cenários > 1 em todas as células com Γ ≥ 1.

| origem | Low | Mid | High |
|:--|--:|--:|--:|
| nosso \|C\|=5 | 0.10 | 0.31 | 0.31 |
| nosso \|C\|=8 | 0.50 | 0.67 | 1.00 |
| nosso \|C\|=10 | 0.67 | 0.80 | 0.75 |
| nosso \|C\|=15 | 2.57 | 3.03 | 2.43 |
| artigo \|N\|=20 | 86 | 48 | 99 |
| artigo \|N\|=30 | 101 | 93 | 87 |
| artigo \|N\|=40 | 1424 | 869 | 824 |
| artigo \|N\|=50 | 1307 | 1077 | 1081 |

### H3 — A (T-RI) é mais rápida que a (T-PI) no determinístico e mais lenta com Γ > 0

**Veredito: Confirma.** Regra: na linha av de |C|=15, razão t_RI/t_PI < 1 em Det e > 1 em Low, Mid e High. Só |C|=15 entra no veredito: nos grupos menores os tempos médios ficam abaixo de 0.1 s e são dominados pelo overhead do solver.

| origem | Det | Low | Mid | High |
|:--|--:|--:|--:|--:|
| nosso \|C\|=15 \|K\|=1 | 0.33 | 0.34 | 0.82 | 0.59 |
| nosso \|C\|=15 \|K\|=2 | 0.47 | 0.94 | 1.25 | 1.47 |
| nosso \|C\|=15 \|K\|=3 | 0.31 | 4.18 | 5.46 | 18.06 |
| nosso \|C\|=15 \|K\|=av | 0.35 | 3.17 | 4.22 | 13.16 |
| artigo \|N\|=20 \|K\|=1 | 1.00 | 1.00 | 1.00 | 1.00 |
| artigo \|N\|=20 \|K\|=3 | 0.08 | 1.47 | 6.91 | 4.08 |
| artigo \|N\|=20 \|K\|=5 | 0.12 | 0.50 | 3.20 | 2.17 |
| artigo \|N\|=20 \|K\|=av | 0.14 | 1.29 | 6.22 | 4.00 |

### H4 — O tempo da (T-RI) cresce com Γ; o da (T-PI) quase não muda

**Veredito: Confirma.** Regra: em |C|=15, o crescimento da RI é mais que o dobro do da PI.

| origem | RI: t(High)/t(Det) | PI: t(High)/t(Det) |
|:--|--:|--:|
| nosso \|C\|=5 | 1.03 | 0.73 |
| nosso \|C\|=8 | 2.63 | 0.65 |
| nosso \|C\|=10 | 1.62 | 0.71 |
| nosso \|C\|=15 | 52.02 | 1.37 |
| artigo \|N\|=20 (Tab. 3) | 56.00 | 2.00 |
| artigo \|N\|=30 (Tab. 4) | 14.62 | 0.70 |
| artigo \|N\|=40 (Tab. 4) | 2.83 | 0.80 |
| artigo \|N\|=50 (Tab. 4) | 11.78 | 1.27 |

### H5 — O custo da proteção é pequeno e satura entre Mid e High

**Veredito: Confirma.** Regra: em cada grupo com ≥ 3 instâncias, custo em High ≤ 5 % e (High − Mid) ≤ (Mid − Low); fora do veredito por ter 1 instância só: |C| = 8.

| origem | Low (%) | Mid (%) | High (%) | satura? |
|:--|--:|--:|--:|--:|
| nosso \|C\|=5 (9 inst.) | 0.54 | 3.10 | 3.10 | sim |
| nosso \|C\|=8 (1 inst.) | 1.29 | 2.18 | 20.58 | não |
| nosso \|C\|=10 (9 inst.) | 0.85 | 1.12 | 1.17 | sim |
| nosso \|C\|=15 (9 inst.) | 1.55 | 3.57 | 4.61 | sim |
| artigo \|N\|=30 | 0.80 | 2.36 | 2.37 | sim |
| artigo \|N\|=40 | 0.94 | 2.57 | 2.99 | sim |
| artigo \|N\|=50 | 0.68 | 2.17 | 2.42 | sim |

### H6 — Box ≈ High: vale resolver o Box quando a proteção é alta

**Veredito: Diverge.** Regra: Confirma se nenhum Box for inviável e Box − High ≤ 0,5 p.p. em todas; nas nossas linhas, High = Γ = 3 e a diferença é relativa ao custo determinístico.

| origem | inst. com Box viável | Box − High médio (p.p.) | Box − High máximo (p.p.) | Box inviável |
|:--|--:|--:|--:|--:|
| nosso | 12 de 28 | 0.72 | 4.25 | 16 de 28 |
| artigo | todas | 0.02 | 0.22 | 0 |

## Figuras

Em `resultados/figuras/`:

* `f1_custo_protecao.png` — custo da proteção por nível (nosso × artigo);
* `f2_tempo_ri_pi.png` — tempo médio RI × PI por nível (nosso × artigo);
* `f3_cenarios_cortes.png` — cenários da RI e cortes da PI por nível;
* `f4_reducao_cenarios.png` — redução ext → diag → dom (Γ = 2);
* `f5_rotas_inst_c15_n3_s66.png` — solução ótima com Γ = 0 e com Γ = 3.

## Discussão

**Escala.** As nossas instâncias são menores que as do artigo: 5 a 15 cargas contra 20 a 50. Por isso, as 280 execuções somaram cerca de 16 s, e nenhuma chegou ao limite de tempo. A mais longa levou 6,8 s (a (T-RI) com Γ = 3 na `inst_c15_n3_s66`), e todas as médias por grupo ficam abaixo de 3 s. A comparação vale para tendências, não para valores absolutos.

**H1 — poucos cenários (confirma).** A (T-RI) precisou de 1 a 5 cenários em média. Com Γ = 2, isso equivale a uma fração de 4 × 10⁻³ a 1,5 × 10⁻⁴ dos cenários restantes após a dominância. A ordem de grandeza é a mesma do artigo: 2,4 × 10⁻⁴ na instância de 20 nós. A redução ext → diagonal → dominância (F4) também tem a mesma forma. No nosso grupo de 15 cargas e 3 navios, ela vai de ≈ 10¹³ para ≈ 2,5 × 10⁴, contra 2,85 × 10¹⁴ → 2,96 × 10⁴ no artigo. Como no artigo, o número de cenários gerados cresce com o tamanho da instância e com Γ.

**H2 — cortes × cenários (inconclusivo).** Essa é a maior diferença quantitativa. O artigo registra de centenas a dezenas de milhares de cortes, de 50 a 1400 vezes o número de cenários. Nós registramos de 0 a 17, e os cortes só superam os cenários no grupo de 15 cargas. A diferença era esperada, porque a nossa (T-PI) é mais simples que a do artigo:
* usa desigualdades de caminho (26), não de torneio;
* separa os cortes só em soluções inteiras, não também nas fracionárias;
* tem um pré-processamento que remove até cerca de metade dos arcos antes do branch-and-cut.

A tendência, porém, coincide: o número de cortes cresce com o tamanho da instância e é bem maior em 15 cargas do que em 5.

**H3 e H4 — tempo (confirmam).** No grupo de 15 cargas, o mais próximo da Tabela 3, o padrão do artigo se repete:
* no determinístico, a (T-RI) é cerca de 3 vezes mais rápida que a (T-PI); no artigo, 7 vezes;
* com Γ ≥ 1, a (T-RI) passa a ser de 3 a 13 vezes mais lenta; no artigo, de 1,3 a 6 vezes;
* o tempo da (T-RI) cresce cerca de 50 vezes de Det para High (56 vezes no artigo), enquanto o da (T-PI) varia menos de 1,5 vez (2 vezes no artigo).

O efeito se concentra nas instâncias com 3 navios, também como no artigo (Tabela 3, |K| = 3). Nos grupos menores, os tempos ficam em milissegundos e não permitem conclusão.

**H5 — custo da proteção (confirma).** O custo de se proteger é pequeno: nas linhas av dos grupos com 9 instâncias, de 0,5 % a 4,6 %, contra 0,7 % a 3,0 % nas linhas av do artigo. Ele cresce sobretudo de Low para Mid e satura entre Mid e High (F1).
* A exceção é a única instância de 8 cargas, que chega a 20,6 % em Γ = 3. Por ter uma só instância, ela fica fora do veredito.
* Em Low (Γ = 1), várias instâncias de 1 navio têm custo zero: as janelas folgadas do nosso gerador já absorvem um atraso.

**H6 — Box ≈ High (diverge).** No artigo, o conjunto Box sempre tem solução e custa quase o mesmo que High (no máximo 0,22 p.p. a mais). Aqui, 16 das 28 instâncias não têm solução no Box. Nas 12 que têm, o Box custa em média 0,7 p.p. a mais que Γ = 3, e até 4,3 p.p. Isso vem de como o nosso gerador cria as instâncias: as janelas de tempo são construídas em volta de um plano que só garante viabilidade até Γ = 3. Por isso, a recomendação do artigo, de resolver o Box quando se quer proteção alta, não vale para as nossas instâncias.

**Exemplo de rota (F5).** Na `inst_c15_n3_s66`, a rota ótima determinística, sob até 3 atrasos por navio, perde as janelas das cargas C4, C5 e C12. A rota robusta (Γ = 3) reorganiza as cargas entre os navios, mantém todas as chegadas dentro das janelas e custa 14,4 % a mais.

**Erro no próprio artigo.** Na Tabela 4, as médias "av" da (T-RI) com 30 cargas, colunas Det e Low, não fecham com as três linhas acima: a média das linhas dá 1,33 e 3,13, e o artigo publica 1,6 e 3,3. As outras 34 linhas "av" das Tabelas 3 e 4 conferem.
