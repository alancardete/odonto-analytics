"""Parâmetros da Clínica Modelo (fictícia).

Todos os números do gerador estão aqui. Os valores em reais foram alterados em
relação a qualquer clínica real: são típicos de setor, com escala e arredondamento.
"""

from datetime import date

SEMENTE = 42

# Linha do tempo: 21 meses antes das mudanças e 6 depois (até março de 2026)
INICIO = date(2024, 1, 1)
FIM = date(2026, 3, 31)
MESES = 27

# Fases do cenário, pelo número do mês (1 a 27)
FASES = {
    "crescimento": range(1, 9),
    "expansao": range(9, 15),
    "instabilidade": range(15, 22),
    "depois": range(22, 28),
}

# Data em que cada mudança começou. Separadas no tempo para dar para medir cada uma.
MARCOS = [
    ("caixa", date(2024, 9, 1), "Empréstimo contratado; o cartão deixa de ser antecipado"),
    ("emprestimo", date(2025, 7, 1), "Amortização todo mês, além da parcela, para quitar o empréstimo antes"),
    ("gastos", date(2025, 10, 1), "Custo fixo limitado ao ponto de empate e estoque por consultório"),
    ("comercial", date(2025, 10, 1), "Comercial passa a trabalhar os 5 canais de captação"),
    ("comissao", date(2025, 10, 1), "Comissão sobre o valor recebido, liberada ao bater a meta"),
    ("agenda", date(2025, 10, 1), "Agenda reprogramada: o clínico geral faz consulta nos dias sem a dentista de consultas"),
    ("credito", date(2025, 11, 1), "Score antes do carnê e entrada integral"),
    ("cobranca", date(2025, 11, 1), "Régua de cobrança com controle diário"),
    ("preco", date(2025, 12, 1), "Preços revistos pela hora clínica"),
    ("ortodontia", date(2025, 12, 1), "Mensalidade recorrente na ortodontia convencional"),
]

FERIADOS = [
    "2024-01-01", "2024-02-12", "2024-02-13", "2024-03-29", "2024-05-01", "2024-05-30",
    "2024-11-15", "2024-11-20", "2024-12-25",
    "2025-01-01", "2025-03-03", "2025-03-04", "2025-04-18", "2025-04-21", "2025-05-01",
    "2025-06-19", "2025-11-20", "2025-12-25",
    "2026-01-01", "2026-02-16", "2026-02-17",
]

# Sazonalidade: dezembro e janeiro com menos movimento
SAZONALIDADE = {1: 0.8, 12: 0.8}

# Agenda: dois períodos de 4 horas
PERIODOS = {"manha": (8, 0), "tarde": (14, 0)}
MINUTOS_PERIODO = 240

ESPECIALIDADES = ["Consultas", "Clínico geral", "Ortodontia", "Cirurgia"]
CONSULTORIOS = ["Consultório 1", "Consultório 2", "Consultório 3"]

# Dentistas fictícios: especialidade, consultório e dias da semana (0 = segunda)
DENTISTAS = [
    ("Dra. Camila Andrade", "Consultas", 1, [0, 1, 3]),
    ("Dr. Rodrigo Teixeira", "Clínico geral", 2, [0, 1, 2, 3, 4]),
    ("Dra. Letícia Barros", "Ortodontia", 3, [0, 1, 2]),
    ("Dr. Marcelo Fonseca", "Cirurgia", 3, [3, 4]),
]
DIA_EXTRA_ORTODONTIA = 2  # quarta só abre se segunda e terça lotarem

# Antes da agenda nova, nos dias sem a dentista de consultas o paciente espera o próximo dia dela
PARTE_DESISTE_SEM_CONSULTA = 0.25
# Depois, o clínico geral faz a consulta desses dias; o pós-consulta (planejamento) segue com ela
DIAS_CONSULTA_CLINICO = [2, 4]

CANAIS = ["Indicação", "Lista de reativação", "Social selling", "Planejamento", "Tráfego pago"]

