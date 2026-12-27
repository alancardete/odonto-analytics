# odonto-analytics

Diagnóstico de uma clínica odontológica com dados: do sintoma à causa, e da causa a uma solução que se pode medir.

> **Sobre os dados:** o cenário parte da minha passagem por uma clínica odontológica real, que não é identificada. Para respeitar a LGPD e a confidencialidade do negócio, a clínica foi adaptada para uma versão fictícia, a **Clínica Modelo**. Os valores foram alterados, e todos os registros (pacientes, dentistas, agendamentos e pagamentos) são gerados por código. Nenhum registro real está neste repositório.

## Por que este projeto

Um dashboard mostra o que aconteceu. O que uma clínica precisa saber é **por que aconteceu e o que fazer**.

Na minha passagem pela clínica, vi de perto uma situação comum no setor: ela cresceu, aumentou os gastos contando com as boas vendas, e as vendas ficaram instáveis. Identifiquei as causas e apliquei as soluções descritas abaixo. Este projeto reproduz esse cenário para mostrar como eu trabalho:

1. **Entender a operação**: agenda, comercial, preço, cobrança e caixa.
2. **Separar sintoma de causa**: faturamento baixo é sintoma; a causa está em algum processo.
3. **Aplicar uma solução** ligada à causa.
4. **Definir como medir** se a solução funcionou.

## Problemas, causas e soluções

| Sintoma | Causa | Solução que apliquei | Como medir |
| --- | --- | --- | --- |
| Vendas instáveis | A captação se concentra em um canal, o tráfego pago, que traz pouco retorno, e a comissão é paga na entrada, mesmo se o paciente não pagar o resto | Orientação do comercial para trabalhar 5 canais de captação ao mesmo tempo, cada um com estratégia própria, e comissão sobre o que a clínica recebe | Consultas, fechamentos e valor fechado por canal |
| Gastos acima do que entra | O custo fixo subiu nos meses bons e não caiu depois | Limitar o custo fixo ao ponto de empate e organizar o estoque de materiais | Resultado do mês e ponto de empate |
| Caixa apertado | A clínica antecipava as vendas no cartão e perdia 10% do valor | Empréstimo temporário com juros menores, para receber as parcelas sem antecipar e financiar a reforma | Custo da antecipação contra juros do empréstimo, e saldo de caixa |
| Lucro menor que o esperado | O preço considera o dentista e uma margem, mas deixa de fora a cadeira e os impostos | Preço calculado pela hora clínica | Lucro real por procedimento |
| Ortodontia rendendo menos | O paciente só paga quando vem, e alguns somem por meses | Mensalidade recorrente | Mensalidade não cobrada por ausência |
| Inadimplência alta | Carnê sem consulta de score, entrada dividida e cobrança sem controle | Política de pagamento, score antes do carnê, entrada integral e régua de cobrança | Inadimplência por faixa de atraso |

O detalhe de cada problema está em [docs/contexto-de-negocio.md](docs/contexto-de-negocio.md).

## As análises

Cada etapa responde a uma pergunta sobre os mesmos problemas:

| Análise | Pergunta | Versão |
| --- | --- | --- |
| Descritiva | O que aconteceu? | v0.1 |
| Diagnóstica | Por que aconteceu? | v0.1 |
| Preditiva | O que vai acontecer se nada mudar? | v0.2 |
| Prescritiva | Qual solução traz mais resultado? | v0.3 |

## Arquitetura

Python gera os dados → PostgreSQL armazena → Python calcula e testa os indicadores → Streamlit mostra o dashboard.

## Situação

Em desenvolvimento. O contexto de negócio está definido, e o modelo de dados é a próxima etapa.

## Limitações

Os dados são gerados por código e reproduzem os problemas descritos acima. O projeto demonstra o método: como chegar da operação ao diagnóstico e do diagnóstico à solução. Os resultados não devem ser lidos como números de uma clínica real nem do setor.
