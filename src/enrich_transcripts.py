import os
import sys
import pandas as pd
from pathlib import Path

# Dicionário de mapeamento direto para falantes que possuem identificação estática
STATIC_MAPPINGS = {
    # Mundo Exterior (Outies / Civis / Familiares)
    "Devon": ("DevonHale", "outie", "outside_lumon"),
    "Ricken": ("RickenHale", "outie", "outside_lumon"),
    "Ricken (voiceover)": ("RickenHale", "outie", "outside_lumon"),
    "Ricken (voicemail)": ("RickenHale", "outie", "outside_lumon"),
    "Petey": ("PeterKilmer", "outie", "outside_lumon"),
    "Petey (singing)": ("PeterKilmer", "outie", "outside_lumon"),
    "Alexa": ("Alexa", "outie", "outside_lumon"),
    "Reghabi": ("Reghabi", "outie", "outside_lumon"),
    "Judd": ("Judd", "outie", "outside_lumon"),
    "Patton": ("Patton", "outie", "outside_lumon"),
    "Rebeck": ("Rebeck", "outie", "outside_lumon"),
    "Danise": ("Danise", "outie", "outside_lumon"),
    "June": ("JuneKilmer", "outie", "outside_lumon"),
    "June (singing)": ("JuneKilmer", "outie", "outside_lumon"),
    "Nina": ("NinaKilmer", "outie", "outside_lumon"),
    "Angelo": ("AngeloArteta", "outie", "outside_lumon"),
    "Gabby": ("GabbyArteta", "outie", "outside_lumon"),
    "Jame": ("JameEagan", "outie", "outside_lumon"),
    "Balf": ("Balf", "outie", "outside_lumon"),
    "Steven": ("Steven", "outie", "outside_lumon"),
    "Florence": ("Florence", "outie", "outside_lumon"),
    "Bartender": ("Bartender", "outie", "outside_lumon"),
    "Checkout Girl": ("CheckoutGirl", "outie", "outside_lumon"),
    "Eulogist": ("Eulogist", "outie", "outside_lumon"),
    "Guy at Venue": ("GuyAtVenue", "outie", "outside_lumon"),
    "Lead Singer": ("LeadSinger", "outie", "outside_lumon"),
    "Lead Singer (singing)": ("LeadSinger", "outie", "outside_lumon"),
    "MAN ON SIDEWALK": ("ManOnSidewalk", "outie", "outside_lumon"),
    "WMC Activist 1": ("WMCActivist1", "outie", "outside_lumon"),
    "WMC Activist 2": ("WMCActivist2", "outie", "outside_lumon"),
    "Cop 1 (voice)": ("Cop", "outie", "outside_lumon"),
    "Cop 2 (voice)": ("Cop", "outie", "outside_lumon"),
    "Cop 3 (voice)": ("Cop", "outie", "outside_lumon"),
    "Cop 4 (voice)": ("Cop", "outie", "outside_lumon"),
    "BYSTANDER (voice)": ("Bystander", "outie", "outside_lumon"),
    "Dylan’s son": ("DylansSon", "outie", "outside_lumon"),
    "Event Coordinator": ("EventCoordinator", "outie", "outside_lumon"),
    "Valet": ("Valet", "outie", "outside_lumon"),
    "Waiter": ("Waiter", "outie", "outside_lumon"),
    "Mark & Alexa (singing)": ("MarkOutie", "outie", "outside_lumon"),

    # Lumon Severed Floor (Internos)
    "Burt": ("BurtGoodman", "innie", "inside_lumon"),
    "Ms. Casey": ("MsCasey", "innie", "inside_lumon"),
    "Felicia": ("Felicia", "innie", "inside_lumon"),
    "Elizabeth": ("Elizabeth", "innie", "inside_lumon"),
    "Refiners": ("Refiners", "innie", "inside_lumon"),
    "Goat Wrangler": ("GoatWrangler", "innie", "inside_lumon"),
    "O&D designers (chanting)": ("ODDesigners", "innie", "inside_lumon"),
    "Kier Eagan": ("KierEagan", "unsevered", "inside_lumon"),
    "The Board": ("TheBoard", "unsevered", "inside_lumon"),
    "Myrtle Eagan (recording)": ("MyrtleEagan", "unsevered", "inside_lumon"),
    "Kier Eagan (recording)": ("KierEagan", "unsevered", "inside_lumon"),
    "Helly (on video)": ("HelenaEagan", "outie", "media"),
    "Mark (on tape)": ("MarkInnie", "innie", "inside_lumon"),
    "Milchick (on tape)": ("SethMilchick", "unsevered", "inside_lumon"),
    "Milchick (voicemail)": ("SethMilchick", "unsevered", "outside_lumon"),

    # Midias e Efeitos
    "Television": ("Television", "unsevered", "media"),
    "Television (voice)": ("Television", "unsevered", "media"),
    "Weather Channel (voice)": ("WeatherChannel", "unsevered", "media"),
    "Music Cue": ("MusicCue", "unsevered", "media"),
    "Music Cue (cont.)": ("MusicCue", "unsevered", "media"),
}