# Procedimentos: especialidade, duração padrão (min), preço de referência, repasse, laboratório
PROCEDIMENTOS = {
    "Consulta": ("Consultas", 30, 290.00, 0.00, 0.00),
    "Profilaxia": ("Clínico geral", 30, 345.00, 23.00, 0.00),
    "Restauração": ("Clínico geral", 45, 355.00, 29.00, 0.00),
    "Prótese": ("Clínico geral", 60, 2185.00, 115.00, 460.00),
    "Retorno": ("Clínico geral", 30, 0.00, 0.00, 0.00),
    "Cirurgia": ("Cirurgia", 90, 535.00, 92.00, 0.00),
    "Manutenção ortodôntica": ("Ortodontia", 15, 160.00, 23.00, 0.00),
    "Instalação do aparelho autoligado": ("Ortodontia", 60, 4200.00, 115.00, 460.00),
}

# Variação do valor de cada item em torno do preço de referência (conforme o caso)
VARIACAO_PRECO = {
    "Restauração": (275.00, 435.00),
    "Prótese": (1610.00, 2760.00),
    "Cirurgia": (320.00, 750.00),
    "Instalação do aparelho autoligado": (3900.00, 4600.00),
}
DURACAO_CIRURGIA = ([30, 60, 90, 120], [0.15, 0.25, 0.35, 0.25])
DURACAO_RESTAURACAO = [40, 45, 50]

# Preços revistos pela hora clínica (marco "preco"). Os dois já cobriam a hora clínica.
# A cirurgia ficava abaixo da margem alvo de 40%; a manutenção ortodôntica já passava dela
# e teve só um reajuste.
PRECOS_REVISTOS = {"Cirurgia": 665.00, "Manutenção ortodôntica": 175.00}
AUMENTO_VARIACAO_CIRURGIA = 1.24

# Consulta inicial
CONSULTA_DURACAO = 30
PARTE_MENOR_12 = 0.10   # sempre pagam
PARTE_PAGA_MAIOR_12 = 0.05  # poderiam doar, mas pagam

# Consultas por canal em cada fase (média por mês)
CONSULTAS_POR_CANAL = {
    "crescimento": {"Tráfego pago": 75, "Indicação": 9, "Lista de reativação": 3, "Social selling": 2, "Planejamento": 5},
    "expansao": {"Tráfego pago": 58, "Indicação": 9, "Lista de reativação": 3, "Social selling": 2, "Planejamento": 5},
    "instabilidade": {"Tráfego pago": 56, "Indicação": 9, "Lista de reativação": 3, "Social selling": 2, "Planejamento": 5},
    "depois": {"Tráfego pago": 24, "Indicação": 23, "Lista de reativação": 14, "Social selling": 12, "Planejamento": 15},
}
# Na instabilidade, o tráfego pago alterna meses bons e fracos
OSCILACAO_TRAFEGO = {"crescimento": 0.08, "expansao": 0.18, "instabilidade": 0.38, "depois": 0.10}

# Chance de a consulta virar tratamento, por canal
FECHAMENTO_POR_CANAL = {
    "Tráfego pago": 0.27, "Indicação": 0.50, "Lista de reativação": 0.36,
    "Social selling": 0.31, "Planejamento": 0.62,
}
FECHAMENTO_TRAFEGO_CRESCIMENTO = 0.36  # na fase boa a campanha funcionava

# Fechamentos de valor baixo (1 ou 2 procedimentos)
PARTE_VALOR_BAIXO = {"Tráfego pago": 0.18, "outros": 0.08}
CHANCE_ORTODONTIA = 0.10     # além do tratamento geral, a consulta pode fechar ortodontia
PARTE_AUTOLIGADO = 0.30      # dentro da ortodontia

# Tratamento geral
PROCEDIMENTOS_POR_TRATAMENTO = 6
MAXIMO_PROCEDIMENTOS = 10
MISTURA = {"Profilaxia": 0.33, "Restauração": 0.50, "Cirurgia": 0.10, "Prótese": 0.07}
DIAS_ATE_PRIMEIRO_ITEM = (3, 15)
DIAS_ENTRE_ITENS = (7, 14)
PARTE_DOIS_ITENS_NO_MESMO_HORARIO = 0.15
PARTE_CANCELADOS = 0.05
RETORNO_APOS = {"Cirurgia": 1.0, "Prótese": 1.0, "Restauração": 0.30}
DIAS_ATE_RETORNO = (7, 15)

