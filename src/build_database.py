"""
Gera e valida a base canonica completa de interacoes da 1a Temporada de Severance (S01E01-S01E09).

Garante:
- Ordenacao alfabetica estrita (personagem1 < personagem2) para arestas nao direcionadas;
- Ausencia de nos coletivos (Refiners, ODDesigners, TheBoard) e auto-lacos;
- Aderencia 100% ao dicionario de personagens (data/processed/dicionario_personagens.csv);
- Espelhamento identico entre data/processed/interacoes_severance.txt e interacoes_severance.txt;
- Remocao de artefatos parciais obsoletos (interacoes_severance_ep01_ep02.txt).
"""

from pathlib import Path
import csv
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DICT_PATH = ROOT / "data" / "processed" / "dicionario_personagens.csv"
OUT_PROCESSED = ROOT / "data" / "processed" / "interacoes_severance.txt"
OUT_ROOT = ROOT / "interacoes_severance.txt"
OBSOLETE_EP12 = ROOT / "data" / "processed" / "interacoes_severance_ep01_ep02.txt"

VALID_SIGNALS = {"+", "-", "0"}
ID_REGEX = re.compile(r"^[A-Za-z0-9]+$")


# Cada entrada eh: (episodio, intervalo_hhmmss, descricao_narrativa, lista_de_registros)
# onde cada registro eh (personagem_a, personagem_b, sinal, ambiente)
SCENES = [
    # =========================================================================
    # S01E01 - Good News About Hell
    # =========================================================================
    (
        "S01E01",
        "00:00:26 - 00:04:51",
        "Entrevista inicial por interfone na SurveyRoom: MarkInnie tenta aplicar o questionario em HellyR, que reage em panico e hostilidade ao despertar sem memoria.",
        [("HellyR", "MarkInnie", "-", "SurveyRoom")],
    ),
    (
        "S01E01",
        "00:06:49 - 00:07:05",
        "Recepcao de chegada de MarkOutie no saguao da Lumon: recepcionista Florence libera acesso ao andar inferior.",
        [("Florence", "MarkOutie", "0", "LumonLobby")],
    ),
    (
        "S01E01",
        "00:08:31 - 00:08:44",
        "Controle de entrada matinal: guarda Judd cumprimenta MarkOutie na portaria da Lumon antes da troca de elevador.",
        [("Judd", "MarkOutie", "0", "LumonLobby")],
    ),
    (
        "S01E01",
        "00:11:16 - 00:12:48",
        "Inicio do expediente em MDR: Dylan e Mark conversam sobre o resfriado de Petey; Dylan e Irving trocam farpas sobre incentivos e regras.",
        [
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "IrvingInnie", "-", "MDR"),
        ],
    ),
    (
        "S01E01",
        "00:12:50 - 00:13:32",
        "Milchick chama Mark em particular e o acompanha ate o novo escritorio de Harmony Cobel.",
        [("MarkInnie", "SethMilchick", "0", "MDR")],
    ),
    (
        "S01E01",
        "00:13:47 - 00:16:28",
        "No escritorio de Cobel: Cobel comunica que Petey deixou a empresa e promove Mark a chefe de MDR na presenca de Milchick.",
        [
            ("HarmonyCobel", "MarkInnie", "0", "CobelOffice"),
            ("MarkInnie", "SethMilchick", "0", "CobelOffice"),
            ("HarmonyCobel", "SethMilchick", "0", "CobelOffice"),
        ],
    ),
    (
        "S01E01",
        "00:16:43 - 00:18:19",
        "Cabine de observacao da SurveyRoom: Irving tenta consolar Mark pela partida abrupta de Petey; Milchick acompanha o protocolo antes da reabertura.",
        [
            ("IrvingInnie", "MarkInnie", "+", "SurveyRoom"),
            ("MarkInnie", "SethMilchick", "0", "SurveyRoom"),
            ("IrvingInnie", "SethMilchick", "0", "SurveyRoom"),
        ],
    ),
    (
        "S01E01",
        "00:18:26 - 00:20:52",
        "Segunda tentativa de orientacao falha: Helly bate na porta exigindo sair enquanto Mark, Irving, Milchick e Cobel observam e intervem pelo vidro.",
        [
            ("HellyR", "MarkInnie", "-", "SurveyRoom"),
            ("HellyR", "SethMilchick", "-", "SurveyRoom"),
            ("HellyR", "IrvingInnie", "0", "SurveyRoom"),
            ("HarmonyCobel", "HellyR", "-", "SurveyRoom"),
            ("HarmonyCobel", "MarkInnie", "0", "SurveyRoom"),
        ],
    ),
    (
        "S01E01",
        "00:21:08 - 00:25:53",
        "Mark entra na SurveyRoom e libera Helly; Helly arremessa a caixa de som contra a cabeca de Mark e tenta fugir ate a porta da escada pelos corredores.",
        [("HellyR", "MarkInnie", "-", "LumonCorridors")],
    ),
    (
        "S01E01",
        "00:27:21 - 00:28:22",
        "Cobel confronta Helly na SurveyRoom apos a agressao com equipamento de escritorio enquanto Mark acompanha tenso.",
        [
            ("HarmonyCobel", "HellyR", "-", "SurveyRoom"),
            ("HarmonyCobel", "MarkInnie", "0", "SurveyRoom"),
        ],
    ),
    (
        "S01E01",
        "00:28:50 - 00:29:51",
        "Apos a orientacao, Cobel chama Mark a sós no escritorio e pressiona por produtividade no setor sob o legado de Petey.",
        [("HarmonyCobel", "MarkInnie", "0", "CobelOffice")],
    ),
    (
        "S01E01",
        "00:30:16 - 00:31:54",
        "Flashback pre-cirurgico na PrepRoom: Milchick dirige Helena Eagan na gravacao do termo formal de consentimento para severacao.",
        [("HelenaEagan", "SethMilchick", "+", "PrepRoom")],
    ),
    (
        "S01E01",
        "00:32:16 - 00:33:13",
        "Fim do primeiro dia: Helly e Mark caminham de volta aos elevadores; Irving os cumprimenta no corredor.",
        [
            ("HellyR", "MarkInnie", "0", "LumonCorridors"),
            ("IrvingInnie", "MarkInnie", "0", "LumonCorridors"),
        ],
    ),
    (
        "S01E01",
        "00:33:52 - 00:33:53",
        "Saida noturna pelo saguao da Lumon: despedida rotineira entre Judd e MarkOutie.",
        [("Judd", "MarkOutie", "0", "LumonLobby")],
    ),
    (
        "S01E01",
        "00:35:20 - 00:35:29",
        "Estacionamento da Lumon: MarkOutie quase atropela Helena Eagan no gelo; troca breve de irritacao sem se reconhecerem do piso inferior.",
        [("HelenaEagan", "MarkOutie", "-", "LumonExterior")],
    ),
    (
        "S01E01",
        "00:36:52 - 00:36:52",
        "Calcada externa das casas: MarkOutie reclama gentilmente com MrsSelvig sobre a invasao das lixeiras em sua vaga.",
        [("MarkOutie", "MrsSelvig", "0", "OutieStreet")],
    ),
    (
        "S01E01",
        "00:37:25 - 00:38:34",
        "Varanda e entrada da casa de Ricken: Devon lembra Mark do 'dinnerless dinner' e acolhe o irmao no aniversario da morte de Gemma.",
        [("DevonHale", "MarkOutie", "+", "RickenHouse")],
    ),
    (
        "S01E01",
        "00:38:45 - 00:44:55",
        "Jantar sem comida na RickenHouse: convidados questionam Mark sobre a etica da severacao; Patton provoca Mark, Danise e Rebeck debatem e Devon repreende Ricken por expor Mark.",
        [
            ("MarkOutie", "RickenHale", "+", "RickenHouse"),
            ("MarkOutie", "Patton", "-", "RickenHouse"),
            ("Danise", "MarkOutie", "0", "RickenHouse"),
            ("MarkOutie", "Rebeck", "0", "RickenHouse"),
            ("DevonHale", "RickenHale", "-", "RickenHouse"),
            ("Patton", "RickenHale", "+", "RickenHouse"),
            ("Danise", "RickenHale", "+", "RickenHouse"),
            ("Danise", "Patton", "+", "RickenHouse"),
            ("Danise", "Rebeck", "0", "RickenHouse"),
            ("DevonHale", "Patton", "0", "RickenHouse"),
        ],
    ),
    (
        "S01E01",
        "00:45:10 - 00:48:39",
        "Encerramento da visita em RickenHouse: Ricken presenteia Mark com lencois feitos a mao; Devon e Mark conversam com intimidade sobre terapia e luto.",
        [
            ("MarkOutie", "RickenHale", "0", "RickenHouse"),
            ("DevonHale", "MarkOutie", "+", "RickenHouse"),
        ],
    ),
    (
        "S01E01",
        "00:49:32 - 00:50:12",
        "MrsSelvig liga para MarkOutie enquanto ele esta no diner; Mark encerra a chamada abruptamente.",
        [("MarkOutie", "MrsSelvig", "0", "PhoneCall")],
    ),
    (
        "S01E01",
        "00:49:32 - 00:53:12",
        "PipsDiner: Petey aborda MarkOutie, afirma ser seu melhor amigo de trabalho, revela estar reintegrado e entrega um cartao com alerta sobre Graner.",
        [("MarkOutie", "PeterKilmer", "+", "PipsDiner")],
    ),
    (
        "S01E01",
        "00:54:34 - 00:55:16",
        "Chegada em casa tarde da noite: MrsSelvig espera MarkOutie com biscoitos de camomila e o elogia ('You're good people').",
        [("MarkOutie", "MrsSelvig", "+", "MarkHouse")],
    ),

    # =========================================================================
    # S01E02 - Half Loop
    # =========================================================================
    (
        "S01E02",
        "00:00:30 - 00:02:55",
        "Flashback pre-cirurgico na PrepRoom: Milchick conversa amigavelmente com Helena Eagan antes e durante o implante realizado pelo DrLawrence.",
        [
            ("HelenaEagan", "SethMilchick", "+", "PrepRoom"),
            ("DrLawrence", "HelenaEagan", "0", "PrepRoom"),
            ("DrLawrence", "SethMilchick", "0", "PrepRoom"),
        ],
    ),
    (
        "S01E02",
        "00:03:40 - 00:04:52",
        "Escadaria de transicao (Stairwell): Milchick instrui Helena Eagan nas repetidas saidas em que Helly R. tenta escapar e retorna como Helena.",
        [("HelenaEagan", "SethMilchick", "0", "Stairwell")],
    ),
    (
        "S01E02",
        "00:05:24 - 00:05:24",
        "Encontro breve no elevador da Lumon onde Milchick sauda o encerramento do turno de MarkInnie.",
        [("MarkInnie", "SethMilchick", "+", "ElevatorLumon")],
    ),
    (
        "S01E02",
        "00:08:42 - 00:13:07",
        "Primeiro turno completo de Helly em MDR: Mark inicia treinamento no arquivo Siena enquanto Dylan comenta incentivos e Irving reforca protocolos.",
        [
            ("HellyR", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "HellyR", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("IrvingInnie", "MarkInnie", "+", "MDR"),
            ("HellyR", "IrvingInnie", "0", "MDR"),
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E02",
        "00:13:19 - 00:20:14",
        "Melon Bar e foto de equipe em MDR (decomposto antigo no coletivo 'Refiners'): Milchick conduz boas-vindas a Helly, elogia Irving e o grupo posa reunido.",
        [
            ("HellyR", "SethMilchick", "0", "MDR"),
            ("IrvingInnie", "SethMilchick", "+", "MDR"),
            ("DylanInnie", "SethMilchick", "+", "MDR"),
            ("MarkInnie", "SethMilchick", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E02",
        "00:20:20 - 00:21:09",
        "Helly foge com bilhete de demissao para o elevador disparando o alarme dos detectores de codigo; Milchick e Mark a interceptam em panico.",
        [
            ("HellyR", "SethMilchick", "-", "ElevatorLumon"),
            ("HellyR", "MarkInnie", "-", "ElevatorLumon"),
        ],
    ),
    (
        "S01E02",
        "00:21:20 - 00:22:27",
        "Apos o alarme no elevador, Mark assume a culpa pelo descuido e Graner o escolta em clima hostil de disciplina.",
        [("DougGraner", "MarkInnie", "-", "ElevatorLumon")],
    ),
    (
        "S01E02",
        "00:23:46 - 00:24:14",
        "Encontro na entrada da casa de MarkOutie quando Alexa chega para o primeiro encontro e cruza com MrsSelvig.",
        [
            ("MarkOutie", "MrsSelvig", "+", "MarkHouse"),
            ("Alexa", "MrsSelvig", "+", "MarkHouse"),
            ("Alexa", "MarkOutie", "0", "MarkHouse"),
        ],
    ),
    (
        "S01E02",
        "00:24:30 - 00:26:28",
        "Primeiro encontro no restaurante em Kier: Alexa e MarkOutie conversam sobre trabalho na Lumon, luto e humor seco.",
        [("Alexa", "MarkOutie", "+", "Restaurant")],
    ),
    (
        "S01E02",
        "00:26:33 - 00:27:49",
        "Rua de Kier: MarkOutie discute agressivamente com dois ativistas do Whole Mind Collective que abordam transeuntes; Alexa reprova a reacao dele.",
        [
            ("MarkOutie", "WMCActivist1", "-", "OutieStreet"),
            ("MarkOutie", "WMCActivist2", "-", "OutieStreet"),
            ("Alexa", "WMCActivist1", "0", "OutieStreet"),
            ("Alexa", "MarkOutie", "-", "OutieStreet"),
            ("ManOnSidewalk", "WMCActivist1", "0", "OutieStreet"),
        ],
    ),
    (
        "S01E02",
        "00:28:21 - 00:30:19",
        "Mais tarde em MarkHouse, MarkOutie devolve a caneca a MrsSelvig, que lhe oferece sais de banho e narra historias do falecido marido.",
        [("MarkOutie", "MrsSelvig", "+", "MarkHouse")],
    ),
    (
        "S01E02",
        "00:32:28 - 00:32:54",
        "Telefonema matinal: MarkOutie liga para SethMilchick fingindo indisposicao estomacal para faltar ao turno e investigar Petey.",
        [("MarkOutie", "SethMilchick", "0", "PhoneCall")],
    ),
    (
        "S01E02",
        "00:33:07 - 00:33:48",
        "MDR sem Mark: Irving, Dylan e Helly especulam sobre a ausencia repentina de Mark e o destino de Petey.",
        [
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
            ("DylanInnie", "HellyR", "0", "MDR"),
            ("HellyR", "IrvingInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E02",
        "00:33:55 - 00:34:02",
        "No escritorio de Cobel: Milchick reporta o atestado medico de Mark enquanto Graner suspeita do timing apos o incidente no elevador.",
        [
            ("HarmonyCobel", "SethMilchick", "0", "CobelOffice"),
            ("DougGraner", "SethMilchick", "0", "CobelOffice"),
            ("DougGraner", "HarmonyCobel", "0", "CobelOffice"),
        ],
    ),
    (
        "S01E02",
        "00:34:44 - 00:35:05",
        "Dylan explica a Helly o funcionamento das metas e o recorde inicial de Mark ('freshman fluke').",
        [("DylanInnie", "HellyR", "0", "MDR")],
    ),
    (
        "S01E02",
        "00:36:05 - 00:37:35",
        "Irving tem alucinacao com tinta negra e cochila; Milchick o repreende publicamente, desconta tempo e agenda sessao de Wellness.",
        [
            ("IrvingInnie", "SethMilchick", "-", "MDR"),
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
            ("DylanInnie", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E02",
        "00:37:59 - 00:39:11",
        "Helly e Dylan conversam no escritorio; Dylan compartilha teoria fantastica sobre o mar e enguias para aliviar o tedio.",
        [("DylanInnie", "HellyR", "+", "MDR")],
    ),
    (
        "S01E02",
        "00:39:18 - 00:42:19",
        "Porao da casa de MarkOutie: Petey revela o mapa da planta e descreve a Break Room (fita pre-gravada de Milchick/Mark excluida da rede ao vivo).",
        [("MarkOutie", "PeterKilmer", "+", "MarkHouse")],
    ),
    (
        "S01E02",
        "00:42:53 - 00:44:06",
        "Sala de espera do Wellness: Burt e Irving iniciam amizade instantanea admirando os quadros; MsCasey chama Irving.",
        [
            ("BurtGoodman", "IrvingInnie", "+", "WellnessLobby"),
            ("IrvingInnie", "MsCasey", "0", "WellnessLobby"),
        ],
    ),
    (
        "S01E02",
        "00:44:45 - 00:47:35",
        "Sessao na WellnessRoom: MsCasey le fatos sobre o Outie de Irving e aplica punicao severa de perda de pontos quando Irving reage com emocao.",
        [("IrvingInnie", "MsCasey", "-", "WellnessRoom")],
    ),
    (
        "S01E02",
        "00:47:57 - 00:49:36",
        "Em MDR, Helly finalmente sente o medo diante dos numeros e completa seu primeiro agrupamento apoiada por Dylan e Irving.",
        [
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("DylanInnie", "IrvingInnie", "+", "MDR"),
            ("HellyR", "IrvingInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E02",
        "00:49:56 - 00:52:09",
        "Casa de Mark: MarkOutie acomoda Petey no sofa/porao; Petey sofre colapso psicotico no chuveiro devido a doenca de reintegracao.",
        [("MarkOutie", "PeterKilmer", "+", "MarkHouse")],
    ),

    # =========================================================================
    # S01E03 - In Perpetuity
    # =========================================================================
    (
        "S01E03",
        "00:00:17 - 00:07:13",
        "Porao de MarkHouse: dialogo longo entre MarkOutie e Petey sobre a perda de controle da memoria, Cobel, o mapa e a filha June.",
        [("MarkOutie", "PeterKilmer", "+", "MarkHouse")],
    ),
    (
        "S01E03",
        "00:09:20 - 00:10:42",
        "Antes de sair para trabalhar, MarkOutie oferece abrigo e comida a Petey, que observa que Mark carrega seu luto inclusive la embaixo.",
        [("MarkOutie", "PeterKilmer", "+", "MarkHouse")],
    ),
    (
        "S01E03",
        "00:11:04 - 00:11:20",
        "Na porta de entrada de MarkHouse, MrsSelvig entrega mais biscoitos a MarkOutie sondando seus movimentos.",
        [("MarkOutie", "MrsSelvig", "+", "MarkHouse")],
    ),
    (
        "S01E03",
        "00:11:55 - 00:11:55",
        "Cumprimento rapido de entrada na LumonLobby entre guarda Judd e MarkOutie.",
        [("Judd", "MarkOutie", "0", "LumonLobby")],
    ),
    (
        "S01E03",
        "00:12:38 - 00:15:01",
        "Anuncio matinal em MDR: Mark comunica formalmente a recusa da demissao de Helly; grupo interage e Milchick passa comentando a falta de Mark.",
        [
            ("HellyR", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "HellyR", "0", "MDR"),
            ("HellyR", "IrvingInnie", "0", "MDR"),
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
            ("MarkInnie", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E03",
        "00:15:22 - 00:16:27",
        "Frente da MarkHouse: Ricken e Devon deixam secretamente o manuscrito de The You You Are na varanda de Mark.",
        [("DevonHale", "RickenHale", "+", "MarkHouse")],
    ),
    (
        "S01E03",
        "00:19:22 - 00:20:02",
        "Ligacao de servico: Milchick liga para Harmony Cobel enquanto ela invade secretamente a casa de Mark para discutir Helly e os avisos do dia.",
        [("HarmonyCobel", "SethMilchick", "0", "PhoneCall")],
    ),
    (
        "S01E03",
        "00:21:09 - 00:22:14",
        "Banheiro/corredor de MDR: Mark bate na porta para conter Helly, que afirma categoricamente nao querer trabalhar ali com ele.",
        [("HellyR", "MarkInnie", "-", "LumonCorridors")],
    ),
    (
        "S01E03",
        "00:22:24 - 00:23:31",
        "MDR: Irving sugere passeio a Perpetuity Wing para converter Helly; Mark reluta antes de ceder.",
        [
            ("HellyR", "IrvingInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E03",
        "00:23:41 - 00:23:51",
        "CobelOffice: Cobel e Milchick analisam o exemplar roubado do livro de Ricken deixado na porta de Mark.",
        [("HarmonyCobel", "SethMilchick", "0", "CobelOffice")],
    ),
    (
        "S01E03",
        "00:23:57 - 00:26:03",
        "Mark pede permissao para visitar a Perpetuity Wing; Cobel o testa com rispidez invocando a memoria de Petey na presenca de Milchick.",
        [
            ("HarmonyCobel", "MarkInnie", "-", "CobelOffice"),
            ("MarkInnie", "SethMilchick", "0", "CobelOffice"),
        ],
    ),
    (
        "S01E03",
        "00:26:09 - 00:28:44",
        "Antes do tour em MDR: Dylan e Irving discutem Muscle Dance / deltoides; Irving ensina poema dos CEOs para Helly.",
        [
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "HellyR", "0", "MDR"),
            ("HellyR", "IrvingInnie", "+", "MDR"),
            ("HellyR", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E03",
        "00:29:02 - 00:30:07",
        "Corredores da Lumon: MDR encontra Burt e Felicia de O&D; cordialidade entre Burt e Irving contrasta com hostilidade velada de Dylan.",
        [
            ("BurtGoodman", "MarkInnie", "0", "LumonCorridors"),
            ("BurtGoodman", "IrvingInnie", "+", "LumonCorridors"),
            ("Felicia", "IrvingInnie", "0", "LumonCorridors"),
            ("Felicia", "MarkInnie", "0", "LumonCorridors"),
            ("DylanInnie", "Felicia", "-", "LumonCorridors"),
            ("BurtGoodman", "DylanInnie", "-", "LumonCorridors"),
            ("DylanInnie", "MarkInnie", "0", "LumonCorridors"),
            ("IrvingInnie", "MarkInnie", "0", "LumonCorridors"),
        ],
    ),
    (
        "S01E03",
        "00:30:16 - 00:32:26",
        "CobelOffice: Natalie cobra resultados de Harmony Cobel em nome do The Board sobre a fuga e reintegracao de Petey; Cobel discorda com tensao.",
        [("HarmonyCobel", "Natalie", "-", "CobelOffice")],
    ),
    (
        "S01E03",
        "00:32:34 - 00:40:44",
        "Perpetuity Wing: tour guiado por Irving; Helly ironiza o culto aos Eagan; Irving repreende Dylan pelos rumores do golpe de O&D.",
        [
            ("HellyR", "IrvingInnie", "+", "PerpetuityWing"),
            ("DylanInnie", "HellyR", "0", "PerpetuityWing"),
            ("HellyR", "MarkInnie", "0", "PerpetuityWing"),
            ("DylanInnie", "IrvingInnie", "-", "PerpetuityWing"),
            ("IrvingInnie", "MarkInnie", "0", "PerpetuityWing"),
            ("DylanInnie", "MarkInnie", "+", "PerpetuityWing"),
        ],
    ),
    (
        "S01E03",
        "00:41:01 - 00:41:15",
        "Na casa replica da Perpetuity Wing, Mark confessa a Dylan que nao pediu a promocao de chefe antes de perceber o sumico de Helly.",
        [("DylanInnie", "MarkInnie", "0", "PerpetuityWing")],
    ),
    (
        "S01E03",
        "00:41:47 - 00:42:57",
        "Fuga frustrada de Helly nos corredores: ela estilhaça o vidro da escada com extintor, fere o braco e e levada por Graner diante de Mark e Milchick.",
        [
            ("MarkInnie", "SethMilchick", "-", "LumonCorridors"),
            ("HellyR", "MarkInnie", "-", "LumonCorridors"),
            ("DougGraner", "HellyR", "-", "LumonCorridors"),
            ("DougGraner", "MarkInnie", "0", "LumonCorridors"),
        ],
    ),
    (
        "S01E03",
        "00:44:14 - 00:47:30",
        "BreakRoom: Milchick submete Helly a leitura repetida da declaracao de contricao ate atingir coerencia emocional artificial.",
        [("HellyR", "SethMilchick", "-", "BreakRoom")],
    ),
    (
        "S01E03",
        "00:47:32 - 00:47:44",
        "Encerramento do expediente em MDR: Dylan ajuda Mark recolhendo livros e materiais antes da subida.",
        [("DylanInnie", "MarkInnie", "+", "MDR")],
    ),
    (
        "S01E03",
        "00:50:02 - 00:50:27",
        "OutieStore: Petey em surto de reintegracao aborda a caixa pedindo fichas para comer antes de cair em parada cardiaca (Mark apenas assiste oculto).",
        [("CheckoutGirl", "PeterKilmer", "-", "OutieStore")],
    ),

    # =========================================================================
    # S01E04 - The You You Are
    # =========================================================================
    (
        "S01E04",
        "00:00:51 - 00:03:38",
        "BreakRoom no dia seguinte: Milchick prolonga o castigo psicologico de Helly R. por mais de mil repeticoes ate quebrar sua resistencia vocal.",
        [("HellyR", "SethMilchick", "-", "BreakRoom")],
    ),
    (
        "S01E04",
        "00:06:35 - 00:08:23",
        "Burt visita MDR para entregar manuais novos e convidar Irving; Dylan confronta Burt abertamente enquanto Mark observa cauteloso.",
        [
            ("BurtGoodman", "IrvingInnie", "+", "MDR"),
            ("BurtGoodman", "DylanInnie", "-", "MDR"),
            ("BurtGoodman", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "IrvingInnie", "-", "MDR"),
        ],
    ),
    (
        "S01E04",
        "00:08:32 - 00:10:39",
        "Pos-Break Room em MDR: Helly volta exausta; Dylan ensina o truque de pensar em outra coisa na sessao; equipe diverge sobre O&D; Mark tenta acalmar Helly.",
        [
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("HellyR", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E04",
        "00:10:54 - 00:13:17",
        "Irving visita o departamento de O&D: conversa gentil com Felicia e momento de intimidade afetiva e toque de maos com Burt.",
        [
            ("BurtGoodman", "IrvingInnie", "+", "OandD"),
            ("Felicia", "IrvingInnie", "+", "OandD"),
            ("BurtGoodman", "Felicia", "+", "OandD"),
        ],
    ),
    (
        "S01E04",
        "00:13:38 - 00:13:52",
        "MDR: Mark elogia o retorno de Helly aos numeros, enquanto ela oculta a guilhotina de papel como ameaca futura.",
        [("HellyR", "MarkInnie", "0", "MDR")],
    ),
    (
        "S01E04",
        "00:15:26 - 00:17:41",
        "Helly descobre o mapa de Petey atras do retrato de grupo e confronta Mark; Mark tritura o mapa para evitar retaliação.",
        [
            ("HellyR", "MarkInnie", "-", "MDR"),
            ("DylanInnie", "HellyR", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E04",
        "00:17:50 - 00:19:17",
        "Dylan acha o livro de Ricken escondido no carrinho; Mark finge concordar com Irving em reportar o livro para protegee-lo.",
        [
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E04",
        "00:19:25 - 00:20:11",
        "Crise no corredor/MDR: Helly pega o cortador de papel e ameaca cortar os dedos diante de Cobel, Milchick e Mark ate obter uma camera de video.",
        [
            ("HarmonyCobel", "HellyR", "-", "MDR"),
            ("HellyR", "SethMilchick", "-", "MDR"),
            ("HellyR", "MarkInnie", "-", "MDR"),
            ("HarmonyCobel", "SethMilchick", "0", "MDR"),
            ("HarmonyCobel", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E04",
        "00:23:17 - 00:23:54",
        "Telefonema entre MarkOutie e Devon sobre o retiro de parto rusticamente escolhido por Ricken.",
        [("DevonHale", "MarkOutie", "+", "PhoneCall")],
    ),
    (
        "S01E04",
        "00:24:56 - 00:25:30",
        "Fora da igreja/estacionamento, Graner informa Harmony Cobel (ainda fora de horario, em sua funcao real Lumon) sobre o funeral e a necessidade de recuperar o chip de Petey.",
        [("DougGraner", "HarmonyCobel", "0", "OutieStreet")],
    ),
    (
        "S01E04",
        "00:26:51 - 00:27:32",
        "Igreja antes da cerimonia de Petey: MrsSelvig acompanha MarkOutie fingindo ter sido cliente regular de Petey em sua loja.",
        [("MarkOutie", "MrsSelvig", "+", "Church")],
    ),
    (
        "S01E04",
        "00:27:46 - 00:27:50",
        "Recepcao do funeral: MarkOutie pede uisque ao barman para suportar o clima.",
        [("Bartender", "MarkOutie", "0", "Church")],
    ),
    (
        "S01E04",
        "00:28:26 - 00:28:41",
        "MrsSelvig aborda discretamente June Kilmer durante a recepcao fingindo pesar.",
        [("JuneKilmer", "MrsSelvig", "0", "Church")],
    ),
    (
        "S01E04",
        "00:28:56 - 00:30:41",
        "Nina e June confrontam MarkOutie com frieza ao saber que ele trabalha com severacao na Lumon; Mark permanece desconfortavel.",
        [
            ("MarkOutie", "NinaKilmer", "-", "Church"),
            ("JuneKilmer", "MarkOutie", "0", "Church"),
            ("JuneKilmer", "NinaKilmer", "0", "Church"),
        ],
    ),
    (
        "S01E04",
        "00:33:53 - 00:34:28",
        "MarkOutie deixa a igreja transtornado apos o video; MrsSelvig o acompanha e consola como 'funeral buddy' enquanto extrai o chip nos bastidores.",
        [("MarkOutie", "MrsSelvig", "+", "Church")],
    ),
    (
        "S01E04",
        "00:37:27 - 00:38:08",
        "CobelOffice: Cobel entrega a Milchick o chip extraido do cadaver de Petey e ordena a MsCasey uma sessao especial de Wellness para Mark.",
        [
            ("HarmonyCobel", "SethMilchick", "0", "CobelOffice"),
            ("HarmonyCobel", "MsCasey", "0", "CobelOffice"),
            ("MsCasey", "SethMilchick", "0", "CobelOffice"),
        ],
    ),
    (
        "S01E04",
        "00:38:26 - 00:41:10",
        "WellnessLobby: Burt e Irving declamam trechos de Kier e estreitam lacos; Mark chega escondendo o livro e passa por eles.",
        [
            ("BurtGoodman", "IrvingInnie", "+", "WellnessLobby"),
            ("BurtGoodman", "MarkInnie", "0", "WellnessLobby"),
            ("IrvingInnie", "MarkInnie", "0", "WellnessLobby"),
        ],
    ),
    (
        "S01E04",
        "00:41:30 - 00:41:45",
        "Corredor de entrada da WellnessRoom: MsCasey chama Mark enquanto cruza brevemente com Helly e Dylan.",
        [
            ("HellyR", "MsCasey", "0", "WellnessLobby"),
            ("DylanInnie", "MsCasey", "0", "WellnessLobby"),
        ],
    ),
    (
        "S01E04",
        "00:42:48 - 00:43:07",
        "Sessao Wellness: MsCasey conduz exercicio de escultura em argila; Mark esculpe a arvore onde Gemma morreu sem saber quem MsCasey e.",
        [("MarkInnie", "MsCasey", "+", "WellnessRoom")],
    ),
    (
        "S01E04",
        "00:45:12 - 00:45:20",
        "Fim do turno em MDR: Mark cumprimenta Helly amavelmente sem suspeitar de sua tentativa iminente de suicidio no elevador.",
        [("HellyR", "MarkInnie", "0", "MDR")],
    ),

    # =========================================================================
    # S01E05 - The Grim Barbarity of Optics and Design
    # =========================================================================
    (
        "S01E05",
        "00:00:51 - 00:01:01",
        "Saida de turno em MDR: Dylan permanece na mesa enquanto Mark segue para o elevador.",
        [("DylanInnie", "MarkInnie", "0", "MDR")],
    ),
    (
        "S01E05",
        "00:01:29 - 00:02:17",
        "Emergencia no elevador: Mark encontra Helly enforcada na cabine e aciona Graner em desespero para reanima-la.",
        [("DougGraner", "MarkInnie", "0", "ElevatorLumon")],
    ),
    (
        "S01E05",
        "00:02:35 - 00:02:37",
        "Portaria LumonLobby: guarda Judd deseja boa noite a MarkOutie ao sair com dores fisicas pos-enforcamento.",
        [("Judd", "MarkOutie", "0", "LumonLobby")],
    ),
    (
        "S01E05",
        "00:04:41 - 00:05:35",
        "CobelOffice: Cobel informa MarkInnie que Helly sobreviveu e retornara em dias, culpando-o pelo incidente.",
        [("HarmonyCobel", "MarkInnie", "-", "CobelOffice")],
    ),
    (
        "S01E05",
        "00:07:44 - 00:08:25",
        "CobelOffice: Graner confirma acoplamento sinaptico total no chip de Petey (prova incontestavel de reintegracao) antes de avisar o Board.",
        [("DougGraner", "HarmonyCobel", "0", "CobelOffice")],
    ),
    (
        "S01E05",
        "00:09:37 - 00:10:29",
        "Chegada a BirthingCabin: MarkOutie e Alexa conversam com carinho sobre o andamento do trabalho de parto de Devon.",
        [("Alexa", "MarkOutie", "+", "BirthingCabin")],
    ),
    (
        "S01E05",
        "00:10:39 - 00:12:59",
        "BirthingCabin: Ricken chora temendo repetir os erros do pai; Devon o consola; MarkOutie participa dos rituais excentricos da cabana.",
        [
            ("DevonHale", "RickenHale", "+", "BirthingCabin"),
            ("MarkOutie", "RickenHale", "0", "BirthingCabin"),
            ("DevonHale", "MarkOutie", "+", "BirthingCabin"),
        ],
    ),
    (
        "S01E05",
        "00:13:13 - 00:14:42",
        "Devon invade a cabana vizinha em busca de cafe e trava conversa calorosa com a rica gestante Gabby Arteta (em modo severado).",
        [("DevonHale", "GabbyArteta", "+", "BirthingCabin")],
    ),
    (
        "S01E05",
        "00:15:11 - 00:15:25",
        "MarkOutie critica rispidamente Ricken por propor homenagear Gemma no nome do bebe e por mencionar hospitais.",
        [("MarkOutie", "RickenHale", "-", "BirthingCabin")],
    ),
    (
        "S01E05",
        "00:15:58 - 00:17:17",
        "No quintal da cabana, Devon confidencia o encontro com Gabby e Mark revela suspeitas crescentes sobre a Lumon.",
        [("DevonHale", "MarkOutie", "+", "BirthingCabin")],
    ),
    (
        "S01E05",
        "00:17:23 - 00:18:33",
        "Nascimento de Eleanor na BirthingCabin sob assistencia de Alexa, unindo Devon, Ricken e Mark.",
        [
            ("Alexa", "DevonHale", "+", "BirthingCabin"),
            ("Alexa", "MarkOutie", "+", "BirthingCabin"),
            ("Alexa", "RickenHale", "+", "BirthingCabin"),
            ("DevonHale", "RickenHale", "+", "BirthingCabin"),
        ],
    ),
    (
        "S01E05",
        "00:18:36 - 00:18:52",
        "Milchick prepara MarkInnie com 'olhos gentis' antes do retorno de Helly do hospital.",
        [("MarkInnie", "SethMilchick", "0", "MDR")],
    ),
    (
        "S01E05",
        "00:19:39 - 00:20:54",
        "Retorno de Helly a MDR: Mark a acolhe calmamente; Dylan e Irving debatem como apoia-la.",
        [
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E05",
        "00:21:11 - 00:21:34",
        "MsCasey chega a MDR enviada por Cobel para observar Helly de perto; Mark e Dylan estranham.",
        [
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("MarkInnie", "MsCasey", "0", "MDR"),
            ("DylanInnie", "MsCasey", "0", "MDR"),
        ],
    ),
    (
        "S01E05",
        "00:22:03 - 00:22:19",
        "Helly e MsCasey tem contato tenso na mesa de MDR quando MsCasey oferece um abraco e Helly recusa friamente.",
        [("HellyR", "MsCasey", "-", "MDR")],
    ),
    (
        "S01E05",
        "00:23:15 - 00:23:40",
        "Irving decide visitar O&D novamente; Mark aceita reconstruir o mapa de Petey por seguranca.",
        [("IrvingInnie", "MarkInnie", "+", "MDR")],
    ),
    (
        "S01E05",
        "00:24:12 - 00:25:20",
        "Milchick encontra Irving chocando-se com a pintura violenta 266 recem-impressa; Dylan inflama desconfianca contra O&D.",
        [
            ("IrvingInnie", "SethMilchick", "-", "MDR"),
            ("DylanInnie", "IrvingInnie", "-", "MDR"),
            ("DylanInnie", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E05",
        "00:25:39 - 00:26:47",
        "CobelOffice: Milchick confirma ter disparado propositalmente a impressao 266; Cobel admite testar se Mark e MsCasey se reconhecem.",
        [("HarmonyCobel", "SethMilchick", "0", "CobelOffice")],
    ),
    (
        "S01E05",
        "00:27:37 - 00:28:58",
        "MsCasey tenta acompanhar Helly no corredor, mas Mark assume o passeio enganando a vigilancia; Dylan o alerta.",
        [
            ("HellyR", "MsCasey", "0", "MDR"),
            ("MarkInnie", "MsCasey", "0", "MDR"),
            ("DylanInnie", "MsCasey", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("HellyR", "MarkInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E05",
        "00:29:31 - 00:31:08",
        "Corredores da Lumon: Mark mostra o mapa redesenhado a Helly revelando desejo de alianca; MsCasey e Irving se cruzam procurando os dois.",
        [
            ("HellyR", "MarkInnie", "+", "LumonCorridors"),
            ("IrvingInnie", "MarkInnie", "0", "LumonCorridors"),
            ("IrvingInnie", "MsCasey", "0", "LumonCorridors"),
            ("MarkInnie", "MsCasey", "0", "LumonCorridors"),
        ],
    ),
    (
        "S01E05",
        "00:31:26 - 00:31:35",
        "ConferenceRoom vazia: reencontro afetuoso inicial entre Burt e Irving.",
        [("BurtGoodman", "IrvingInnie", "+", "ConferenceRoom")],
    ),
    (
        "S01E05",
        "00:31:51 - 00:35:32",
        "Dylan tranca Burt na ConferenceRoom acusando-o de assassinato e mentira; Burt explica a lenda das bolsas marsupiais e Dylan contesta o romance de Irving.",
        [
            ("BurtGoodman", "DylanInnie", "-", "ConferenceRoom"),
            ("BurtGoodman", "IrvingInnie", "-", "ConferenceRoom"),
            ("DylanInnie", "IrvingInnie", "-", "ConferenceRoom"),
        ],
    ),
    (
        "S01E05",
        "00:32:24 - 00:33:01",
        "Nos corredores paralelos, Helly desabafa odio contra sua propria Outie para Mark.",
        [("HellyR", "MarkInnie", "0", "LumonCorridors")],
    ),
    (
        "S01E05",
        "00:36:33 - 00:36:47",
        "Mark e Helly encontram acidentalmente a sala secreta dos cabritos; o cuidador os expulsa aos gritos.",
        [
            ("GoatWrangler", "HellyR", "-", "GoatRoom"),
            ("GoatWrangler", "MarkInnie", "-", "GoatRoom"),
        ],
    ),
    (
        "S01E05",
        "00:36:55 - 00:37:55",
        "Corredor de O&D: Irving pede perdao pela desconfianca e libera Burt; Burt o convida ao deposito interno de O&D.",
        [("BurtGoodman", "IrvingInnie", "+", "LumonCorridors")],
    ),
    (
        "S01E05",
        "00:38:10 - 00:39:21",
        "Deposito de O&D: Burt mostra os dois quadros espelhados de conflito invertido (MDR vs O&D) abalando as certezas de Dylan e Irving.",
        [
            ("BurtGoodman", "IrvingInnie", "+", "OandD"),
            ("BurtGoodman", "DylanInnie", "-", "OandD"),
            ("DylanInnie", "IrvingInnie", "0", "OandD"),
        ],
    ),
    (
        "S01E05",
        "00:39:37 - 00:40:38",
        "Volta de Mark e Helly: Helly se oferece para ajudar no mapa; MsCasey os intercepta, confirma estarem seguros e promete silencio.",
        [
            ("HellyR", "MarkInnie", "+", "LumonCorridors"),
            ("HellyR", "MsCasey", "+", "LumonCorridors"),
            ("MarkInnie", "MsCasey", "+", "LumonCorridors"),
        ],
    ),
    (
        "S01E05",
        "00:40:59 - 00:41:27",
        "CobelOffice: Graner critica Cobel por soltar MDR nos corredores; ela rebate exigindo o nome de quem hackeou o chip de Petey.",
        [("DougGraner", "HarmonyCobel", "-", "CobelOffice")],
    ),
    (
        "S01E05",
        "00:41:41 - 00:41:53",
        "Salao principal de O&D: Burt apresenta oficialmente Irving e Dylan aos designers Felicia e Elizabeth como amigos.",
        [
            ("BurtGoodman", "IrvingInnie", "+", "OandD"),
            ("BurtGoodman", "DylanInnie", "+", "OandD"),
            ("BurtGoodman", "Felicia", "+", "OandD"),
            ("BurtGoodman", "Elizabeth", "+", "OandD"),
            ("Felicia", "IrvingInnie", "+", "OandD"),
            ("Elizabeth", "IrvingInnie", "+", "OandD"),
        ],
    ),

    # =========================================================================
    # S01E06 - Hide and Seek
    # =========================================================================
    (
        "S01E06",
        "00:00:52 - 00:01:04",
        "CobelOffice: Graner identifica a assinatura do console de reintegracao como pertencente a ex-cirurgia Reghabi.",
        [("DougGraner", "HarmonyCobel", "0", "CobelOffice")],
    ),
    (
        "S01E06",
        "00:04:54 - 00:06:45",
        "Sala botanica secreta de O&D: Burt e Irving compartilham confissao intima e quase se beijam antes de Irving recuar com receio.",
        [("BurtGoodman", "IrvingInnie", "+", "PlantRoom")],
    ),
    (
        "S01E06",
        "00:07:45 - 00:08:55",
        "Parque em Kier: Devon aborda alegremente Gabby e seu marido senador Angelo Arteta, chocando-se ao ver que Gabby nao se lembra dela do parto.",
        [
            ("DevonHale", "GabbyArteta", "0", "OutieStreet"),
            ("AngeloArteta", "DevonHale", "0", "OutieStreet"),
            ("AngeloArteta", "GabbyArteta", "0", "OutieStreet"),
        ],
    ),
    (
        "S01E06",
        "00:09:36 - 00:11:38",
        "Manha em MDR: equipe planeja voltar a O&D; Milchick e Cobel irrompem proibindo qualquer circulacao e exigindo fechamento da cota.",
        [
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "HellyR", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("MarkInnie", "SethMilchick", "-", "MDR"),
            ("HarmonyCobel", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E06",
        "00:11:44 - 00:12:48",
        "CobelOffice: Cobel perde a compostura com MarkInnie ('We serve Kier, you child!') pelo atraso na cota e desobediencia.",
        [("HarmonyCobel", "MarkInnie", "-", "CobelOffice")],
    ),
    (
        "S01E06",
        "00:13:12 - 00:15:15",
        "Mark lidera o grupo de MDR rumo a O&D ignorando a ordem de Cobel; Cobel ordena que Milchick os persiga pelas cameras.",
        [
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("IrvingInnie", "MarkInnie", "+", "MDR"),
            ("HarmonyCobel", "SethMilchick", "0", "CobelOffice"),
        ],
    ),
    (
        "S01E06",
        "00:15:50 - 00:18:46",
        "Assembleia interdepartamental em O&D: Mark defende a uniao contra a gerencia; Burt, Felicia, Elizabeth e todos de MDR selam alianca.",
        [
            ("BurtGoodman", "HellyR", "+", "OandD"),
            ("BurtGoodman", "MarkInnie", "+", "OandD"),
            ("Elizabeth", "MarkInnie", "+", "OandD"),
            ("Elizabeth", "IrvingInnie", "0", "OandD"),
            ("Felicia", "MarkInnie", "+", "OandD"),
            ("Felicia", "IrvingInnie", "+", "OandD"),
            ("BurtGoodman", "IrvingInnie", "+", "OandD"),
            ("DylanInnie", "MarkInnie", "+", "OandD"),
            ("BurtGoodman", "DylanInnie", "+", "OandD"),
        ],
    ),
    (
        "S01E06",
        "00:19:24 - 00:22:02",
        "Milchick surpreende MDR saindo de O&D; Mark assume toda a responsabilidade e é castigado por Cobel e Milchick na Break Room.",
        [
            ("MarkInnie", "SethMilchick", "-", "LumonCorridors"),
            ("HarmonyCobel", "MarkInnie", "-", "BreakRoom"),
        ],
    ),
    (
        "S01E06",
        "00:22:22 - 00:24:52",
        "Segundo encontro em Restaurant: MarkOutie e Alexa dialogam sobre a dor na mao (deixada pela Break Room) e sobre nao ter tido filhos com Gemma; garcom atende a mesa.",
        [
            ("Alexa", "MarkOutie", "+", "Restaurant"),
            ("Alexa", "Waiter", "0", "Restaurant"),
            ("MarkOutie", "Waiter", "0", "Restaurant"),
        ],
    ),
    (
        "S01E06",
        "00:25:40 - 00:26:52",
        "RickenHouse: MrsSelvig atua como consultora de lactacao conquistando ainda mais confianca de Devon e Ricken.",
        [
            ("MrsSelvig", "RickenHale", "+", "RickenHouse"),
            ("DevonHale", "MrsSelvig", "+", "RickenHouse"),
            ("DevonHale", "RickenHale", "+", "RickenHouse"),
        ],
    ),
    (
        "S01E06",
        "00:27:42 - 00:28:37",
        "OTC #1 em DylanHouse: Milchick desperta DylanInnie no armario pelo cartao ideografico; filho de Dylan entra inesperadamente; apos corte, DylanOutie conversa brevemente.",
        [
            ("DylanInnie", "SethMilchick", "-", "DylanHouse"),
            ("DylanInnie", "DylansSon", "+", "DylanHouse"),
            ("DylansSon", "SethMilchick", "0", "DylanHouse"),
            ("DylanOutie", "DylansSon", "+", "DylanHouse"),
            ("DylanOutie", "SethMilchick", "0", "DylanHouse"),
        ],
    ),
    (
        "S01E06",
        "00:28:48 - 00:30:04",
        "No caminho para o show, MarkOutie convence Alexa a acompanhar a apresentacao apos ver cartaz com nome de June.",
        [("Alexa", "MarkOutie", "+", "OutieStreet")],
    ),
    (
        "S01E06",
        "00:30:43 - 00:32:31",
        "PunkVenue: Mark e hostilizado por frequentador na plateia; conversa com June depois da musica 'Fuck you, Lumon' apresentando Alexa ate ser novamente hostilizado.",
        [
            ("GuyAtVenue", "MarkOutie", "-", "PunkVenue"),
            ("Alexa", "MarkOutie", "+", "PunkVenue"),
            ("JuneKilmer", "MarkOutie", "0", "PunkVenue"),
            ("Alexa", "JuneKilmer", "+", "PunkVenue"),
        ],
    ),
    (
        "S01E06",
        "00:33:07 - 00:33:59",
        "Proximidades da Ganz College: Graner informa Harmony Cobel da pista de Reghabi e estranha seu uniforme de enfermeira/Selvig.",
        [("DougGraner", "HarmonyCobel", "0", "OutieStreet")],
    ),
    (
        "S01E06",
        "00:35:16 - 00:36:06",
        "Celular de Petey toca: Dra. Reghabi atende MarkOutie de forma sigilosa e marca encontro imediato.",
        [("MarkOutie", "Reghabi", "0", "PhoneCall")],
    ),
    (
        "S01E06",
        "00:38:08 - 00:38:36",
        "GanzCollege: Reghabi confirma que MarkOutie esta sozinho e o conduz ao laboratorio clandestino.",
        [("MarkOutie", "Reghabi", "0", "GanzCollege")],
    ),

    # =========================================================================
    # S01E07 - Defiant Jazz
    # =========================================================================
    (
        "S01E07",
        "00:01:11 - 00:03:04",
        "GanzCollege: Reghabi explica o implante, defende sua tecnica de reintegracao e questiona o consentimento moral do Innie de Mark.",
        [("MarkOutie", "Reghabi", "0", "GanzCollege")],
    ),
    (
        "S01E07",
        "00:03:14 - 00:05:10",
        "Graner surpreende Mark e Reghabi na escadaria de Ganz College; Reghabi mata Graner a golpes, pega seu cartao de acesso e o entrega a MarkOutie.",
        [
            ("DougGraner", "MarkOutie", "-", "GanzCollege"),
            ("DougGraner", "Reghabi", "-", "GanzCollege"),
            ("MarkOutie", "Reghabi", "0", "GanzCollege"),
        ],
    ),
    (
        "S01E07",
        "00:08:09 - 00:09:27",
        "Manha tensa em MarkHouse: MarkOutie traumatizado tenta disfarcar o cheiro de sangue e lixeira; Alexa nota seu estado erratico.",
        [("Alexa", "MarkOutie", "-", "MarkHouse")],
    ),
    (
        "S01E07",
        "00:10:24 - 00:10:59",
        "Calcada das lixeiras em MarkHouse: MrsSelvig insinua observacao sobre MarkOutie convidando-o para cha de lavanda.",
        [("MarkOutie", "MrsSelvig", "0", "MarkHouse")],
    ),
    (
        "S01E07",
        "00:12:29 - 00:13:25",
        "OandD: Milchick recupera o cartao ideografico 7199-G com Burt e informa preparativos para a festa secreta do dia.",
        [("BurtGoodman", "SethMilchick", "0", "OandD")],
    ),
    (
        "S01E07",
        "00:13:30 - 00:14:55",
        "Corredor da Lumon: Dylan confronta Milchick exigindo respostas sobre o despertar em casa e o nome do proprio filho.",
        [("DylanInnie", "SethMilchick", "-", "LumonCorridors")],
    ),
    (
        "S01E07",
        "00:15:52 - 00:17:51",
        "Novas portas instaladas trancam MDR; Milchick escolta Mark ate a sala e oferece cafe; equipe pergunta pelo sumico e humor estranho de Dylan.",
        [
            ("MarkInnie", "SethMilchick", "0", "LumonCorridors"),
            ("HellyR", "MarkInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E07",
        "00:18:06 - 00:21:15",
        "RickenHouse: durante sessao pratica de amamentacao com Devon, MrsSelvig sonda se Mark acredita ver vislumbres de Gemma.",
        [("DevonHale", "MrsSelvig", "+", "RickenHouse")],
    ),
    (
        "S01E07",
        "00:21:31 - 00:22:07",
        "MDR trancada: Irving, Dylan e Mark discutem a instalacao de portas automaticas e punicoes a O&D.",
        [
            ("DylanInnie", "IrvingInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "0", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
        ],
    ),
    (
        "S01E07",
        "00:22:17 - 00:24:42",
        "Music Dance Experience (Defiant Jazz) em MDR para Helly aos 73%: Milchick tenta forcar animacao enquanto Helly e Mark tentam dialogar na danca.",
        [
            ("HellyR", "SethMilchick", "0", "MDR"),
            ("IrvingInnie", "SethMilchick", "-", "MDR"),
            ("MarkInnie", "SethMilchick", "0", "MDR"),
            ("HellyR", "MarkInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E07",
        "00:25:38 - 00:26:30",
        "Climax do MDE: em surto de raiva pela privacao da paternidade, Dylan ataca e morde Milchick brutalmente; Mark e Irving tentam apartar.",
        [
            ("DylanInnie", "SethMilchick", "-", "MDR"),
            ("DylanInnie", "MarkInnie", "0", "MDR"),
            ("IrvingInnie", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E07",
        "00:26:46 - 00:30:05",
        "Pos-ataque em MDR: Dylan revela a existencia do protocolo Overtime Contingency (OTC); Mark exibe o cartao de Graner e o quarteto decide invadir a Security Room.",
        [
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "IrvingInnie", "+", "MDR"),
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("HellyR", "IrvingInnie", "0", "MDR"),
            ("IrvingInnie", "MarkInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E07",
        "00:31:16 - 00:32:18",
        "Mark e Helly destravam o acesso nos corredores usando o cartao do falecido Graner rumo a sala de seguranca.",
        [("HellyR", "MarkInnie", "+", "LumonCorridors")],
    ),
    (
        "S01E07",
        "00:32:35 - 00:33:50",
        "Corredores: Natalie confronta Harmony Cobel; Cobel exige reuniao presencial com o The Board levando provas de reintegracao no Eagan Family Gala.",
        [("HarmonyCobel", "Natalie", "-", "LumonCorridors")],
    ),
    (
        "S01E07",
        "00:34:29 - 00:35:28",
        "SecurityRoom: Mark, Helly e Dylan decifram o painel do OTC e concluem que um membro precisara segurar duas alavancas a noite.",
        [
            ("DylanInnie", "HellyR", "+", "SecurityRoom"),
            ("DylanInnie", "MarkInnie", "+", "SecurityRoom"),
            ("HellyR", "MarkInnie", "+", "SecurityRoom"),
        ],
    ),
    (
        "S01E07",
        "00:35:33 - 00:39:54",
        "Despedida de aposentadoria de Burt em O&D (antigo no 'ODDesigners' removido por ser canto indistinto): Irving se revolta ('You smug motherfucker') com Milchick enquanto Burt acalma a despedida.",
        [
            ("BurtGoodman", "SethMilchick", "0", "OandD"),
            ("IrvingInnie", "SethMilchick", "-", "OandD"),
            ("BurtGoodman", "IrvingInnie", "+", "OandD"),
        ],
    ),
    (
        "S01E07",
        "00:42:15 - 00:42:29",
        "Apos a partida de Burt, Irving devastado encontra Mark em MDR e declara guerra: 'Let's burn this place to the ground'.",
        [("IrvingInnie", "MarkInnie", "+", "MDR")],
    ),
    (
        "S01E07",
        "00:43:42 - 00:45:50",
        "MarkHouse: Alexa retorna para buscar o celular; encontro termina em rompimento definitivo apos Mark rasgar a foto de Gemma.",
        [("Alexa", "MarkOutie", "-", "MarkHouse")],
    ),

    # =========================================================================
    # S01E08 - What's for Dinner?
    # =========================================================================
    (
        "S01E08",
        "00:05:54 - 00:06:15",
        "Ultimos minutos do trimestre em MDR: Dylan, Irving e Mark torcem ansiosamente para Helly atingir 100% da cota.",
        [
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("IrvingInnie", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "IrvingInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E08",
        "00:06:28 - 00:07:04",
        "SecurityRoom / monitoramento: Cobel e Milchick acompanham o progresso de Helly; Cobel manda agendar sessao final de Wellness para Mark.",
        [("HarmonyCobel", "SethMilchick", "0", "SecurityRoom")],
    ),
    (
        "S01E08",
        "00:07:52 - 00:09:36",
        "MDR bate 100% no arquivo Siena: celebracao intensa entre os quatro refinadores.",
        [
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("DylanInnie", "IrvingInnie", "+", "MDR"),
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("IrvingInnie", "MarkInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E08",
        "00:09:53 - 00:11:10",
        "CobelOffice: Harmony Cobel parabeniza Mark de modo inesperadamente caloroso e emocional pelo sucesso da cota.",
        [("HarmonyCobel", "MarkInnie", "+", "CobelOffice")],
    ),
    (
        "S01E08",
        "00:11:26 - 00:14:48",
        "WellnessRoom: despedida comovente entre MarkInnie e MsCasey ao descobrir que ela foi demitida ('retirada do andar'); Mark tenta reagir.",
        [("MarkInnie", "MsCasey", "+", "WellnessRoom")],
    ),
    (
        "S01E08",
        "00:15:27 - 00:15:43",
        "CobelOffice: apos observar o fracasso no reconhecimento entre Mark e MsCasey, Cobel manda Milchick envia-la ao Testing Floor.",
        [("HarmonyCobel", "SethMilchick", "0", "CobelOffice")],
    ),
    (
        "S01E08",
        "00:16:45 - 00:17:17",
        "Corredores ate elevador do Testing Floor: MsCasey pergunta ingenuamente a Milchick se sua Outie e feliz antes de descer.",
        [("MsCasey", "SethMilchick", "0", "LumonCorridors")],
    ),
    (
        "S01E08",
        "00:17:58 - 00:20:54",
        "Festa do Egg Bar em MDR: Mark lamenta a demissao de MsCasey; Milchick anuncia Waffle Party para Dylan; Helly e Dylan ajustam detalhes do plano noturno.",
        [
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("DylanInnie", "SethMilchick", "0", "MDR"),
            ("HellyR", "SethMilchick", "0", "MDR"),
            ("MarkInnie", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E08",
        "00:21:23 - 00:22:44",
        "CobelOffice: Natalie demite formalmente Harmony Cobel por ocultar o suicidio de Helly e espionar Devon (palavra unica 'Yes' de The Board excluida como no coletivo).",
        [("HarmonyCobel", "Natalie", "-", "CobelOffice")],
    ),
    (
        "S01E08",
        "00:24:18 - 00:26:13",
        "Momentos finais antes da Waffle Party em MDR: intimidade crescente entre Mark e Helly; Milchick chama os tres restantes para encerrar turno.",
        [
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("MarkInnie", "SethMilchick", "0", "MDR"),
            ("DylanInnie", "SethMilchick", "0", "MDR"),
            ("IrvingInnie", "SethMilchick", "0", "MDR"),
        ],
    ),
    (
        "S01E08",
        "00:27:34 - 00:30:00",
        "Pacto final em MDR: todos memorizam o plano do OTC; Mark le trechos inspiradores do livro de Ricken antes da subida.",
        [
            ("DylanInnie", "HellyR", "+", "MDR"),
            ("DylanInnie", "MarkInnie", "+", "MDR"),
            ("HellyR", "MarkInnie", "+", "MDR"),
            ("HellyR", "IrvingInnie", "+", "MDR"),
            ("IrvingInnie", "MarkInnie", "+", "MDR"),
        ],
    ),
    (
        "S01E08",
        "00:30:26 - 00:30:39",
        "Corredor de embarque: Helly beija Mark antes da subida no elevador rumo ao evento noturno.",
        [("HellyR", "MarkInnie", "+", "LumonCorridors")],
    ),
    (
        "S01E08",
        "00:31:11 - 00:32:35",
        "PerpetuityWing: Milchick conduz Dylan G. ate a cama da casa replica para iniciar sua Waffle Party solitaria.",
        [("DylanInnie", "SethMilchick", "0", "PerpetuityWing")],
    ),
    (
        "S01E08",
        "00:37:32 - 00:38:19",
        "MarkHouse: MarkOutie convida MrsSelvig para o sarau de Ricken logo apos ela ter destruido o altar de Kier em casa.",
        [("MarkOutie", "MrsSelvig", "+", "MarkHouse")],
    ),
    (
        "S01E08",
        "00:39:19 - 00:40:45",
        "RickenHouse: chegada de MarkOutie acolhido por Ricken e Devon; MrsSelvig tambem chega para vigiar os passos de Mark.",
        [
            ("MarkOutie", "RickenHale", "+", "RickenHouse"),
            ("DevonHale", "MarkOutie", "+", "RickenHouse"),
            ("DevonHale", "RickenHale", "+", "RickenHouse"),
            ("MarkOutie", "MrsSelvig", "0", "RickenHouse"),
            ("DevonHale", "MrsSelvig", "+", "RickenHouse"),
        ],
    ),
    (
        "S01E08",
        "00:41:19 - 00:44:37",
        "RickenHouse: MrsSelvig abraça MarkOutie e questiona intensamente seu plano de pedir demissao da Lumon segundos antes da ativacao do OTC por Dylan.",
        [("MarkOutie", "MrsSelvig", "+", "RickenHouse")],
    ),

    # =========================================================================
    # S01E09 - The We We Are (Full OTC Finale)
    # =========================================================================
    (
        "S01E09",
        "00:00:18 - 00:00:49",
        "OTC ativado em RickenHouse: MarkInnie desperta confuso em plena conversa com MrsSelvig sem reconhece-la como Cobel inicialmente e disfarca.",
        [("MarkInnie", "MrsSelvig", "0", "RickenHouse")],
    ),
    (
        "S01E09",
        "00:01:36 - 00:02:08",
        "OTC em EaganGala: HellyR acorda descobrindo ser Helena Eagan enquanto conversa com Natalie e Gabby Arteta sobre filhos e o futuro da severacao.",
        [
            ("GabbyArteta", "HellyR", "0", "EaganGala"),
            ("GabbyArteta", "Natalie", "+", "EaganGala"),
            ("HellyR", "Natalie", "0", "EaganGala"),
        ],
    ),
    (
        "S01E09",
        "00:04:34 - 00:05:25",
        "RickenHouse: MarkInnie busca urgentemente conversar em particular com Devon assim que descobre ser ela sua irma.",
        [("DevonHale", "MarkInnie", "0", "RickenHouse")],
    ),
    (
        "S01E09",
        "00:06:28 - 00:07:22",
        "RickenHouse: Patton, Danise e Rebeck cercam MarkInnie na recepcao atrasando sua conversa com Devon.",
        [
            ("Danise", "MarkInnie", "0", "RickenHouse"),
            ("MarkInnie", "Patton", "0", "RickenHouse"),
            ("Danise", "Patton", "0", "RickenHouse"),
            ("MarkInnie", "Rebeck", "0", "RickenHouse"),
        ],
    ),
    (
        "S01E09",
        "00:07:25 - 00:07:57",
        "MarkInnie aborda Devon no saguão da casa antes de Ricken chamar os convidados para o inicio da leitura.",
        [
            ("DevonHale", "MarkInnie", "0", "RickenHouse"),
            ("DevonHale", "RickenHale", "0", "RickenHouse"),
            ("MarkInnie", "RickenHale", "0", "RickenHouse"),
        ],
    ),
    (
        "S01E09",
        "00:08:31 - 00:10:02",
        "EaganGala: Senador Angelo Arteta elogia os discursos de propagandas e conversa com HellyR, Gabby e Natalie antes da palestra.",
        [
            ("GabbyArteta", "HellyR", "0", "EaganGala"),
            ("AngeloArteta", "HellyR", "0", "EaganGala"),
            ("AngeloArteta", "Natalie", "+", "EaganGala"),
            ("AngeloArteta", "GabbyArteta", "+", "EaganGala"),
            ("HellyR", "Natalie", "0", "EaganGala"),
        ],
    ),
    (
        "S01E09",
        "00:10:15 - 00:12:04",
        "Durante a leitura em RickenHouse, Rebeck divide o exemplar com MarkInnie e MrsSelvig pede para espiar; no Gala, Angelo e Gabby desejam boa sorte a HellyR.",
        [
            ("MarkInnie", "Rebeck", "0", "RickenHouse"),
            ("MarkInnie", "MrsSelvig", "0", "RickenHouse"),
            ("MrsSelvig", "Rebeck", "0", "RickenHouse"),
            ("AngeloArteta", "HellyR", "0", "EaganGala"),
            ("GabbyArteta", "HellyR", "0", "EaganGala"),
        ],
    ),
    (
        "S01E09",
        "00:14:14 - 00:14:36",
        "Intervalo de reflexao em RickenHouse: Ricken aciona Balf, Selvig e Rebeck comentam o livro e Devon agenda encontro reservado com MarkInnie.",
        [
            ("Balf", "RickenHale", "0", "RickenHouse"),
            ("MrsSelvig", "Rebeck", "0", "RickenHouse"),
            ("MarkInnie", "MrsSelvig", "0", "RickenHouse"),
            ("DevonHale", "MarkInnie", "0", "RickenHouse"),
        ],
    ),
    (
        "S01E09",
        "00:14:54 - 00:16:07",
        "Dialogo reservado em RickenHouse: MarkInnie confessa a Ricken que seu livro transformou sua vida; Balf interrompe com o neti pot.",
        [
            ("MarkInnie", "RickenHale", "+", "RickenHouse"),
            ("Balf", "RickenHale", "0", "RickenHouse"),
        ],
    ),
    (
        "S01E09",
        "00:16:24 - 00:17:06",
        "Ponto de ruptura do disfarce em RickenHouse: ao encerrar conversa suspeita com MrsSelvig, MarkInnie a chama inadvertidamente de 'Ms. Cobel'.",
        [("MarkInnie", "MrsSelvig", "-", "RickenHouse")],
    ),
    (
        "S01E09",
        "00:17:57 - 00:18:35",
        "Devon confia a filha Eleanor nos bracos de MrsSelvig para poder finalmente ouvir MarkInnie a sos no quarto.",
        [
            ("DevonHale", "MarkInnie", "+", "RickenHouse"),
            ("DevonHale", "MrsSelvig", "+", "RickenHouse"),
        ],
    ),
    (
        "S01E09",
        "00:22:11 - 00:24:25",
        "Banheiro do EaganGala: Coordenadora guia o CEO Jame Eagan ate HellyR; Jame expressa devocao severada antes de Natalie chama-la ao palco.",
        [
            ("EventCoordinator", "JameEagan", "0", "EaganGala"),
            ("HellyR", "JameEagan", "0", "EaganGala"),
            ("HellyR", "Natalie", "0", "EaganGala"),
            ("JameEagan", "Natalie", "0", "EaganGala"),
        ],
    ),
    (
        "S01E09",
        "00:27:06 - 00:28:50",
        "Quarto em RickenHouse: MarkInnie revela toda a existencia do OTC e os abusos na Lumon a Devon, descobrindo quem ele e fora da empresa e sua historia com Gemma.",
        [("DevonHale", "MarkInnie", "+", "RickenHouse")],
    ),
    (
        "S01E09",
        "00:29:43 - 00:30:01",
        "Chamada de emergencia: HarmonyCobel (que descobriu a farsa no RickenHouse) ordena que Milchick invada imediatamente a Security Room para conter Dylan.",
        [("HarmonyCobel", "SethMilchick", "-", "PhoneCall")],
    ),
    (
        "S01E09",
        "00:30:25 - 00:33:32",
        "SecurityRoom: Milchick tenta forcar a porta amarrada com cinto e barganha desesperadamente com DylanInnie, que resiste segurando as duas alavancas.",
        [("DylanInnie", "SethMilchick", "-", "SecurityRoom")],
    ),
    (
        "S01E09",
        "00:30:39 - 00:31:21",
        "RickenHouse: Devon conecta as pecas descobrindo que Mrs. Selvig e a chefe de Mark na Lumon e entra em panico por causa da bebe.",
        [("DevonHale", "MarkInnie", "+", "RickenHouse")],
    ),
    (
        "S01E09",
        "00:31:58 - 00:32:33",
        "Sala de leitura em RickenHouse: Devon interrompe a leitura aos berros alertando Ricken sobre o desaparecimento de Eleanor.",
        [("DevonHale", "RickenHale", "-", "RickenHouse")],
    ),
    (
        "S01E09",
        "00:34:09 - 00:34:09",
        "Entrada do Gala: HarmonyCobel salta do carro em movimento deixando-o rolar diante do manobrista estupefato.",
        [("HarmonyCobel", "Valet", "-", "EaganGala")],
    ),
    (
        "S01E09",
        "00:34:21 - 00:34:34",
        "Bastidores do EaganGala: coordenadora avisa contagem regressiva a Natalie e HellyR momentos antes de subir ao palco.",
        [
            ("EventCoordinator", "HellyR", "0", "EaganGala"),
            ("EventCoordinator", "Natalie", "0", "EaganGala"),
        ],
    ),
    (
        "S01E09",
        "00:35:20 - 00:35:29",
        "RickenHouse: MarkInnie e Patton encontram a bebe Eleanor abandonada em seguranca no assento no quarto, aliviando Devon.",
        [
            ("MarkInnie", "Patton", "+", "RickenHouse"),
            ("DevonHale", "Patton", "+", "RickenHouse"),
        ],
    ),
    (
        "S01E09",
        "00:36:14 - 00:36:41",
        "Bastidores do Gala: HarmonyCobel intercepta HellyR e a ameaca abertamente jurando torturar Mark e seus amigos caso ela fale no palco.",
        [("HarmonyCobel", "HellyR", "-", "EaganGala")],
    ),
    (
        "S01E09",
        "00:36:49 - 00:37:18",
        "Palco do EaganGala: coordenadora sinaliza entrada, Natalie discursa glorificando Helena Eagan e passa o microfone para HellyR.",
        [
            ("EventCoordinator", "HellyR", "0", "EaganGala"),
            ("HellyR", "Natalie", "0", "EaganGala"),
        ],
    ),
    (
        "S01E09",
        "00:37:50 - 00:38:35",
        "Climax do OTC: Helly denuncia no microfone que Innies sao prisioneiros torturados ate ser derrubada fisicamente por Natalie, enquanto MarkInnie corre ate Devon exibindo a foto de Gemma e gritando 'She's alive!' no instante em que Milchick corta as alavancas.",
        [
            ("HellyR", "Natalie", "-", "EaganGala"),
            ("DevonHale", "MarkInnie", "+", "RickenHouse"),
        ],
    ),
]


def load_dictionary() -> set[str]:
    with open(DICT_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return {row["personagem_id"] for row in reader}


def main() -> None:
    valid_ids = load_dictionary()
    header = [
        "# ==============================================================================",
        "# BASE DE DADOS DE INTERACOES - SEVERANCE (1a TEMPORADA COMPLETA: S01E01-S01E09)",
        "# Disciplina: 45RPE - Resolucao de Problemas com Estruturas de Dados (UDESC)",
        "#",
        "# ESQUEMA DE DADOS:",
        "# Cada registro contem quatro campos separados por espaco simples:",
        "#   <personagem1> <personagem2> <sinal> <ambiente>",
        "#",
        "# Onde:",
        "#   - personagem1 / personagem2: Identificadores canonicos unicos [A-Za-z0-9]+,",
        "#     sempre ordenados alfabeticamente (personagem1 < personagem2) para grafos",
        "#     nao direcionados; personas distintas (Innie vs Outie / Cobel vs Selvig)",
        "#     mantem vertices separados para refletir a fronteira cognitiva da severacao.",
        "#   - sinal: '+' (positivo/cooperativo/afetuoso), '-' (negativo/conflituoso/",
        "#     coercitivo), '0' (neutro/operacional/protocolar).",
        "#   - ambiente: Identificador do local/cenario normalizado (sem espacos/acentos).",
        "#",
        "# METADADOS DE RASTREABILIDADE (Linhas iniciadas por '#'):",
        "#   # <Episodio> | <Intervalo Temporal HH:MM:SS> | <Descricao narrativa e justificativa>",
        "# ==============================================================================",
        "",
    ]

    lines: list[str] = list(header)
    record_count = 0
    used_ids: set[str] = set()
    used_envs: set[str] = set()

    current_ep = None
    for ep, timerange, desc, edges in SCENES:
        if ep != current_ep:
            if current_ep is not None:
                lines.append("")
            lines.append(f"# --- {ep} ---")
            current_ep = ep

        lines.append(f"# {ep} | {timerange} | {desc}")
        seen_in_scene: set[tuple[str, str, str, str]] = set()
        for a, b, sig, env in edges:
            assert a != b, f"Self-loop detectado em {ep} {timerange}: {a}"
            assert a in valid_ids, f"ID desconhecido '{a}' em {ep} {timerange}"
            assert b in valid_ids, f"ID desconhecido '{b}' em {ep} {timerange}"
            assert sig in VALID_SIGNALS, f"Sinal invalido '{sig}' em {ep} {timerange}"
            assert ID_REGEX.match(a) and ID_REGEX.match(b), f"ID fora do padrao: {a}, {b}"
            assert ID_REGEX.match(env), f"Ambiente fora do padrao: {env}"

            p1, p2 = sorted((a, b))
            rec = (p1, p2, sig, env)
            assert rec not in seen_in_scene, f"Duplicata na mesma cena {ep} {timerange}: {rec}"
            seen_in_scene.add(rec)

            lines.append(f"{p1} {p2} {sig} {env}")
            record_count += 1
            used_ids.update((p1, p2))
            used_envs.add(env)
        lines.append("")

    content = "\n".join(lines).rstrip() + "\n"
    OUT_PROCESSED.write_text(content, encoding="utf-8")
    OUT_ROOT.write_text(content, encoding="utf-8")

    if OBSOLETE_EP12.exists():
        OBSOLETE_EP12.unlink()
        print(f"Removido arquivo obsoleto: {OBSOLETE_EP12.name}")

    unused = valid_ids - used_ids
    assert not unused, f"Personagens no dicionario nao usados na base: {unused}"

    h1 = hashlib.sha256(OUT_PROCESSED.read_bytes()).hexdigest()
    h2 = hashlib.sha256(OUT_ROOT.read_bytes()).hexdigest()
    assert h1 == h2

    print(f"Base gerada com sucesso!")
    print(f"  Registros totais : {record_count}")
    print(f"  Cenas registradas: {len(SCENES)}")
    print(f"  Vertices unicos  : {len(used_ids)}")
    print(f"  Ambientes unicos : {len(used_envs)}")
    print(f"  SHA-256 identico : {h1[:16]}...")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"ERRO DE VALIDACAO: {exc}", file=sys.stderr)
        sys.exit(1)
