# Estudo de caso: Clínica Modelo

Este documento responde a quatro perguntas sobre o que os dados mostram. Os números vêm do dashboard e comparam os 6 meses antes das mudanças (abril a setembro de 2025) com os 6 meses depois (outubro de 2025 a março de 2026). O cenário parte da minha passagem por uma única clínica real, não identificada; os registros são fictícios, gerados por código.

## 1. Qual padrão os dados mostram que não era óbvio antes?

Olhando o faturamento, parecia que faltavam pacientes. Os dados mostram outra coisa: **a venda dependia de um canal só**. Antes das mudanças, 64% do valor fechado vinha do tráfego pago, um canal que fecha pouco (33% das consultas, contra 49% da indicação e 63% do planejamento). Quando o tráfego oscilava, nada compensava, porque os outros quatro canais somavam 17 consultas por mês.

Três outros padrões também não apareciam no dia a dia:

- **O lucro imaginado era muito maior que o real.** A clínica via a cirurgia dando R$ 446 por procedimento. Com a cadeira e o imposto na conta, sobravam R$ 194.
- **A ortodontia convencional perdia dinheiro em silêncio.** Quem não vinha não pagava, e não ficava registro de dívida. Foram R$ 61,6 mil sem cobrança de janeiro a novembro de 2025.
- **A cadeira ficava vazia em dias inteiros de consulta.** A dentista de consultas atendia três dias por semana, e nos outros dois quem procurava consulta esperava ou desistia.

## 2. Que decisão a direção tomaria diferente ao ver isso?

A reação natural a vendas fracas é investir mais em anúncio. Os dados apontam o contrário: **trabalhar os 5 canais ao mesmo tempo**, cada um com a sua rotina, e pagar a comissão sobre o que a clínica recebe. Depois das mudanças, o maior canal caiu para 37% do valor fechado, e a taxa de fechamento subiu de 37% para 48%.

As outras decisões seguem a mesma lógica de atacar a causa:

- reprogramar a agenda, com o clínico geral fazendo consulta nos dias sem a dentista de consultas;
- rever o preço da cirurgia e da manutenção ortodôntica pela hora clínica;
- amortizar o empréstimo todo mês, com no mínimo 60% de uma parcela a mais, e pagar mais quando o lucro do mês (o que sobra no caixa depois da parcela) cresce;
- cobrar a ortodontia convencional por mensalidade;
- consultar o score antes do carnê e exigir a entrada inteira.

## 3. Qual indicador a maioria das clínicas ignora, e por que ele importa?

**A hora clínica e a receita por hora de cadeira.** A cadeira é o recurso escasso da clínica e custa quase o mesmo vazia ou ocupada: na Clínica Modelo, R$ 146 por hora. Sem esse número, o preço é calculado como o pagamento do dentista mais uma margem, e a clínica acredita ganhar mais do que ganha. A ocupação, dividida em real, falsa (falta sem aviso) e ociosa, mostra o mesmo problema pelo outro lado: antes das mudanças, a ocupação real dos consultórios de atendimento era de 41%. Com a agenda reprogramada, chegou a 55% na média e a 65% em fevereiro de 2026. Cerca de 4 desses 14 pontos são consultas que passaram do consultório 1 para o 2; nos 3 consultórios, a ocupação foi de 34% para 42%.

## 4. O que este projeto não consegue responder?

- **O efeito isolado de cada mudança.** Elas começaram entre outubro e dezembro de 2025 (a amortização do empréstimo, em julho), e os dados mostram o efeito do conjunto.
- **Se o resultado se mantém.** O depois tem só 6 meses, até março de 2026, quando saí da gerência.
- **Se a inadimplência cairia tanto com mais tempo.** As parcelas mais novas tiveram menos tempo para atrasar.
- **Quanto o score ajudou sozinho.** Nesta simulação, os contratos novos e os antigos ficaram parecidos (4,3% e 3,7%), mas são poucos contratos. Somando 32 simulações, os novos têm inadimplência menor (6,2% contra 9,7%). O efeito é do conjunto da política de crédito (score e entrada integral); os dados não separam uma coisa da outra. Parte da queda também vem das mensalidades da ortodontia, que só existem no depois, e da exclusão das parcelas renegociadas.
- **O tamanho exato da alta da venda.** Nesta simulação, a venda subiu 63%. Com outras 32 sementes e as mesmas regras, a mediana foi de +43%, e metade ficou entre +34% e +53%.
- **O custo de tempo da equipe** para trabalhar cinco canais, que não aparece nos dados.
- **Como seria em outra clínica.** O cenário parte de uma única clínica real, e os registros são fictícios, gerados por código. O projeto demonstra o método, não um resultado do setor.