def classify_season1_line(row):
    """
    Classifica cada fala da Temporada 1 de Severance, definindo:
    (speaker_canonical, state, context)
    """
    ep = int(row['episode'])
    t = float(row['timestamp'])
    spk = str(row['speaker']).strip()
    
    # 1. Checa mapeamentos estáticos
    if spk in STATIC_MAPPINGS:
        canonical, state, ctx = STATIC_MAPPINGS[spk]
        if ep == 9 and ctx == "outside_lumon":
            ctx = "otc_outside"
        return canonical, state, ctx
        
    # 2. Staff da Lumon não-severado (Milchick, Graner, Natalie)
    if spk == "Milchick":
        if ep == 6 and (1640.0 <= t <= 1725.0):
            return "SethMilchick", "unsevered", "otc_outside"
        if ep == 9:
            return "SethMilchick", "unsevered", "inside_lumon"
        return "SethMilchick", "unsevered", "inside_lumon"
        
    if spk == "Graner":
        if ep == 7 and t <= 320.0:
            return "DougGraner", "unsevered", "outside_lumon"
        return "DougGraner", "unsevered", "inside_lumon"
        
    if spk == "Natalie":
        if ep == 9:
            return "Natalie", "unsevered", "otc_outside"
        return "Natalie", "unsevered", "inside_lumon"

    # 3. Tratamento Episódio 9 (OVERTIME CONTINGENCY - Innie consciousness ativa fora)
    if ep == 9:
        if spk == "Mark":
            return "MarkInnie", "innie", "otc_outside"
        if spk == "Helly":
            return "HellyR", "innie", "otc_outside"
        if spk == "Irving":
            return "IrvingInnie", "innie", "otc_outside"
        if spk == "Dylan":
            return "DylanInnie", "innie", "inside_lumon"
        if spk == "Cobel":
            if t < 1200.0:
                return "MrsSelvig", "unsevered", "otc_outside"
            else:
                return "HarmonyCobel", "unsevered", "otc_outside"

    # 4. Episódios 1 a 8: Resolução por Janelas Temporais e Elevator Dings
    
    # EPISÓDIO 1
    if ep == 1:
        if t <= 300.0:
            # Prólogo na Survey Room
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
        elif 300.0 < t < 552.0:
            # Exterior / Lobby
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
        elif 552.0 <= t <= 2019.0:
            # Expediente Severado
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        else:
            # Após 2019s (Elevador subiu às 2023s)
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Helly": return "HelenaEagan", "outie", "outside_lumon" # Helena na faixa de pedestres
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"

    # EPISÓDIO 2
    elif ep == 2:
        if t <= 324.0:
            # Helena pré-cirurgia e saída da escada
            if spk == "Helly": return "HelenaEagan", "outie", "outside_lumon"
        elif 325.0 <= t <= 1350.0:
            # Dia 1 na Lumon
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        elif 1351.0 <= t <= 1980.0:
            # Noite exterior (Encontro com Alexa, protesto, Sra. Selvig, Mark ligando doente para Milchick às 32:30)
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel":
                if t >= 1980.0:
                    return "HarmonyCobel", "unsevered", "inside_lumon"
                return "MrsSelvig", "unsevered", "outside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
        elif 1981.0 <= t <= 2350.0:
            # Dia 2 na Lumon
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        else:
            # 2351s até o fim (Intercalado Petey na estufa/porão e MDR)
            if t in [2358.0, 2420.0, 2436.0, 2449.0, 2475.0, 2996.0, 3013.0, 3024.0, 3053.0, 3129.0]:
                if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"

    # EPISÓDIO 3
    elif ep == 3:
        if t <= 715.0:
            # Petey na casa do Mark, Sra. Selvig, Judd no lobby
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
        elif 716.0 <= t <= 920.0:
            # Manhã na Lumon: anúncios matinais do Mark em MDR
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
        elif 921.0 <= t <= 1100.0:
            # Ricken e Devon deixando o livro na varanda; Mark e Petey à noite
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"
        elif 1101.0 <= t <= 2900.0:
            # Ala da Perpetuidade / Lumon
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        else:
            # Petey passa mal na loja de conveniência / ambulância
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"

    # EPISÓDIO 4
    elif ep == 4:
        if 1350.0 <= t <= 1370.0 and spk == "Helly":
            # Vídeo gravado por Helena recusando a demissão de Helly
            return "HelenaEagan", "outie", "media"
        elif t <= 1350.0:
            # Sala de descanso, MDR, O&D
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        elif 1351.0 <= t <= 2150.0:
            # Cabana de parto da Devon / Funeral do Petey
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"
        else:
            # Retorno à Lumon / Tentativa de suicídio no elevador
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"

    # EPISÓDIO 5
    elif ep == 5:
        if t <= 150.0:
            # Graner e MarkInnie socorrem Helly no elevador
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
        elif 151.0 <= t <= 260.0:
            # MarkOutie sai pelo lobby com Judd
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
        elif 261.0 <= t <= 530.0:
            # Manhã seguinte na Lumon: Cobel adverte MarkInnie e conversa com Graner
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        elif 531.0 <= t <= 1110.0:
            # Mark em casa, cabana de parto com Devon/Ricken/Alexa/Gabby
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"
        else:
            # Helly retorna, cabras, Lumon (inclui briefing de Milchick a Mark às 18:36 = 1116s)
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"

    # EPISÓDIO 6
    elif ep == 6:
        if t <= 1330.0:
            # Caminhada Lumon, O&D, advertência da Cobel e Break Room do Mark (até 22:02 = 1322s)
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk in ("Cobel", "Cobel (singing)"): return "HarmonyCobel", "unsevered", "inside_lumon"
        elif 1331.0 <= t <= 1640.0:
            # Mark no restaurante com Alexa, Mrs. Selvig entrevistada por Devon e Ricken
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk in ("Cobel", "Cobel (singing)"): return "MrsSelvig", "unsevered", "outside_lumon"
        elif 1641.0 <= t <= 1705.0:
            # OTC no armário do Dylan! (termina em 1706s)
            if spk == "Dylan": return "DylanInnie", "innie", "otc_outside"
        elif 1706.0 <= t <= 1730.0:
            # Dylan Outie desperta após OTC no armário / corte para Mark com Alexa
            if spk == "Dylan": return "DylanOutie", "outie", "outside_lumon"
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
        else:
            # Show punk com June, encontro com Reghabi, diálogo Graner/Cobel
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Mark (singing)": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"

    # EPISÓDIO 7
    elif ep == 7:
        if t <= 350.0:
            # Graner morto no beco com Reghabi
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
        elif 351.0 <= t <= 700.0:
            # Casa com Alexa, lixeiras com Sra. Selvig
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"
        elif 701.0 <= t <= 2580.0:
            # Lumon: Aposentadoria Burt, Defiant Jazz, planejamento OTC + Mrs. Selvig na casa de Devon (1086-1280s)
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel":
                if 1086.0 <= t <= 1280.0:
                    return "MrsSelvig", "unsevered", "outside_lumon"
                return "HarmonyCobel", "unsevered", "inside_lumon"
        else:
            # Mark em casa rasgando e montando foto da Gemma
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Mark (voiceover)": return "MarkOutie", "outie", "outside_lumon"

    # EPISÓDIO 8
    elif ep == 8:
        if t <= 284.0:
            # Irving pintando o corredor escuro
            if spk == "Irving": return "IrvingOutie", "outie", "outside_lumon"
        elif 285.0 <= t <= 1920.0:
            # MDR na Lumon, festa do waffle, Cobel demitida
            if spk == "Mark": return "MarkInnie", "innie", "inside_lumon"
            if spk == "Helly": return "HellyR", "innie", "inside_lumon"
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Irving": return "IrvingInnie", "innie", "inside_lumon"
            if spk == "Cobel": return "HarmonyCobel", "unsevered", "inside_lumon"
        elif 1921.0 <= t <= 2530.0:
            # Cobel em casa destruindo santuário, festa do livro de Ricken
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"
            if spk == "Irving": return "IrvingOutie", "outie", "outside_lumon" # Irving em casa falando com o cachorro Radar
        else:
            # Dylan na sala de segurança da Lumon preparando OTC
            if spk == "Dylan": return "DylanInnie", "innie", "inside_lumon"
            if spk == "Mark": return "MarkOutie", "outie", "outside_lumon"
            if spk == "Cobel": return "MrsSelvig", "unsevered", "outside_lumon"

    # Fallback seguro
    return spk, "unsevered", "unknown"

