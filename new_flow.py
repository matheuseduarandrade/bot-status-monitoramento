
import os
import json
import time
import logging

from datetime import datetime, timedelta
from dotenv import load_dotenv
import telebot


# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")
GRUPO_ID = os.getenv("GRUPO_ID")

if not TOKEN:
    raise ValueError("TELEGRAM_TOKEN não configurado no arquivo .env")

if not GRUPO_ID:
    raise ValueError("GRUPO_ID não configurado no arquivo .env")

GRUPO_ID = int(GRUPO_ID)

bot = telebot.TeleBot(TOKEN)

MINUTOS_ANTECEDENCIA = 20
INTERVALO_VERIFICACAO = 20

ARQUIVO_ALERTAS = "alertas_enviados.json"

DIAS_SEMANA = {
    0: "SEGUNDA-FEIRA",
    1: "TERÇA-FEIRA",
    2: "QUARTA-FEIRA",
    3: "QUINTA-FEIRA",
    4: "SEXTA-FEIRA",
    5: "SÁBADO",
    6: "DOMINGO",
}


# ==========================================================
# AGENDA GERAL NEW FLOW
# ==========================================================

AGENDA = [

    # ------------------------------------------------------
    # ANDINA
    # ------------------------------------------------------

    {
        "empresa": "ANDINA",
        "unidade": "CARIACICA",
        "tecnico": "Irving",
        "dia": 0,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "ANDINA",
        "unidade": "BANGU",
        "tecnico": "Lucas",
        "dia": 0,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "ANDINA",
        "unidade": "NOVA IGUAÇU",
        "tecnico": "Alexandro",
        "dia": 1,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "ANDINA",
        "unidade": "CAJU",
        "tecnico": "Lucas",
        "dia": 3,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "ANDINA",
        "unidade": "CAXIAS",
        "tecnico": "Henrique",
        "dia": 3,
        "inicio": "14:00",
        "fim": "21:00",
    },
    {
        "empresa": "ANDINA",
        "unidade": "NOVA IGUAÇU",
        "tecnico": "Alexandro",
        "dia": 3,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "ANDINA",
        "unidade": "JACAREPAGUÁ",
        "tecnico": "Henrique",
        "dia": 4,
        "inicio": "14:00",
        "fim": "21:00",
    },


    # ------------------------------------------------------
    # FEMSA
    # ------------------------------------------------------

    {
        "empresa": "FEMSA",
        "unidade": "PORTO ALEGRE",
        "tecnico": "Bernardo",
        "dia": 2,
        "inicio": "16:00",
        "fim": "21:00",
    },
    {
        "empresa": "FEMSA",
        "unidade": "ARAUCÁRIA",
        "tecnico": "Willian",
        "dia": 2,
        "inicio": "16:00",
        "fim": "21:00",
    },
    {
        "empresa": "FEMSA",
        "unidade": "CURITIBA",
        "tecnico": "Willian",
        "dia": 4,
        "inicio": "16:00",
        "fim": "21:00",
    },


    # ------------------------------------------------------
    # SOLAR
    # ------------------------------------------------------

    {
        "empresa": "SOLAR",
        "unidade": "OUTEIRO",
        "tecnico": "Paulo Ighor",
        "dia": 0,
        "inicio": "16:00",
        "fim": "22:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "OUTEIRO",
        "tecnico": "Paulo Ighor",
        "dia": 1,
        "inicio": "16:00",
        "fim": "22:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "BELÉM",
        "tecnico": "Petter",
        "dia": 0,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "BELÉM",
        "tecnico": "Petter",
        "dia": 1,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "JABOATÃO",
        "tecnico": "Marcos",
        "dia": 2,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "RETIRO",
        "tecnico": "Michael",
        "dia": 2,
        "inicio": "15:00",
        "fim": "20:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "MANAUS",
        "tecnico": "Walerson",
        "dia": 3,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "SUAPE",
        "tecnico": "Marcos",
        "dia": 3,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "ARRUDA",
        "tecnico": "Marcos",
        "dia": 4,
        "inicio": "08:00",
        "fim": "18:00",
    },
    {
        "empresa": "SOLAR",
        "unidade": "MARACANAÚ",
        "tecnico": "Luiz",
        "dia": 4,
        "inicio": "08:00",
        "fim": "18:00",
    },

]