# Agenda
PARTE_FALTA = 0.08
PARTE_DESMARCA = 0.04
DIAS_ATE_REMARCAR = (5, 14)
ANTECEDENCIA_AGENDAMENTO = (1, 10)

# Ortodontia
ORTODONTIA_INICIAL = 260           # pacientes em tratamento no primeiro mês
DURACAO_ORTODONTIA = (18, 30)      # meses
MENSALIDADE_CONVENCIONAL = (150.00, 175.00)
PRESENCA_MENSAL = {"antes": 0.86, "depois": 0.90}
PARTE_SOMEM = 0.15                 # somem por 2 ou 3 meses
MESES_SUMIDO = (2, 3)
DIA_VENCIMENTO_RECORRENTE = 10

# Fila de espera
FILA_POR_MES = 3
DIAS_DESISTENCIA_FILA = 40
PARTE_DESISTE_FILA = 0.25

# Pagamento: parte do valor vendido em cada forma
FORMAS = {
    # nome: (crédito próprio, taxa, parte)
    "Dinheiro": (False, 0.0, 0.10),
    "PIX": (False, 0.0, 0.15),
    "Cartão de débito": (False, 0.0139, 0.15),
    "Cartão de crédito": (False, 0.0349, 0.30),
    "Carnê": (True, 0.0, 0.30),
}
DESCONTO_A_VISTA_MAXIMO = 0.08

CARNE_FAIXAS = [  # até o valor: (entrada mínima, parcelas máximas, parcela mínima)
    (1150.00, 0.30, 2, 115.00),
    (3450.00, 0.30, 6, 175.00),
    (float("inf"), 0.30, 12, 230.00),
]
CARNE_AUTOLIGADO = (24, 115.00)
CARTAO_FAIXAS = [(1150.00, 3), (5750.00, 6), (float("inf"), 12)]

ANTECIPACAO = 0.10  # perda ao antecipar o cartão, antes do empréstimo

# Comportamento de pagamento do carnê: perfil -> (parte, atraso em dias, chance de nunca pagar)
PERFIS_ANTES = {"bom": (0.68, (0, 6), 0.0), "medio": (0.19, (4, 45), 0.22), "ruim": (0.13, (10, 60), 0.62)}
PERFIS_DEPOIS = {"bom": (0.78, (0, 4), 0.0), "medio": (0.16, (3, 20), 0.18), "ruim": (0.06, (8, 40), 0.55)}
PARTE_PONTUAL = {"bom": 0.88, "medio": 0.35, "ruim": 0.15}
PARTE_ENTRADA_DIVIDIDA_ANTES = 0.40

# Crédito (depois)
SCORE_MEDIO = 620
SCORE_DESVIO = 160
SCORE_MINIMO = 450
PARTE_RESTRICAO = 0.14

# Cobrança
ACOES_ANTES = (5, 10)              # contatos sem controle entre o 5º e o 10º dia
PARTE_SEM_CONTATO_ANTES = 0.40
REGUA = [(3, "mensagem"), (5, "ligacao"), (8, "ligacao"), (15, "alerta"), (30, "negativacao"), (60, "juridico")]
PARTE_RENEGOCIA = 0.35
PARCELAS_RENEGOCIACAO = (3, 6)
PARTE_PAGA_RENEGOCIACAO = 0.80
DIAS_ATE_PAUSA = 15