def process_transcripts():
    csv_input = Path("data/processed/transcripts.csv")
    output_dir = Path("data/processed/annotated")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Lendo {csv_input}...")
    df = pd.read_csv(csv_input)
    
    # Filtra estritamente a Temporada 1
    s1 = df[df.season == 1].copy().reset_index(drop=True)
    print(f"Total de falas na Temporada 1: {len(s1)}")
    
    canonical_list = []
    state_list = []
    context_list = []
    
    for _, row in s1.iterrows():
        c, s, ctx = classify_season1_line(row)
        canonical_list.append(c)
        state_list.append(s)
        context_list.append(ctx)
        
    s1["speaker_raw"] = s1["speaker"]
    s1["speaker_canonical"] = canonical_list
    s1["state"] = state_list
    s1["context"] = context_list
    
    # Reordena as colunas
    cols = [
        "season", "episode", "timestamp",
        "speaker_raw", "speaker_canonical",
        "state", "context", "dialogue"
    ]
    s1 = s1[cols]
    
    # Exporta por episódio
    for ep in range(1, 10):
        ep_df = s1[s1.episode == ep]
        ep_filename = output_dir / f"S01E0{ep}_annotated.csv"
        ep_df.to_csv(ep_filename, index=False, encoding="utf-8-sig")
        print(f"Salvo {ep_filename.name}: {len(ep_df)} falas")
        
    # Exporta consolidado da Temporada 1
    consolidated_path = output_dir / "season1_annotated.csv"
    s1.to_csv(consolidated_path, index=False, encoding="utf-8-sig")
    print(f"Salvo consolidado: {consolidated_path} ({len(s1)} falas)")
    
    # Resumo
    print("\n=== RESUMO DE CANONICAL SPEAKERS (TOP 20) ===")
    print(s1["speaker_canonical"].value_counts().head(20))
    print("\n=== RESUMO POR ESTADO ===")
    print(s1["state"].value_counts())
    print("\n=== RESUMO POR CONTEXTO ===")
    print(s1["context"].value_counts())

if __name__ == "__main__":
    process_transcripts()
