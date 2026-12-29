"""Gerador de dados da Clínica Modelo.

DADOS FICTÍCIOS. Nenhuma linha vem de clínica real: pacientes, dentistas,
agendamentos e pagamentos são criados por este código, a partir de params.py.
Os problemas do cenário foram colocados de propósito, para o método de análise
ter o que encontrar.

Uso: python -m src.generate.generate
"""

from bisect import bisect_left
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

from . import params as P

SAIDA = Path(__file__).resolve().parents[2] / "data" / "raw"

# Ordem de carga: quem é referenciado vem antes
TABELAS = [
    "especialidade", "consultorio", "dentista", "paciente", "canal_captacao",
    "tipo_procedimento", "tabela_preco", "calendario", "escala", "fila_espera",
    "agendamento", "procedimento", "consulta", "tratamento", "pausa_tratamento",
    "item_tratamento", "agendamento_item", "forma_pagamento", "renegociacao",
    "parcela", "analise_credito", "regua_cobranca", "acao_cobranca",
    "anotacao_prontuario", "categoria_financeira", "emprestimo", "faixa_amortizacao", "movimentacao",
    "meta_mensal", "regra_comissao", "faixa_comissao", "marco_mudanca",
]

UM_DIA = timedelta(days=1)


def somar_meses(d, n):
    m = d.month - 1 + n
    ano, mes = d.year + m // 12, m % 12 + 1
    dias = [31, 29 if ano % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mes - 1]
    return date(ano, mes, min(d.day, dias))


def numero_do_mes(d):
    return (d.year - P.INICIO.year) * 12 + d.month - P.INICIO.month + 1


def fase(m):
    return next(nome for nome, meses in P.FASES.items() if m in meses)


def dinheiro(x):
    return round(float(x), 2)