# ==========================================================
# CONTROLE DE ALERTAS
# ==========================================================

def carregar_alertas():

    if not os.path.exists(ARQUIVO_ALERTAS):
        return set()

    try:
        with open(ARQUIVO_ALERTAS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        return set(dados)

    except (json.JSONDecodeError, OSError):
        logging.exception("Erro ao carregar histórico de alertas")
        return set()


def salvar_alertas():

    temporario = ARQUIVO_ALERTAS + ".tmp"

    with open(temporario, "w", encoding="utf-8") as arquivo:
        json.dump(sorted(ALERTAS_ENVIADOS), arquivo, ensure_ascii=False)

    os.replace(temporario, ARQUIVO_ALERTAS)


ALERTAS_ENVIADOS = carregar_alertas()


# ==========================================================
# MONTAGEM DA MENSAGEM
# ==========================================================

def montar_mensagem(item, data):

    return f"""
🚨 PROJETO {item["empresa"]} NEW FLOW 🚨

👨‍🔧 TÉCNICO: {item["tecnico"]}
🔧 AUTO-ELÉTRICA: Queonetics

📅 AGENDAMENTO: {data.strftime("%d/%m/%Y")}
🕒 HORÁRIO: {item["inicio"]} às {item["fim"]}

📍 BRANCH ARGOS: {item["unidade"]}

🏢 OPERAÇÃO: {item["empresa"]}

===================================
"""


# ==========================================================
# VERIFICAÇÃO DOS AGENDAMENTOS
# ==========================================================

def verificar_agendamentos():

    agora = datetime.now()

    for item in AGENDA:

        if agora.weekday() != item["dia"]:
            continue

        data_inicio = datetime.strptime(
            f'{agora.strftime("%Y-%m-%d")} {item["inicio"]}',
            "%Y-%m-%d %H:%M"
        )

        data_alerta = data_inicio - timedelta(
            minutes=MINUTOS_ANTECEDENCIA
        )

        chave = (
            f'{item["empresa"]}_'
            f'{item["unidade"]}_'
            f'{item["tecnico"]}_'
            f'{agora.strftime("%Y-%m-%d")}_'
            f'{item["inicio"]}'
        )

        # Ainda não chegou o horário do alerta
        if agora < data_alerta:
            continue

        # Não enviar depois do início do atendimento
        if agora >= data_inicio:
            continue

        # Impede alertas duplicados
        if chave in ALERTAS_ENVIADOS:
            continue

        try:

            bot.send_message(
                GRUPO_ID,
                montar_mensagem(item, agora)
            )

            ALERTAS_ENVIADOS.add(chave)
            salvar_alertas()

            logging.info(
                "[%s] Alerta enviado: %s - %s",
                item["empresa"],
                item["unidade"],
                item["tecnico"]
            )

        except Exception:

            logging.exception(
                "[%s] Erro ao enviar alerta para %s",
                item["empresa"],
                item["unidade"]
            )


# ==========================================================
# INICIALIZAÇÃO
# ==========================================================

def iniciar_new_flow():

    logging.info("====================================")
    logging.info("       NEW FLOW INICIADO")
    logging.info("====================================")

    logging.info("ANDINA: monitoramento ativo")
    logging.info("FEMSA: monitoramento ativo")
    logging.info("SOLAR: monitoramento ativo")

    logging.info("Antecedência dos alertas: %s minutos",
                 MINUTOS_ANTECEDENCIA)

    while True:

        try:

            verificar_agendamentos()

        except Exception:

            logging.exception("Erro geral no monitoramento")

        time.sleep(INTERVALO_VERIFICACAO)


# ==========================================================
# EXECUÇÃO
# ==========================================================

if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    try:
        iniciar_new_flow()

    except KeyboardInterrupt:
        logging.info("NEW FLOW encerrado manualmente.")