# Custos fixos de referência (um mês da fase de instabilidade)
CUSTOS_FIXOS = {
    "Salários": 14774.84, "FGTS": 1182.44, "INSS": 2955.35, "Férias e 13º": 1641.68,
    "Transporte": 1171.47, "Alimentação": 1339.23, "Aluguel": 7454.84, "IPTU": 309.38,
    "Materiais odontológicos básicos": 6802.25, "Marketing": 4527.28, "Energia": 1594.84,
    "Água": 480.09, "Contabilidade": 1516.51, "Jurídico": 399.30,
    "Manutenção de equipamentos": 1297.31, "Manutenção de computadores": 672.22,
    "Software": 563.46, "Internet e telefone": 305.06, "Limpeza": 934.90,
    "Licenças e lixo séptico": 366.26, "CRO": 110.97, "Alarme": 216.91,
    "Tarifas bancárias": 502.81, "Copa, escritório e entregas": 787.15,
}
# Quanto do custo fixo de referência a clínica gasta em cada fase (início, fim)
NIVEL_CUSTO_FIXO = {
    "crescimento": (0.80, 0.89), "expansao": (0.91, 1.00),
    "instabilidade": (1.00, 1.00), "depois": (0.93, 0.91),
}
# Itens que caem com o estoque por consultório e a revisão de gastos
CORTE_DEPOIS = {"Materiais odontológicos básicos": 0.80, "Marketing": 0.75}
DIA_PAGAMENTO_FIXO = 5

DENTAL_POR_ATENDIMENTO = 8.00
IMPOSTO = 0.12
EVENTUAIS = (1500.00, 1725.00)
DIA_PAGAMENTO_VARIAVEL = 10
DIA_PAGAMENTO_IMPOSTO = 20

SALDO_INICIAL = 28000.00
EMPRESTIMO = {"data": date(2024, 9, 2), "valor": 180000.00, "taxa_mensal": 0.018, "parcelas": 36}
# Amortização além da parcela: (quanto o lucro cresceu sobre o mês anterior, parte da parcela paga a mais)
FAIXAS_AMORTIZACAO = [(0.00, 0.60), (0.20, 1.00), (0.40, 1.50)]  # a primeira é o mínimo, vale todo mês
REFORMA = [(date(2024, 9, 16), 17500.00), (date(2024, 10, 15), 17500.00)]  # paga com o empréstimo

META_MENSAL = 125000.00
META_IDEAL = 150000.00

# Remuneração da dentista de consultas
COMISSAO_ANTES = {"base": "fechado", "fixo": 2300.00, "faixas": [(0.00, 0.03)], "bonus": None}
COMISSAO_DEPOIS = {
    "base": "recebido", "fixo": 4400.00,
    "faixas": [(META_MENSAL, 0.01), (META_IDEAL, 0.015)],
    "bonus": (11500.00, 290.00),
}

PACIENTES_ANTIGOS = 650  # cadastrados antes do início, já tinham terminado o tratamento
TRATAMENTOS_EM_ANDAMENTO = 35  # fechados antes do início, já pagos
MESES_SEM_VISITA_REVISAO = 6

# Detalhes de comportamento
IDADE_MENOR_12 = (5, 11)
IDADE_ADULTO = (13, 75)
QUEM_DESMARCA = [0.8, 0.2]          # paciente, clínica
ANTECEDENCIA_DESMARCACAO = (1, 3)   # dias antes do horário
MAXIMO_REMARCACOES = 3
HORA_ANOTACAO = (18, 0)
PAGA_ANTES_DO_VENCIMENTO = (0, 3)   # dias
DIAS_SEM_COBRANCA = 2               # o boleto pode estar compensando
CONTATOS_ANTES = (1, 2)
SCORE_ESCALA = (0, 1000)
ENTRADA_EXTRA_VALOR_BAIXO = 0.10    # até R$ 1.150 a entrada vai de 30% a 40%
DIAS_ATE_RENEGOCIAR = (30, 40)
FORMAS_NA_VISITA = {"PIX": 0.5, "Dinheiro": 0.25, "Cartão de débito": 0.25}
DIAS_NA_FILA = (5, 30)
DIA_EVENTUAIS = 15
DIA_TAXA_CARTAO = 28
FORCA_OSCILACAO = (0.6, 1.0)
DIAS_DE_CADASTRO_ORTODONTIA = (30, 900)
DIAS_DESDE_FECHAMENTO_EM_ANDAMENTO = (5, 45)
DIAS_DE_CADASTRO_ANTIGOS = (200, 1800)
