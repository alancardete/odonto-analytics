# Os dados

**Todos os dados deste projeto são fictícios.** Nenhuma linha vem de clínica real, nem anonimizada, nem agregada. Pacientes, dentistas, agendamentos e pagamentos são criados por [src/generate/generate.py](../src/generate/generate.py), a partir dos parâmetros de [src/generate/params.py](../src/generate/params.py).

## Por que não usar dado real, nem anonimizado

- **LGPD.** Tirar o nome não anonimiza. Em uma clínica pequena, a data, o procedimento e o valor bastam para reconhecer o paciente, e dado reconhecível continua sendo dado pessoal.
- **Confidencialidade.** Faturamento, custo e margem são dados do negócio, que pertencem à clínica, mesmo sem nenhum paciente envolvido.
- **Clareza.** Quem abre o repositório não sabe que o dado é sintético. Por isso a clínica tem nome fictício, e os valores em reais foram alterados em relação a qualquer clínica real.

## Pastas

| Pasta | O que tem | Versionada? |
| --- | --- | --- |
| `data/raw/` | Um CSV por tabela, saída do gerador | Não: recrie com `python -m src.generate.generate` |
| `data/sample/` | Cópia das visões da análise (`vw_*.csv.gz`), lida pelo dashboard quando não há banco | Sim |

## Como o cenário foi gerado

- **Período:** janeiro de 2024 a março de 2026 (27 meses). Os 21 primeiros meses são o "antes"; os 6 últimos, o "depois".
- **Fases:** crescimento (meses 1 a 8), expansão (9 a 14, com o empréstimo no mês 9), instabilidade (15 a 21) e depois das mudanças (22 a 27).
- **Mudanças:** cada uma tem a sua data na tabela `marco_mudanca`, de outubro a dezembro de 2025. O empréstimo é de setembro de 2024, e a amortização, de julho de 2025.
- **Sequência lógica:** o horário vem antes do atendimento; o atendimento só existe se o horário foi realizado; a parcela nasce do tratamento; o pagamento nunca vem antes da emissão.
- **Semente fixa:** rodar o gerador duas vezes produz arquivos idênticos.
- **Sazonalidade:** dezembro e janeiro têm menos movimento.

### Os problemas colocados de propósito

| Problema | Como o gerador o produz |
| --- | --- |
| Vendas instáveis | Antes, a maior parte das consultas vem do tráfego pago, que fecha menos e, na instabilidade, alterna meses bons e fracos. Depois, os 5 canais trazem pacientes de forma estável |
| Gastos | O custo fixo sobe ao longo das fases e cai depois da mudança (materiais e marketing) |
| Preço | Cirurgia e manutenção ortodôntica já cobriam a hora clínica: antes das mudanças, o lucro real era de R$ 194 e R$ 77 por procedimento. A cirurgia ficava abaixo da margem alvo de 40%; a manutenção já passava dela. O preço das duas é revisto em dezembro de 2025 |
| Caixa | Até o mês 8, o cartão é antecipado com perda de 10%. Depois, as parcelas do cartão entram mês a mês. O empréstimo de R$ 180 mil paga uma reforma de R$ 35 mil e, desde julho de 2025, é amortizado todo mês: 60% da parcela a mais, 100% se o lucro do mês (o que sobra no caixa depois da parcela) cresceu 20% e 150% se cresceu 40% |
| Ortodontia | No modelo antigo, a parcela só nasce na visita; 15% dos pacientes somem por 2 ou 3 meses. Depois, a mensalidade é cobrada todo mês |
| Cadeira ociosa | Antes, a dentista de consultas atende três dias por semana; quem procura consulta nos outros dias espera, e 25% desistem. Depois, o clínico geral faz a consulta desses dias; o planejamento continua com a dentista de consultas. A revisão só é marcada para quem terminou tudo o que foi aprovado, 6 meses depois |
| Inadimplência | Antes, o carnê é aprovado sem score e a entrada pode ser dividida. Depois, há score mínimo de 450, entrada integral, régua de cobrança, renegociação e pausa do tratamento |

### Simplificações

- A regra de abrir um período só com 3/4 da agenda preenchida não foi reproduzida: o período abre quando há o primeiro horário.
- Os tratamentos e a ortodontia em andamento no início dos dados não têm consulta de origem nem parcelas (já tinham sido pagos).
- Os 650 pacientes antigos, cadastrados antes do início dos dados, já tinham terminado o tratamento antes de janeiro de 2024. Por isso eles podem ser chamados para revisão sem ter tratamento na base: 78 das 108 revisões são desses pacientes.
- Na ortodontia autoligada, o valor do pacote entra na instalação, e as manutenções seguintes têm valor zero.
- O valor de cada procedimento varia em torno do preço de referência, conforme o caso.

## O que os dados não demonstram

O gerador planta os problemas, e a análise os encontra. Isso demonstra o **método**, e não uma descoberta sobre o setor. Nenhum resultado deve ser lido como número de uma clínica real.
