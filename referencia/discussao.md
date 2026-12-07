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