class Gerador:
    def __init__(self):
        self.rng = np.random.default_rng(P.SEMENTE)
        Faker.seed(P.SEMENTE)
        self.fake = Faker("pt_BR")
        self.t = {nome: [] for nome in TABELAS}
        self.ids = defaultdict(int)
        self.marco = {area: inicio for area, inicio, _ in P.MARCOS}
        self.uso = defaultdict(int)
        self.ocupado = defaultdict(list)   # (paciente, dia) -> horários já marcados
        self.pausas = defaultdict(list)    # tratamento -> pausas (linha da tabela e anotação)
        self.numero_parcela = defaultdict(int)
        self.escala = {}
        self.pacientes = {}
        self.com_tratamento = []
        self.realizados = []      # (data, id_dentista, tipo, valor_liquido)
        self.vendas = []          # (data_entrada_paga, valor, id_tratamento)
        self.cartao = []          # (data, valor recebido, forma)

    # ---------- utilidades ----------

    def novo_id(self, tabela):
        self.ids[tabela] += 1
        return self.ids[tabela]

    def add(self, tabela, **linha):
        self.t[tabela].append(linha)
        return linha

    def sorteio(self, a, b):
        return int(self.rng.integers(a, b + 1))

    def escolher(self, opcoes, pesos=None):
        if pesos is not None:
            pesos = np.array(pesos, dtype=float)
            pesos = pesos / pesos.sum()
        return opcoes[int(self.rng.choice(len(opcoes), p=pesos))]

    def depois(self, area, d):
        return d >= self.marco[area]

    def preco(self, tipo, d):
        if tipo in P.PRECOS_REVISTOS and self.depois("preco", d):
            return P.PRECOS_REVISTOS[tipo]
        return P.PROCEDIMENTOS[tipo][2]

    def valor_item(self, tipo, d):
        if tipo in P.VARIACAO_PRECO:
            a, b = P.VARIACAO_PRECO[tipo]
            if tipo == "Cirurgia" and self.depois("preco", d):
                a, b = a * P.AUMENTO_VARIACAO_CIRURGIA, b * P.AUMENTO_VARIACAO_CIRURGIA
            return dinheiro(round(self.rng.uniform(a, b) / 5) * 5)
        return self.preco(tipo, d)

    # ---------- cadastros ----------

    def cadastros(self):
        for nome in P.ESPECIALIDADES:
            self.add("especialidade", id_especialidade=self.novo_id("especialidade"), nome=nome)
        self.esp = {r["nome"]: r["id_especialidade"] for r in self.t["especialidade"]}
        for nome in P.CONSULTORIOS:
            self.add("consultorio", id_consultorio=self.novo_id("consultorio"), nome=nome)
        self.dent = {}
        for nome, esp, cons, dias in P.DENTISTAS:
            i = self.novo_id("dentista")
            self.add("dentista", id_dentista=i, id_especialidade=self.esp[esp], nome=nome, ativo=True)
            self.dent[esp] = {"id": i, "consultorio": cons, "dias": dias}
        for nome in P.CANAIS:
            self.add("canal_captacao", id_canal=self.novo_id("canal_captacao"), nome=nome)
        self.canal = {r["nome"]: r["id_canal"] for r in self.t["canal_captacao"]}
        self.tipo = {}
        for nome, (esp, dur, preco, repasse, lab) in P.PROCEDIMENTOS.items():
            i = self.novo_id("tipo_procedimento")
            self.add("tipo_procedimento", id_tipo_procedimento=i, id_especialidade=self.esp[esp],
                     nome=nome, duracao_padrao_min=dur)
            self.tipo[nome] = i
            revisto = nome in P.PRECOS_REVISTOS
            fim_antigo = self.marco["preco"] - UM_DIA if revisto else None
            self.add("tabela_preco", id_preco=self.novo_id("tabela_preco"), id_tipo_procedimento=i,
                     vigencia_inicio=P.INICIO, vigencia_fim=fim_antigo, preco=preco,
                     repasse_dentista=repasse, custo_laboratorio=lab)
            if revisto:
                self.add("tabela_preco", id_preco=self.novo_id("tabela_preco"), id_tipo_procedimento=i,
                         vigencia_inicio=self.marco["preco"], vigencia_fim=None,
                         preco=P.PRECOS_REVISTOS[nome], repasse_dentista=repasse, custo_laboratorio=lab)
        self.forma = {}
        for nome, (proprio, taxa, _) in P.FORMAS.items():
            i = self.novo_id("forma_pagamento")
            self.add("forma_pagamento", id_forma=i, nome=nome, credito_proprio=proprio, taxa=taxa)
            self.forma[nome] = i
        for area, inicio, descricao in P.MARCOS:
            self.add("marco_mudanca", id_marco=self.novo_id("marco_mudanca"), area=area,
                     data_inicio=inicio, descricao=descricao)

    def calendario(self):
        feriados = {date.fromisoformat(f) for f in P.FERIADOS}
        self.dias_uteis = []
        d = P.INICIO
        while d <= P.FIM:
            util = d.weekday() < 5 and d not in feriados
            self.add("calendario", data=d, ano=d.year, mes=d.month, dia_util=util, feriado=d in feriados)
            if util:
                self.dias_uteis.append(d)
            d += UM_DIA
        camila = self.dent["Consultas"]
        for d in self.dias_uteis:
            if d.weekday() in camila["dias"]:
                for periodo in P.PERIODOS:
                    self.abrir_escala(d, camila, periodo)

    def novo_paciente(self, cadastro, menor_12=False):
        idade = self.sorteio(*P.IDADE_MENOR_12) if menor_12 else self.sorteio(*P.IDADE_ADULTO)
        nascimento = cadastro - timedelta(days=idade * 365 + self.sorteio(0, 364))
        i = self.novo_id("paciente")
        self.add("paciente", id_paciente=i, nome=self.fake.name(), data_nascimento=nascimento,
                 data_cadastro=cadastro)
        # livre_em: data em que terminou tudo o que foi aprovado (None = nunca teve tratamento)
        self.pacientes[i] = {"nascimento": nascimento, "cadastro": cadastro, "ultima_visita": cadastro, "livre_em": None,
                             "fechou_em": date.max}
        return i

    def terminar_em(self, paciente, fim):
        atual = self.pacientes[paciente]["livre_em"]
        self.pacientes[paciente]["livre_em"] = fim if atual is None else max(atual, fim)

    # ---------- agenda ----------

    def abrir_escala(self, d, dentista, periodo):
        chave = (d, dentista["consultorio"], periodo)
        if chave not in self.escala:
            i = self.novo_id("escala")
            self.add("escala", id_escala=i, data=d, id_consultorio=dentista["consultorio"],
                     id_dentista=dentista["id"], periodo=periodo)
            self.escala[chave] = i
        return self.escala[chave]

    def livre(self, paciente, d, inicio, duracao):
        fim = inicio + timedelta(minutes=duracao)
        return all(fim <= a or b <= inicio for a, b in self.ocupado[(paciente, d)])

    def achar_horario(self, dentista, desde, duracao, dias=None, ate=None, pausas=(), paciente=None):
        dias = dias if dias is not None else dentista["dias"]
        ate = ate or P.FIM
        k = bisect_left(self.dias_uteis, desde)
        while k < len(self.dias_uteis) and self.dias_uteis[k] <= ate:
            d = self.dias_uteis[k]
            k += 1
            if d.weekday() not in dias or any(a <= d and (b is None or d <= b) for a, b in pausas):
                continue
            for periodo, (h, mi) in P.PERIODOS.items():
                usado = self.uso[(d, dentista["consultorio"], periodo)]
                if usado + duracao <= P.MINUTOS_PERIODO:
                    inicio = datetime(d.year, d.month, d.day, h, mi) + timedelta(minutes=usado)
                    if paciente is None or self.livre(paciente, d, inicio, duracao):
                        return d, periodo, inicio
        return None

    def criar_agendamento(self, paciente, dentista, horario, duracao, status, origem, base):
        d, periodo, inicio = horario
        id_escala = self.abrir_escala(d, dentista, periodo)
        if status != "remarcado":
            self.uso[(d, dentista["consultorio"], periodo)] += duracao
            self.ocupado[(paciente, d)].append((inicio, inicio + timedelta(minutes=duracao)))
        antecedencia = self.sorteio(*P.ANTECEDENCIA_AGENDAMENTO)
        solicitacao = min(d, max(base, P.INICIO, d - timedelta(days=antecedencia)))
        desmarcado_por = data_desmarcacao = None
        if status == "remarcado":
            desmarcado_por = self.escolher(["paciente", "clinica"], P.QUEM_DESMARCA)
            data_desmarcacao = max(datetime.combine(solicitacao, datetime.min.time()),
                                   inicio - timedelta(days=self.sorteio(*P.ANTECEDENCIA_DESMARCACAO)))
        i = self.novo_id("agendamento")
        self.add("agendamento", id_agendamento=i, id_paciente=paciente, id_escala=id_escala,
                 id_agendamento_origem=origem, data_solicitacao=solicitacao, inicio=inicio,
                 duracao_min=duracao, status=status, desmarcado_por=desmarcado_por,
                 data_desmarcacao=data_desmarcacao)
        return i

    def marcar_ate_realizar(self, paciente, dentista, desde, duracao, itens=(), pausas=(), dias=None):
        """Marca o horário e, se o paciente falta ou desmarca, marca de novo."""
        origem, tentativas, base = None, 0, desde
        while True:
            horario = self.achar_horario(dentista, desde, duracao, dias=dias, pausas=pausas, paciente=paciente)
            if horario is None:
                if origem is not None:  # remarcação sem novo horário vira desmarcação
                    self.t["agendamento"][-1]["status"] = "desmarcado"
                return None
            r = self.rng.random()
            if tentativas < P.MAXIMO_REMARCACOES and r < P.PARTE_FALTA:
                status = "falta"
            elif tentativas < P.MAXIMO_REMARCACOES and r < P.PARTE_FALTA + P.PARTE_DESMARCA:
                status = "remarcado"
            else:
                status = "realizado"
            ag = self.criar_agendamento(paciente, dentista, horario, duracao, status, origem, base)
            assert self.t["agendamento"][-1]["id_agendamento"] == ag
            for item in itens:
                self.add("agendamento_item", id_agendamento=ag, id_item=item)
            if status == "realizado":
                self.pacientes[paciente]["ultima_visita"] = horario[0]
                return ag, horario[0]
            origem = ag if status == "remarcado" else None
            base = horario[0]
            desde = horario[0] + timedelta(days=self.sorteio(*P.DIAS_ATE_REMARCAR))
            tentativas += 1

    def registrar_procedimento(self, ag, d, tipo, dentista, valor, desconto, duracao, item=None, tratamento=None):
        i = self.novo_id("procedimento")
        self.add("procedimento", id_procedimento=i, id_agendamento=ag, id_item=item,
                 id_tratamento=tratamento, id_tipo_procedimento=self.tipo[tipo],
                 valor_bruto=dinheiro(valor), desconto=dinheiro(desconto), duracao_min=duracao)
        self.realizados.append((d, dentista["id"], tipo, dinheiro(valor - desconto)))
        return i

    # ---------- dinheiro ----------

    def movimentar(self, d, categoria, valor, descricao=None, **origem):
        if d > P.FIM or valor <= 0:
            return
        linha = {"id_parcela": None, "id_procedimento": None, "id_tratamento": None, "id_emprestimo": None}
        linha.update(origem)
        self.add("movimentacao", id_movimentacao=self.novo_id("movimentacao"),
                 id_categoria=self.cat[categoria], data=d, valor=dinheiro(valor),
                 descricao=descricao, **linha)

    def anotar(self, paciente, quando, tipo, texto, **ligacoes):
        if isinstance(quando, date) and not isinstance(quando, datetime):
            quando = datetime(quando.year, quando.month, quando.day, *P.HORA_ANOTACAO)
        if quando.date() > P.FIM:
            return
        linha = {"id_agendamento": None, "id_tratamento": None, "id_acao": None}
        linha.update(ligacoes)
        return self.add("anotacao_prontuario", id_anotacao=self.novo_id("anotacao_prontuario"),
                        id_paciente=paciente, data_hora=quando, tipo=tipo, anotacao=texto, **linha)

    def nova_parcela(self, tratamento, forma, vencimento, valor, origem="plano",
                     entrada=False, renegociacao=None):
        # número em sequência dentro do tratamento, para não repetir entre plano, mensalidade e renegociação
        self.numero_parcela[tratamento] += 1
        numero = self.numero_parcela[tratamento]
        i = self.novo_id("parcela")
        linha = self.add("parcela", id_parcela=i, id_tratamento=tratamento, id_forma=self.forma[forma],
                         id_renegociacao_origem=renegociacao, id_renegociacao_substituta=None,
                         numero=numero, entrada=entrada, origem=origem, vencimento=vencimento,
                         valor=dinheiro(valor))
        return linha

    def dividir(self, total, n):
        base = dinheiro(total / n)
        valores = [base] * n
        valores[-1] = dinheiro(total - base * (n - 1))
        return valores

    def receber(self, parcela, quando, forma):
        self.movimentar(quando, "Recebimento de tratamento", parcela["valor"], id_parcela=parcela["id_parcela"])
        if forma in ("Cartão de débito", "Cartão de crédito") and quando <= P.FIM:
            self.cartao.append((quando, parcela["valor"], forma))

    def comportamento(self, perfil, vencimento, emissao, parou):
        """Devolve a data de pagamento da parcela, ou None se não for paga."""
        tabela = P.PERFIS_DEPOIS if self.depois("credito", emissao) else P.PERFIS_ANTES
        _, (amin, amax), nunca = tabela[perfil]
        if parou or self.rng.random() < nunca:
            return None
        if self.rng.random() < P.PARTE_PONTUAL[perfil] or amax == 0:
            return max(emissao, vencimento - timedelta(days=self.sorteio(*P.PAGA_ANTES_DO_VENCIMENTO)))
        return vencimento + timedelta(days=self.sorteio(max(amin, 1), amax))

    def sortear_perfil(self, emissao):
        tabela = P.PERFIS_DEPOIS if self.depois("credito", emissao) else P.PERFIS_ANTES
        nomes = list(tabela)
        return self.escolher(nomes, [tabela[n][0] for n in nomes])

    def cobrar(self, paciente, parcela, pagamento):
        """Contatos de cobrança enquanto a parcela está em atraso."""
        venc = parcela["vencimento"]
        fim = pagamento if pagamento is not None else P.FIM + UM_DIA
        atraso = (min(fim, P.FIM + UM_DIA) - venc).days
        if atraso <= P.DIAS_SEM_COBRANCA:
            return
        if self.depois("cobranca", venc):
            for id_etapa, (dia, acao) in self.regua.items():
                if dia < atraso:
                    self.acao(paciente, parcela, venc + timedelta(days=dia), acao, id_etapa)
        elif self.rng.random() >= P.PARTE_SEM_CONTATO_ANTES and atraso > P.ACOES_ANTES[0]:
            for _ in range(self.sorteio(*P.CONTATOS_ANTES)):
                dia = self.sorteio(P.ACOES_ANTES[0], min(P.ACOES_ANTES[1], atraso - 1))
                self.acao(paciente, parcela, venc + timedelta(days=dia),
                          self.escolher(["mensagem", "ligacao"]), None)

    def acao(self, paciente, parcela, d, acao, etapa):
        if d > P.FIM:
            return
        i = self.novo_id("acao_cobranca")
        self.add("acao_cobranca", id_acao=i, id_parcela=parcela["id_parcela"], id_etapa=etapa, data=d, acao=acao)
        textos = {
            "mensagem": "Mensagem enviada sobre a parcela em aberto.",
            "ligacao": "Ligação sobre a parcela em aberto.",
            "alerta": "Aviso de negativação enviado.",
            "negativacao": "Nome enviado para negativação.",
            "juridico": "Caso enviado para cobrança jurídica.",
        }
        self.anotar(paciente, d, "cobranca", textos[acao], id_acao=i)

    def plano_de_pagamento(self, paciente, trat, total, fechamento, autoligado=False, forma=None):
        """Escolhe a forma, cria as parcelas e define quando cada uma é paga.

        Devolve se a forma permite cancelamento com devolução. As pausas do tratamento
        (só depois da mudança de cobrança) ficam em self.pausas.
        """
        if forma is None:
            formas = list(P.FORMAS)
            forma = self.escolher(formas, [P.FORMAS[f][2] for f in formas])
        perfil = None
        if forma == "Carnê" and self.depois("credito", fechamento):
            score = int(np.clip(self.rng.normal(P.SCORE_MEDIO, P.SCORE_DESVIO), *P.SCORE_ESCALA))
            restricao = bool(self.rng.random() < P.PARTE_RESTRICAO)
            aprovado = score >= P.SCORE_MINIMO and not restricao
            self.add("analise_credito", id_analise=self.novo_id("analise_credito"), id_paciente=paciente,
                     id_tratamento=trat, data=fechamento, score=score, restricao=restricao, aprovado=aprovado)
            if not aprovado:
                forma = "Cartão de crédito"
        cancelavel = False

        if forma in ("Dinheiro", "PIX", "Cartão de débito"):
            p = self.nova_parcela(trat, forma, fechamento, total)
            self.receber(p, fechamento, forma)
            self.vendas.append((fechamento, total, trat))
            cancelavel = True

        elif forma == "Cartão de crédito":
            maximo = next(n for limite, n in P.CARTAO_FAIXAS if total <= limite)
            n = self.sorteio(1, maximo)
            antecipa = not self.depois("caixa", fechamento)
            for k, valor in enumerate(self.dividir(total, n), start=1):
                p = self.nova_parcela(trat, forma, somar_meses(fechamento, k), valor)
                self.receber(p, fechamento if antecipa else p["vencimento"], forma)
            if antecipa:
                self.movimentar(fechamento, "Antecipação do cartão", total * P.ANTECIPACAO, id_tratamento=None)
            self.vendas.append((fechamento, total, trat))

        else:  # carnê próprio
            perfil = self.sortear_perfil(fechamento)
            if autoligado:
                entrada_valor, (maximo, minimo) = 0.0, P.CARNE_AUTOLIGADO
            else:
                limite, pct, maximo, minimo = next(f for f in P.CARNE_FAIXAS if total <= f[0])
                pct = self.rng.uniform(pct, pct + P.ENTRADA_EXTRA_VALOR_BAIXO) if limite == P.CARNE_FAIXAS[0][0] else pct
                entrada_valor = dinheiro(total * pct)
            restante = dinheiro(total - entrada_valor)
            n = max(1, min(maximo, int(restante // minimo)))
            n = self.sorteio(max(1, n // 2), n)
            parou = False
            parcelas = []
            if entrada_valor > 0:
                dividida = not self.depois("credito", fechamento) and self.rng.random() < P.PARTE_ENTRADA_DIVIDIDA_ANTES
                if dividida:
                    a, b = self.dividir(entrada_valor, 2)
                    p1 = self.nova_parcela(trat, "PIX", fechamento, a, entrada=True)
                    self.receber(p1, fechamento, "PIX")
                    p2 = self.nova_parcela(trat, "Carnê", somar_meses(fechamento, 1), b, entrada=True)
                    parcelas.append(p2)
                else:
                    p1 = self.nova_parcela(trat, self.escolher(["PIX", "Dinheiro"]), fechamento,
                                           entrada_valor, entrada=True)
                    self.receber(p1, fechamento, "PIX")
                self.vendas.append((fechamento, total, trat))
            for k, valor in enumerate(self.dividir(restante, n), start=1):
                parcelas.append(self.nova_parcela(trat, "Carnê", somar_meses(fechamento, k), valor))
            if entrada_valor == 0:
                self.vendas.append((fechamento, total, trat))
            self.pagar_carne(paciente, trat, parcelas, perfil, fechamento)
        return cancelavel

    def pausas_de(self, trat):
        return [(r["linha"]["data_inicio"], r["linha"]["data_fim"]) for r in self.pausas[trat]]

    def pausa_aberta(self, trat, d):
        return any(a <= d and (b is None or d <= b) for a, b in self.pausas_de(trat))

    def pagar_carne(self, paciente, trat, parcelas, perfil, emissao):
        parou = False
        for idx, p in enumerate(parcelas):
            if p["id_renegociacao_substituta"] is not None:
                continue
            pagamento = self.comportamento(perfil, p["vencimento"], emissao, parou)
            if pagamento is None and perfil == "ruim":
                parou = True
            venc = p["vencimento"]
            # Depois da mudança: renegociação na negativação e pausa do tratamento
            if self.depois("cobranca", venc) and (pagamento is None or (pagamento - venc).days > P.DIAS_ATE_PAUSA):
                inicio_pausa = venc + timedelta(days=P.DIAS_ATE_PAUSA)
                if inicio_pausa <= P.FIM and not self.pausa_aberta(trat, inicio_pausa):
                    fim_pausa = pagamento if pagamento is not None and pagamento <= P.FIM else None
                    linha = self.add("pausa_tratamento", id_pausa=self.novo_id("pausa_tratamento"),
                                     id_tratamento=trat, data_inicio=inicio_pausa, data_fim=fim_pausa)
                    nota = self.anotar(paciente, inicio_pausa, "clinica",
                                       "Tratamento pausado por falta de pagamento, conforme contrato.", id_tratamento=trat)
                    self.pausas[trat].append({"linha": linha, "nota": nota})
                data_reneg = venc + timedelta(days=self.sorteio(*P.DIAS_ATE_RENEGOCIAR))
                if pagamento is None and data_reneg <= P.FIM and self.rng.random() < P.PARTE_RENEGOCIA:
                    self.cobrar(paciente, p, data_reneg)
                    self.renegociar(paciente, trat, parcelas[idx:], data_reneg)
                    return
            if pagamento is not None and pagamento <= P.FIM:
                self.receber(p, pagamento, "Carnê")
            self.cobrar(paciente, p, pagamento)

    def renegociar(self, paciente, trat, abertas, quando):
        i = self.novo_id("renegociacao")
        self.add("renegociacao", id_renegociacao=i, id_tratamento=trat, data=quando)
        # a renegociação encerra a pausa: o tratamento volta a partir desta data
        for r in self.pausas[trat]:
            pa = r["linha"]
            if pa["data_inicio"] <= quando and (pa["data_fim"] is None or pa["data_fim"] > quando):
                pa["data_fim"] = quando
        total = 0.0
        for p in abertas:
            p["id_renegociacao_substituta"] = i
            total += p["valor"]
        n = self.sorteio(*P.PARCELAS_RENEGOCIACAO)
        paga = self.rng.random() < P.PARTE_PAGA_RENEGOCIACAO
        for k, valor in enumerate(self.dividir(dinheiro(total), n), start=1):
            p = self.nova_parcela(trat, "Carnê", somar_meses(quando, k), valor,
                                  origem="renegociacao", renegociacao=i)
            pagamento = max(quando, p["vencimento"] - timedelta(days=self.sorteio(*P.PAGA_ANTES_DO_VENCIMENTO))) if paga else None
            if pagamento is not None and pagamento <= P.FIM:
                self.receber(p, pagamento, "Carnê")
            self.cobrar(paciente, p, pagamento)
        self.anotar(paciente, quando, "financeiro",
                    f"Renegociou R$ {total:,.2f} em {n} parcelas.".replace(",", "X").replace(".", ",").replace("X", "."),
                    id_tratamento=trat)

    # ---------- consultas e tratamentos ----------

    def consultas_do_mes(self, m, inicio_mes, dias_mes):
        nome_fase = fase(m)
        saz = P.SAZONALIDADE.get(inicio_mes.month, 1.0)
        camila = self.dent["Consultas"]
        for canal, media in P.CONSULTAS_POR_CANAL[nome_fase].items():
            fator = saz
            if canal == "Tráfego pago":
                osc = P.OSCILACAO_TRAFEGO[nome_fase]
                sinal = 1 if m % 2 == 0 else -1
                fator *= 1 + sinal * osc * self.rng.uniform(*P.FORCA_OSCILACAO) if nome_fase == "instabilidade" \
                    else 1 + self.rng.normal(0, osc)
            for _ in range(int(self.rng.poisson(max(media * fator, 0)))):
                dia = dias_mes[self.sorteio(0, len(dias_mes) - 1)]
                self.uma_consulta(canal, dia, camila, nome_fase)

    def uma_consulta(self, canal, dia, camila, nome_fase):
        tipo, paciente = "inicial", None
        ja_fecharam = [p for p in self.com_tratamento if self.pacientes[p]["fechou_em"] < dia] \
            if canal == "Planejamento" else []
        if ja_fecharam:
            paciente = ja_fecharam[self.sorteio(0, len(ja_fecharam) - 1)]
            tipo = "planejamento"
        elif canal == "Lista de reativação":
            limite = dia - timedelta(days=30 * P.MESES_SEM_VISITA_REVISAO)
            # revisão: terminou tudo o que foi aprovado e já passou o prazo para voltar
            antigos = [p for p, info in self.pacientes.items()
                       if info["ultima_visita"] < limite and info["livre_em"] is not None and info["livre_em"] <= limite]
            if antigos:
                paciente = antigos[self.sorteio(0, len(antigos) - 1)]
                tipo = "revisao"
        if paciente is None:
            if canal in ("Planejamento", "Lista de reativação"):
                canal = "Indicação"
            paciente = self.novo_paciente(dia, menor_12=self.rng.random() < P.PARTE_MENOR_12)
        dentista, dias = camila, None
        if tipo != "planejamento" and dia.weekday() not in camila["dias"]:
            if self.depois("agenda", dia):
                # o clínico geral faz a consulta nos dias sem a dentista de consultas
                dentista, dias = self.dent["Clínico geral"], P.DIAS_CONSULTA_CLINICO
            elif self.rng.random() < P.PARTE_DESISTE_SEM_CONSULTA:
                return  # não havia consulta no dia e o paciente desistiu de esperar
        resultado = self.marcar_ate_realizar(paciente, dentista, dia, P.CONSULTA_DURACAO, dias=dias)
        if resultado is None:
            return
        ag, d = resultado
        idade = (d - self.pacientes[paciente]["nascimento"]).days // 365
        if idade < 12:
            modalidade = "menor_12"
        else:
            modalidade = "paga" if self.rng.random() < P.PARTE_PAGA_MAIOR_12 else "doacao"
        valor = self.preco("Consulta", d)
        desconto = valor if modalidade == "doacao" else 0.0
        proc = self.registrar_procedimento(ag, d, "Consulta", dentista, valor, desconto, P.CONSULTA_DURACAO)
        self.add("consulta", id_consulta=proc, id_canal=self.canal[canal], tipo=tipo, modalidade=modalidade)
        if modalidade != "doacao":
            self.movimentar(d, "Consulta paga", valor, id_procedimento=proc)
        chance = P.FECHAMENTO_POR_CANAL[canal]
        if canal == "Tráfego pago" and nome_fase == "crescimento":
            chance = P.FECHAMENTO_TRAFEGO_CRESCIMENTO
        if self.rng.random() < chance:
            baixo = P.PARTE_VALOR_BAIXO["Tráfego pago" if canal == "Tráfego pago" else "outros"]
            self.tratamento_geral(paciente, proc, d, valor_baixo=self.rng.random() < baixo)
        if tipo != "planejamento" and self.rng.random() < P.CHANCE_ORTODONTIA:
            self.tratamento_ortodontia(paciente, proc, d)

    def novo_tratamento(self, paciente, consulta, fechamento, tipo, mensalidade=None):
        self.pacientes[paciente]["fechou_em"] = min(self.pacientes[paciente]["fechou_em"], fechamento)
        i = self.novo_id("tratamento")
        linha = self.add("tratamento", id_tratamento=i, id_paciente=paciente, id_consulta=consulta, tipo=tipo,
                         data_fechamento=fechamento, mensalidade=mensalidade, data_conclusao=None,
                         data_cancelamento=None)
        return i, linha

    def tratamento_geral(self, paciente, consulta, fechamento, valor_baixo, legado=False):
        trat, linha = self.novo_tratamento(paciente, consulta, fechamento, "geral")
        if valor_baixo:
            tipos = [self.escolher(["Profilaxia", "Restauração"]) for _ in range(self.sorteio(1, 2))]
        else:
            n = int(min(P.MAXIMO_PROCEDIMENTOS, self.rng.poisson(P.PROCEDIMENTOS_POR_TRATAMENTO - 1) + 1))
            nomes = list(P.MISTURA)
            tipos = [self.escolher(nomes, [P.MISTURA[x] for x in nomes]) for _ in range(n)]
        ordem = {"Profilaxia": 0, "Restauração": 1, "Cirurgia": 2, "Prótese": 3}
        tipos.sort(key=ordem.get)
        itens = []
        for tipo in tipos:
            i = self.novo_id("item_tratamento")
            item = self.add("item_tratamento", id_item=i, id_tratamento=trat,
                            id_tipo_procedimento=self.tipo[tipo], valor_tabela=self.valor_item(tipo, fechamento),
                            desconto=0.0, data_cancelamento=None)
            item["_tipo"] = tipo
            itens.append(item)
        bruto = sum(it["valor_tabela"] for it in itens)
        if legado:
            cancelavel = False
        else:
            cancelavel = self.plano_e_desconto(paciente, trat, itens, bruto, fechamento)
            self.anotar(paciente, fechamento, "negociacao",
                        f"Fechou tratamento com {len(itens)} procedimentos.", id_tratamento=trat)
        total = sum(it["valor_tabela"] - it["desconto"] for it in itens)
        self.com_tratamento.append(paciente)
        inicio = max(fechamento, P.INICIO) if legado else fechamento
        self.executar_itens(paciente, trat, linha, itens, inicio, cancelavel, total)
        self.terminar_em(paciente, linha["data_conclusao"] or linha["data_cancelamento"] or date.max)

    def plano_e_desconto(self, paciente, trat, itens, bruto, fechamento):
        # Desconto à vista decidido antes das parcelas, para a soma bater com o total
        formas = list(P.FORMAS)
        forma = self.escolher(formas, [P.FORMAS[f][2] for f in formas])
        if forma in ("Dinheiro", "PIX"):
            pct = self.rng.uniform(0, P.DESCONTO_A_VISTA_MAXIMO)
            for it in itens:
                it["desconto"] = dinheiro(it["valor_tabela"] * pct)
        total = dinheiro(sum(it["valor_tabela"] - it["desconto"] for it in itens))
        return self.plano_de_pagamento(paciente, trat, total, fechamento, forma=forma)

    def executar_itens(self, paciente, trat, linha, itens, fechamento, cancelavel, total):
        cancela = cancelavel and len(itens) > 1 and self.rng.random() < P.PARTE_CANCELADOS
        para_em = self.sorteio(1, len(itens) - 1) if cancela else None
        desde = fechamento + timedelta(days=self.sorteio(*P.DIAS_ATE_PRIMEIRO_ITEM))
        realizado_valor, ultimo, ultimo_retorno, k = 0.0, None, None, 0
        while k < len(itens):
            if para_em is not None and k >= para_em:
                quando = (ultimo or fechamento) + timedelta(days=7)
                if ultimo_retorno is not None:  # não cancela antes de um retorno já feito
                    quando = max(quando, ultimo_retorno + timedelta(days=1))
                if quando > P.FIM:
                    break
                for it in itens[k:]:
                    it["data_cancelamento"] = quando
                linha["data_cancelamento"] = quando
                self.movimentar(quando, "Devolução", total - realizado_valor, id_tratamento=trat)
                self.anotar(paciente, quando, "financeiro", "Tratamento cancelado; diferença devolvida.",
                            id_tratamento=trat)
                return
            grupo = [itens[k]]
            if (k + 1 < len(itens) and itens[k]["_tipo"] != "Cirurgia" and itens[k + 1]["_tipo"] != "Cirurgia"
                    and self.rng.random() < P.PARTE_DOIS_ITENS_NO_MESMO_HORARIO):
                grupo.append(itens[k + 1])
            esp = "Cirurgia" if grupo[0]["_tipo"] == "Cirurgia" else "Clínico geral"
            dentista = self.dent[esp]
            duracoes = [self.duracao(it["_tipo"]) for it in grupo]
            res = self.marcar_ate_realizar(paciente, dentista, desde, sum(duracoes),
                                           itens=[it["id_item"] for it in grupo], pausas=self.pausas_de(trat))
            if res is None:
                return
            ag, d = res
            for it, dur in zip(grupo, duracoes):
                self.registrar_procedimento(ag, d, it["_tipo"], dentista, it["valor_tabela"], it["desconto"],
                                            dur, item=it["id_item"])
                realizado_valor += it["valor_tabela"] - it["desconto"]
                dr = self.retorno(paciente, trat, it["_tipo"], d)
                if dr is not None:
                    ultimo_retorno = max(ultimo_retorno or dr, dr)
            ultimo, k = d, k + len(grupo)
            desde = d + timedelta(days=self.sorteio(*P.DIAS_ENTRE_ITENS))
        if k == len(itens) and ultimo is not None:
            linha["data_conclusao"] = ultimo

    def duracao(self, tipo):
        if tipo == "Cirurgia":
            valores, pesos = P.DURACAO_CIRURGIA
            return int(self.escolher(valores, pesos))
        if tipo == "Restauração":
            return int(self.escolher(P.DURACAO_RESTAURACAO))
        return P.PROCEDIMENTOS[tipo][1]

    def retorno(self, paciente, trat, tipo, d):
        if self.rng.random() >= P.RETORNO_APOS.get(tipo, 0.0):
            return
        dentista = self.dent["Clínico geral"]
        res = self.marcar_ate_realizar(paciente, dentista, d + timedelta(days=self.sorteio(*P.DIAS_ATE_RETORNO)),
                                       P.PROCEDIMENTOS["Retorno"][1], pausas=self.pausas_de(trat))
        if res is None:
            return None
        ag, dr = res
        self.registrar_procedimento(ag, dr, "Retorno", dentista, 0.0, 0.0, P.PROCEDIMENTOS["Retorno"][1],
                                    tratamento=trat)
        return dr

    # ---------- ortodontia ----------

    def tratamento_ortodontia(self, paciente, consulta, fechamento, legado_meses=None):
        autoligado = self.rng.random() < P.PARTE_AUTOLIGADO
        duracao = self.sorteio(*P.DURACAO_ORTODONTIA)
        mensalidade = None
        if not autoligado:
            a, b = P.MENSALIDADE_CONVENCIONAL
            fator = self.preco("Manutenção ortodôntica", fechamento) / P.PROCEDIMENTOS["Manutenção ortodôntica"][2]
            mensalidade = dinheiro(round(self.rng.uniform(a, b) * fator / 5) * 5)
        trat, linha = self.novo_tratamento(paciente, consulta, fechamento,
                                           "autoligado" if autoligado else "convencional", mensalidade)
        info = {"id": trat, "linha": linha, "paciente": paciente, "autoligado": autoligado,
                "mensalidade": mensalidade, "inicio": numero_do_mes(fechamento) + 1, "fim": None, "sumido": set()}
        if legado_meses is not None:
            info["inicio"] = 1
            info["fim"] = legado_meses
        else:
            info["fim"] = info["inicio"] + duracao - 1
            self.anotar(paciente, fechamento, "negociacao", "Fechou tratamento ortodôntico.", id_tratamento=trat)
            if autoligado:
                valor = self.valor_item("Instalação do aparelho autoligado", fechamento)
                i = self.novo_id("item_tratamento")
                item = self.add("item_tratamento", id_item=i, id_tratamento=trat,
                                id_tipo_procedimento=self.tipo["Instalação do aparelho autoligado"],
                                valor_tabela=valor, desconto=0.0, data_cancelamento=None)
                self.plano_de_pagamento(paciente, trat, valor, fechamento, autoligado=True)
                dentista = self.dent["Ortodontia"]
                res = self.marcar_ate_realizar(paciente, dentista, fechamento + timedelta(days=self.sorteio(*P.DIAS_ATE_PRIMEIRO_ITEM)),
                                               P.PROCEDIMENTOS["Instalação do aparelho autoligado"][1], itens=[i])
                if res is not None:
                    ag, d = res
                    self.registrar_procedimento(ag, d, "Instalação do aparelho autoligado", dentista, valor, 0.0,
                                                P.PROCEDIMENTOS["Instalação do aparelho autoligado"][1], item=i)
        if self.rng.random() < P.PARTE_SOMEM:
            comeco = self.sorteio(info["inicio"], max(info["inicio"], info["fim"] - 1))
            info["sumido"] = set(range(comeco, comeco + self.sorteio(*P.MESES_SUMIDO)))
        if not autoligado:
            info["perfil"] = None
        self.ortodontia.append(info)
        self.terminar_em(paciente, somar_meses(P.INICIO, info["fim"]))

    def ortodontia_do_mes(self, m, inicio_mes, dias_mes):
        dentista = self.dent["Ortodontia"]
        fim_mes = dias_mes[-1]
        recorrente = self.depois("ortodontia", inicio_mes)
        presenca = P.PRESENCA_MENSAL["depois" if recorrente else "antes"] * P.SAZONALIDADE.get(inicio_mes.month, 1.0)
        for info in self.ortodontia:
            if not info["inicio"] <= m <= info["fim"] or info["linha"]["data_cancelamento"]:
                continue
            paciente, trat = info["paciente"], info["id"]
            if m == info["fim"]:
                info["linha"]["data_conclusao"] = fim_mes
            if recorrente and not info["autoligado"]:
                if info["perfil"] is None:
                    info["perfil"] = self.sortear_perfil(inicio_mes)
                venc = date(inicio_mes.year, inicio_mes.month, P.DIA_VENCIMENTO_RECORRENTE)
                p = self.nova_parcela(trat, "Carnê", venc, info["mensalidade"], origem="recorrente")
                self.pagar_carne(paciente, trat, [p], info["perfil"], venc - timedelta(days=P.DIA_VENCIMENTO_RECORRENTE - 1))
            if m in info["sumido"] or self.rng.random() >= presenca:
                continue
            dia = dias_mes[self.sorteio(0, len(dias_mes) - 1)]
            dur = P.PROCEDIMENTOS["Manutenção ortodôntica"][1]
            extra = dict(ate=fim_mes, pausas=self.pausas_de(trat), paciente=paciente)
            horario = (self.achar_horario(dentista, dia, dur, dias=[0, 1], **extra)
                       or self.achar_horario(dentista, dias_mes[0], dur, dias=[0, 1], **extra)
                       or self.achar_horario(dentista, dias_mes[0], dur, dias=[P.DIA_EXTRA_ORTODONTIA], **extra))
            if horario is None:
                continue
            falta = self.rng.random() < P.PARTE_FALTA
            ag = self.criar_agendamento(paciente, dentista, horario, dur, "falta" if falta else "realizado",
                                        None, horario[0])
            if falta:
                continue
            d = horario[0]
            self.pacientes[paciente]["ultima_visita"] = d
            valor = 0.0 if info["autoligado"] else info["mensalidade"]
            self.registrar_procedimento(ag, d, "Manutenção ortodôntica", dentista, valor, 0.0, dur, tratamento=trat)
            if not info["autoligado"] and not recorrente:
                forma = self.escolher(list(P.FORMAS_NA_VISITA), list(P.FORMAS_NA_VISITA.values()))
                p = self.nova_parcela(trat, forma, d, valor, origem="visita")
                self.receber(p, d, forma)
            if m == info["fim"]:
                fim = max(d, info["linha"]["data_fechamento"])
                if recorrente and not info["autoligado"]:  # a última mensalidade vence antes de concluir
                    fim = max(fim, date(inicio_mes.year, inicio_mes.month, P.DIA_VENCIMENTO_RECORRENTE))
                info["linha"]["data_conclusao"] = fim

    def ortodontia_inicial(self):
        self.ortodontia = []
        for _ in range(P.ORTODONTIA_INICIAL):
            cadastro = P.INICIO - timedelta(days=self.sorteio(*P.DIAS_DE_CADASTRO_ORTODONTIA))
            paciente = self.novo_paciente(cadastro)
            restante = self.sorteio(P.DURACAO_ORTODONTIA[0] // 4, P.DURACAO_ORTODONTIA[1])
            fechamento = P.INICIO - timedelta(days=30 * self.sorteio(1, max(1, P.DURACAO_ORTODONTIA[1] - restante)))
            fechamento = max(fechamento, cadastro)
            self.tratamento_ortodontia(paciente, None, fechamento, legado_meses=restante)

    # ---------- fila de espera ----------

    def fila_do_mes(self, dias_mes):
        for _ in range(int(self.rng.poisson(P.FILA_POR_MES))):
            entrada = dias_mes[self.sorteio(0, len(dias_mes) - 1)]
            cadastrados = [p for p, info in self.pacientes.items() if info["cadastro"] <= entrada]
            paciente = cadastrados[self.sorteio(0, len(cadastrados) - 1)]
            if self.rng.random() < P.PARTE_DESISTE_FILA:
                saida, resultado = entrada + timedelta(days=P.DIAS_DESISTENCIA_FILA), "desistiu"
            else:
                saida, resultado = entrada + timedelta(days=self.sorteio(*P.DIAS_NA_FILA)), "agendado"
            if saida > P.FIM:
                saida = resultado = None
            self.add("fila_espera", id_fila=self.novo_id("fila_espera"), id_paciente=paciente,
                     id_especialidade=self.esp[self.escolher(["Cirurgia", "Ortodontia"])],
                     data_entrada=entrada, data_saida=saida, resultado=resultado)

    def tirar_pausas_depois_do_fim(self):
        """Pausa que começaria depois de o tratamento terminar não acontece: sai a pausa e a anotação."""
        trat = {t["id_tratamento"]: t for t in self.t["tratamento"]}
        sair_pausa, sair_nota = set(), set()
        for id_trat, lista in self.pausas.items():
            t = trat[id_trat]
            fim = t["data_conclusao"] or t["data_cancelamento"]
            for r in lista:
                if fim is not None and r["linha"]["data_inicio"] > fim:
                    sair_pausa.add(r["linha"]["id_pausa"])
                    if r["nota"] is not None:
                        sair_nota.add(r["nota"]["id_anotacao"])
        self.t["pausa_tratamento"] = [x for x in self.t["pausa_tratamento"] if x["id_pausa"] not in sair_pausa]
        self.t["anotacao_prontuario"] = [x for x in self.t["anotacao_prontuario"] if x["id_anotacao"] not in sair_nota]

    # ---------- caixa ----------

    def categorias(self):
        self.cat = {}

        def nova(nome, tipo, grupo, pai=None):
            i = self.novo_id("categoria_financeira")
            self.add("categoria_financeira", id_categoria=i, id_categoria_pai=pai, nome=nome, tipo=tipo, grupo=grupo)
            self.cat[nome] = i
            return i

        nova("Saldo inicial", "receita", "saldo_inicial")
        nova("Recebimento de tratamento", "receita", "venda")
        nova("Consulta paga", "receita", "venda")
        nova("Empréstimo recebido", "receita", "financiamento")
        pai = nova("Custos fixos", "despesa", "fixo")
        for item in P.CUSTOS_FIXOS:
            nova(item, "despesa", "fixo", pai)
        for nome in ("Repasse dos dentistas", "Laboratório", "Material por atendimento", "Impostos",
                     "Dentista de consultas", "Taxa de cartão"):
            nova(nome, "despesa", "variavel")
        nova("Eventuais", "despesa", "eventual")
        nova("Devolução", "despesa", "devolucao")
        nova("Parcela do empréstimo", "despesa", "financiamento")
        nova("Amortização extra do empréstimo", "despesa", "amortizacao")
        nova("Reforma", "despesa", "investimento")
        nova("Antecipação do cartão", "despesa", "antecipacao")

    def regras_e_regua(self):
        for vigencia, fim, regra in ((P.INICIO, self.marco["comissao"] - UM_DIA, P.COMISSAO_ANTES),
                                     (self.marco["comissao"], None, P.COMISSAO_DEPOIS)):
            i = self.novo_id("regra_comissao")
            bonus = regra["bonus"] or (None, None)
            self.add("regra_comissao", id_regra=i, id_dentista=self.dent["Consultas"]["id"], vigencia_inicio=vigencia,
                     vigencia_fim=fim, base=regra["base"], fixo=regra["fixo"], bonus_valor_minimo=bonus[0],
                     bonus_valor=bonus[1])
            for minimo, pct in regra["faixas"]:
                self.add("faixa_comissao", id_faixa=self.novo_id("faixa_comissao"), id_regra=i,
                         faturamento_minimo=minimo, percentual=pct)
        self.regua = {}
        for dia, acao in P.REGUA:
            i = self.novo_id("regua_cobranca")
            self.add("regua_cobranca", id_etapa=i, vigencia_inicio=self.marco["cobranca"], vigencia_fim=None,
                     dia_atraso=dia, acao=acao)
            self.regua[i] = (dia, acao)
        for m in range(1, P.MESES + 1):
            self.add("meta_mensal", mes=somar_meses(P.INICIO, m - 1), meta_vendas=P.META_MENSAL)

    def caixa(self):
        self.movimentar(P.INICIO, "Saldo inicial", P.SALDO_INICIAL)
        e = P.EMPRESTIMO
        id_emp = self.novo_id("emprestimo")
        j = e["taxa_mensal"]
        pmt = dinheiro(e["valor"] * j / (1 - (1 + j) ** -e["parcelas"]))
        self.add("emprestimo", id_emprestimo=id_emp, data_contratacao=e["data"], valor=e["valor"],
                 taxa_mensal=j, qtd_parcelas=e["parcelas"])
        self.movimentar(e["data"], "Empréstimo recebido", e["valor"], id_emprestimo=id_emp)
        for k in range(1, e["parcelas"] + 1):
            self.movimentar(somar_meses(e["data"], k), "Parcela do empréstimo", pmt, id_emprestimo=id_emp)
        for dia, valor in P.REFORMA:
            self.movimentar(dia, "Reforma", valor)

        tabela_repasse = {n: v[3] for n, v in P.PROCEDIMENTOS.items()}
        tabela_lab = {n: v[4] for n, v in P.PROCEDIMENTOS.items()}
        nomes_dent = {r["id_dentista"]: r["nome"] for r in self.t["dentista"]}
        por_mes = defaultdict(list)
        for d, dent, tipo, liquido in self.realizados:
            por_mes[(d.year, d.month)].append((dent, tipo, liquido))
        cartao_mes = defaultdict(float)
        for d, valor, forma in self.cartao:
            cartao_mes[(d.year, d.month)] += valor * P.FORMAS[forma][1]
        vendas_mes = defaultdict(list)
        for d, valor, trat in self.vendas:
            vendas_mes[(d.year, d.month)].append(valor)
        recebido_mes = defaultdict(float)
        venda_ids = {self.cat["Recebimento de tratamento"], self.cat["Consulta paga"]}
        for mv in self.t["movimentacao"]:
            if mv["id_categoria"] in venda_ids:
                recebido_mes[(mv["data"].year, mv["data"].month)] += mv["valor"]

        for m in range(1, P.MESES + 1):
            inicio_mes = somar_meses(P.INICIO, m - 1)
            chave = (inicio_mes.year, inicio_mes.month)
            seguinte = somar_meses(inicio_mes, 1)
            nome_fase = fase(m)
            a, b = P.NIVEL_CUSTO_FIXO[nome_fase]
            meses_fase = list(P.FASES[nome_fase])
            pos = (m - meses_fase[0]) / max(1, len(meses_fase) - 1)
            nivel = a + (b - a) * pos
            for item, valor in P.CUSTOS_FIXOS.items():
                corte = P.CORTE_DEPOIS.get(item, 1.0) if self.depois("gastos", inicio_mes) else 1.0
                self.movimentar(inicio_mes.replace(day=P.DIA_PAGAMENTO_FIXO), item, valor * nivel * corte)

            feitos = por_mes[chave]
            # No primeiro mês também se pagam as contas variáveis do mês anterior ao início dos dados
            pagamentos = [seguinte] + ([inicio_mes] if m == 1 else [])
            for quando in pagamentos:
                repasse = defaultdict(float)
                for dent, tipo, _ in feitos:
                    repasse[dent] += tabela_repasse[tipo]
                dia_var = quando.replace(day=P.DIA_PAGAMENTO_VARIAVEL)
                for dent, valor in repasse.items():
                    self.movimentar(dia_var, "Repasse dos dentistas", valor, descricao=nomes_dent[dent])
                self.movimentar(dia_var, "Laboratório", sum(tabela_lab[t] for _, t, _ in feitos))
                self.movimentar(dia_var, "Material por atendimento", P.DENTAL_POR_ATENDIMENTO * len(feitos))
                receita = sum(v for _, _, v in feitos)
                self.movimentar(quando.replace(day=P.DIA_PAGAMENTO_IMPOSTO), "Impostos", receita * P.IMPOSTO)
            self.movimentar(inicio_mes.replace(day=P.DIA_EVENTUAIS), "Eventuais", self.rng.uniform(*P.EVENTUAIS))
            self.movimentar(inicio_mes.replace(day=P.DIA_TAXA_CARTAO), "Taxa de cartão", cartao_mes[chave])

            regra = P.COMISSAO_DEPOIS if self.depois("comissao", inicio_mes) else P.COMISSAO_ANTES
            base = recebido_mes[chave] if regra["base"] == "recebido" else sum(vendas_mes[chave])
            pct = 0.0
            for minimo, p in regra["faixas"]:
                if base >= minimo:
                    pct = p
            comissao = regra["fixo"] + base * pct
            if regra["bonus"]:
                comissao += regra["bonus"][1] * sum(1 for v in vendas_mes[chave] if v > regra["bonus"][0])
            for quando in pagamentos:
                self.movimentar(quando.replace(day=P.DIA_PAGAMENTO_FIXO), "Dentista de consultas", comissao)
        self.amortizar(id_emp, pmt)

    def amortizar(self, emprestimo, parcela):
        """No último dia do mês, com o lucro já conhecido, paga uma parte a mais da parcela."""
        inicio = self.marco["emprestimo"]
        for crescimento, parte in P.FAIXAS_AMORTIZACAO:
            self.add("faixa_amortizacao", id_faixa=self.novo_id("faixa_amortizacao"), id_emprestimo=emprestimo,
                     vigencia_inicio=inicio, crescimento_minimo=crescimento, parte_da_parcela=parte)
        categorias = {c["id_categoria"]: c for c in self.t["categoria_financeira"]}
        lucro = defaultdict(float)
        for mv in self.t["movimentacao"]:
            c = categorias[mv["id_categoria"]]
            chave = (mv["data"].year, mv["data"].month)
            if c["tipo"] == "receita" and c["grupo"] == "venda":
                lucro[chave] += mv["valor"]
            elif c["tipo"] == "despesa" and c["grupo"] != "investimento":
                lucro[chave] -= mv["valor"]
        mes = inicio
        while mes <= P.FIM:
            anterior = somar_meses(mes, -1)
            atual, passado = (round(lucro[(m.year, m.month)], 2) for m in (mes, anterior))
            cresceu = round(atual / passado - 1, 6) if passado > 0 else 0.0  # depois de um prejuízo, vale o mínimo
            parte = max(p for minimo, p in P.FAIXAS_AMORTIZACAO if minimo == 0 or cresceu >= minimo)
            self.movimentar(somar_meses(mes, 1) - UM_DIA, "Amortização extra do empréstimo", parcela * parte,
                            id_emprestimo=emprestimo)
            mes = somar_meses(mes, 1)

    # ---------- execução ----------

    def gerar(self):
        self.cadastros()
        self.categorias()
        self.regras_e_regua()
        self.calendario()
        for _ in range(P.PACIENTES_ANTIGOS):
            antigo = self.novo_paciente(P.INICIO - timedelta(days=self.sorteio(*P.DIAS_DE_CADASTRO_ANTIGOS)))
            self.terminar_em(antigo, self.pacientes[antigo]["ultima_visita"])  # já tinham terminado o tratamento
        self.ortodontia_inicial()
        for _ in range(P.TRATAMENTOS_EM_ANDAMENTO):
            fechamento = P.INICIO - timedelta(days=self.sorteio(*P.DIAS_DESDE_FECHAMENTO_EM_ANDAMENTO))
            paciente = self.novo_paciente(fechamento)
            self.tratamento_geral(paciente, None, fechamento, valor_baixo=False, legado=True)
        for m in range(1, P.MESES + 1):
            inicio_mes = somar_meses(P.INICIO, m - 1)
            dias_mes = [d for d in self.dias_uteis if (d.year, d.month) == (inicio_mes.year, inicio_mes.month)]
            self.ortodontia_do_mes(m, inicio_mes, dias_mes)
            self.consultas_do_mes(m, inicio_mes, dias_mes)
            self.fila_do_mes(dias_mes)
        self.caixa()
        self.tirar_pausas_depois_do_fim()
        for it in self.t["item_tratamento"]:
            it.pop("_tipo", None)
        return self.t


def salvar(tabelas, pasta=SAIDA):
    pasta.mkdir(parents=True, exist_ok=True)
    for nome in TABELAS:
        df = pd.DataFrame(tabelas[nome]).convert_dtypes()
        df.to_csv(pasta / f"{nome}.csv", index=False, lineterminator="\n")
        print(f"{nome:22s} {len(df):7d} linhas")


if __name__ == "__main__":
    salvar(Gerador().gerar())
