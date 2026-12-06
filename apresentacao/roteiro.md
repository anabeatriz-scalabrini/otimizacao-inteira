# Roteiro de fala — 15 minutos

Tempo planejado: cerca de 14 min, com 1 min de folga. A coluna **acum.** mostra onde você deveria estar ao **terminar** cada slide. Os números citados são os de `resultados/`.

| # | Slide | Tempo | Acum. |
|:--|:--|--:|--:|
| 1 | Título | 0:15 | 0:15 |
| 2 | Motivação | 0:45 | 1:00 |
| 3 | O problema | 1:00 | 2:00 |
| 4 | Incerteza orçamentada | 1:00 | 3:00 |
| 5 | Programação dinâmica | 1:00 | 4:00 |
| 6 | (T-RI) | 1:15 | 5:15 |
| 7 | (T-PI) | 1:00 | 6:15 |
| 8 | Instâncias | 0:45 | 7:00 |
| 9 | Protocolo e validação | 0:45 | 7:45 |
| 10 | Redução de cenários | 0:45 | 8:30 |
| 11 | O que a robustez muda | 1:15 | 9:45 |
| 12 | Custo da proteção | 1:00 | 10:45 |
| 13 | Tempo RI × PI | 1:00 | 11:45 |
| 14 | Onde divergimos | 1:00 | 12:45 |
| 15 | Placar | 0:30 | 13:15 |
| 16 | Conclusões | 0:45 | 14:00 |

**Ponto de controle:** se no slide 9 você já tiver passado de 8:30, encurte os slides 10 e 12 para uma frase cada.

---

**1. Título (0:15).** "Vou apresentar a reprodução do artigo de Agra e coautores, de 2013, sobre roteamento robusto de veículos com janelas de tempo, aplicado a navios."

**2. Motivação (0:45).** "Na navegação industrial, a empresa transporta as próprias cargas com a própria frota. As viagens duram dias ou semanas, e o mau tempo atrasa os navios. Um atraso no começo da rota se propaga e pode fazer o navio perder a janela das cargas seguintes. Então, a rota ótima com tempos nominais pode simplesmente não funcionar. A pergunta é: quanto custa uma rota que continua viável mesmo com alguns atrasos?"

**3. O problema (1:00).** "Cada nó é uma carga inteira: coleta e entrega, porque o navio leva uma carga por vez. A frota é heterogênea, e não há depósito: cada navio sai de onde está e termina num nó artificial. Cada arco tem custo, tempo nominal e atraso máximo. Queremos o menor custo atendendo todas as cargas, mas respeitando as janelas em todo cenário de atraso que admitimos."

**4. Incerteza orçamentada (1:00).** "Que cenários admitimos? Usamos o conjunto de Bertsimas e Sim: em cada navio, no máximo Γ arcos atingem o atraso máximo ao mesmo tempo. Com Γ igual a zero, temos o problema determinístico. Quanto maior o Γ, mais proteção. No extremo está o Box, em que todos os arcos atrasam juntos; ele equivale a um único cenário, o de pior tempo em tudo. Vamos usar Γ de 0 a 3, mais o Box."

**5. Programação dinâmica (1:00).** "A peça central é saber se uma rota é robusta. Testar todas as combinações de Γ arcos seria exponencial. O artigo propõe esta recorrência: a pior chegada num nó com até γ atrasos é o máximo entre o início da janela, a pior chegada anterior sem atrasar este arco e a pior chegada anterior com um atraso a menos, atrasando este arco. Isso custa r vezes Γ. Um detalhe: o teste tem que ser feito em todos os nós, não só no último. E o traceback diz quais arcos atrasados causam a violação. As duas formulações usam isso."

**6. (T-RI) (1:15).** "A primeira formulação tem horários que podem se ajustar a cada cenário. Para um conjunto finito de cenários, escrevemos esta desigualdade de recurso, com um Big-M justo, calculado por arco, navio e cenário. Como não dá para listar todos os cenários, fazemos geração de cenários: resolvemos o mestre, aplicamos a PD em cada rota e, se alguma falhar, o traceback nos dá o cenário que a derruba; ele entra no mestre e repetimos. Quando todas as rotas passam, temos o ótimo robusto."

**7. (T-PI) (1:00).** "A segunda formulação nem tem variáveis de tempo. Ela proíbe diretamente os caminhos inviáveis: a soma dos arcos de um caminho inviável é no máximo o tamanho do caminho menos um. Há exponencialmente muitos desses caminhos, então eles entram como lazy constraints: a cada solução inteira, rodamos a PD e cortamos o menor subcaminho inviável, que dá o corte mais forte. Uma diferença para o artigo: ele usa as desigualdades de torneio, uma versão reforçada, e corta também soluções fracionárias. Isso vai aparecer nos resultados."

**8. Instâncias (0:45).** "As instâncias vêm de um gerador próprio, inspirado no do artigo. O truque é primeiro sortear um plano de referência e depois criar as janelas em volta dele; assim, toda instância tem solução até Γ igual a 3. São 28 instâncias, de 5 a 15 cargas e de 1 a 3 navios. Aqui está uma delas: o mapa de portos e as janelas de tempo."

**9. Protocolo e validação (0:45).** "Rodamos 28 instâncias, vezes 5 níveis de Γ, vezes 2 formulações: 280 execuções. Todas terminaram: 248 com ótimo e 32 inviáveis, todas estas no Box. E checamos tudo: um validador independente, que enumera os cenários por força bruta, aprovou as 248 soluções; RI e PI deram o mesmo ótimo nos 140 pares; o custo nunca caiu com Γ; e bateu com força bruta nas instâncias pequenas. Zero problemas."

**10. Redução de cenários (0:45).** "Por que a geração de cenários funciona? Com 15 cargas e 3 navios, o conjunto tem cerca de 10 elevado a 13 pontos extremos. As reduções do artigo levam isso a 25 mil cenários. E a RI precisou de só 1 a 5. A proporção é a mesma do artigo."

**11. O que a robustez muda (1:15).** "Este é o slide principal. À esquerda, a rota ótima determinística; à direita, a robusta com Γ igual a 3. Embaixo, cada barra é a janela de uma carga, o círculo é a chegada nominal e o losango é a pior chegada com até 3 atrasos. Na rota determinística, os losangos de C4, C5 e C12 saem da janela: com três atrasos, essas cargas são perdidas. A rota robusta redistribui as cargas entre os navios e cumpre todas as janelas, por 14,4 % a mais."

**12. Custo da proteção (1:00).** "No geral, proteger custa pouco: de 0,5 a 4,6 % nas nossas médias, contra 0,7 a 3 % no artigo. E o custo satura: sobe de Low para Mid e quase para depois. A exceção é a instância única de 8 cargas, a linha laranja."

**13. Tempo RI × PI (1:00).** "Sobre o tempo: como no artigo, a RI é mais rápida no caso determinístico e mais lenta quando há incerteza, porque cada cenário novo aumenta o mestre. De Det para High, o tempo da RI cresce 52 vezes e o da PI, 1,4 vez; no artigo, 56 e 2. Ressalva: os nossos tempos estão em frações de segundo, porque as instâncias são menores."

**14. Onde divergimos (1:00).** "Duas conclusões não se repetiram. Primeiro, o artigo gera de centenas a dezenas de milhares de cortes, e nós, no máximo 17. A causa é que a nossa PI não usa torneio nem corta soluções fracionárias. Segundo, no artigo o Box custa quase o mesmo que High; aqui, o Box é inviável em 16 de 28 instâncias, porque o nosso gerador só garante viabilidade até Γ igual a 3."

**15. Placar (0:30).** "Resumindo: 4 confirmações, 1 inconclusiva e 1 divergência. E, conferindo a transcrição das tabelas, achamos um erro de soma no próprio artigo, na Tabela 4."

**16. Conclusões (0:45).** "Reproduzimos as duas formulações, que concordam em todas as instâncias resolvidas, e confirmamos as principais conclusões do artigo. Proteger contra até 3 atrasos custa poucos por cento e evita rotas que perdem janelas. Como próximos passos: implementar o torneio e testar instâncias maiores. Obrigada!"

---

## Perguntas prováveis

* **"Por que não usaram instâncias do tamanho das do artigo?"** O gerador garante viabilidade só até Γ = 3, e o foco foi validar a corretude. Instâncias maiores estão nos próximos passos. → Reserva R2.
* **"Os números batem com os do artigo?"** Nas tendências, sim; nos valores absolutos, não se espera que batam, porque as instâncias, o solver e o hardware são outros. → Reserva R1.
* **"Como garantem que as soluções estão certas?"** Validador independente por enumeração, concordância RI = PI e força bruta. → Slide 9.
* **"Por que o Big-M justo importa?"** Um M enorme enfraquece a relaxação e causa erros numéricos; aqui o M de cada arco é o menor que ainda deixa a restrição sem efeito quando o arco não é usado.
