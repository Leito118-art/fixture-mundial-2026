from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request


BASE_DIR = Path(__file__).resolve().parent
DATA_FILES = {
    "equipos": BASE_DIR / "equipos.json",
    "estadios": BASE_DIR / "estadios.json",
    "partidos": BASE_DIR / "partidos.json",
}

app = Flask(__name__)


GROUPS = {
    "A": ["MEX", "RSA", "KOR", "CZE"],
    "B": ["CAN", "BIH", "QAT", "SUI"],
    "C": ["BRA", "MAR", "HAI", "SCO"],
    "D": ["USA", "PAR", "AUS", "TUR"],
    "E": ["GER", "CUW", "CIV", "ECU"],
    "F": ["NED", "JPN", "SWE", "TUN"],
    "G": ["BEL", "EGY", "IRN", "NZL"],
    "H": ["ESP", "CPV", "KSA", "URU"],
    "I": ["FRA", "SEN", "IRQ", "NOR"],
    "J": ["ARG", "ALG", "AUT", "JOR"],
    "K": ["POR", "COD", "UZB", "COL"],
    "L": ["ENG", "CRO", "GHA", "PAN"],
}

IMAGE_THEMES = {
    "MEXCITY": ("#006847", "#ce1126"),
    "GDL": ("#0a7f6f", "#f2b705"),
    "MTY": ("#004b8d", "#d63230"),
    "TOR": ("#d80621", "#ffffff"),
    "VAN": ("#0055a4", "#00a651"),
    "LA": ("#111827", "#f2b705"),
    "SFBAY": ("#aa0000", "#b3995d"),
    "SEA": ("#002244", "#69be28"),
    "BOS": ("#002244", "#c60c30"),
    "NYNJ": ("#0b2265", "#a71930"),
    "PHI": ("#004c54", "#a5acaf"),
    "HOU": ("#03202f", "#a71930"),
    "DAL": ("#041e42", "#869397"),
    "KC": ("#e31837", "#ffb81c"),
    "MIA": ("#008e97", "#f58220"),
    "ATL": ("#a71930", "#000000"),
}


def read_json(name: str):
    with DATA_FILES[name].open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(name: str, data) -> None:
    with DATA_FILES[name].open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def seed_equipos():
    teams = [
        ("MEX", "México", "A", "mx"), ("RSA", "Sudáfrica", "A", "za"), ("KOR", "Corea Republica", "A", "kr"), ("CZE", "Chequia", "A", "cz"),
        ("CAN", "Canadá", "B", "ca"), ("BIH", "Bosnia y Herzegovina", "B", "ba"), ("QAT", "Qatar", "B", "qa"), ("SUI", "Suiza", "B", "ch"),
        ("BRA", "Brasil", "C", "br"), ("MAR", "Marruecos", "C", "ma"), ("HAI", "Haití", "C", "ht"), ("SCO", "Escocia", "C", "gb-sct"),
        ("USA", "Estados Unidos", "D", "us"), ("PAR", "Paraguay", "D", "py"), ("AUS", "Australia", "D", "au"), ("TUR", "Türkiye", "D", "tr"),
        ("GER", "Alemania", "E", "de"), ("CUW", "Curaçao", "E", "cw"), ("CIV", "Costa de Marfil", "E", "ci"), ("ECU", "Ecuador", "E", "ec"),
        ("NED", "Países Bajos", "F", "nl"), ("JPN", "Japón", "F", "jp"), ("SWE", "Suecia", "F", "se"), ("TUN", "Túnez", "F", "tn"),
        ("BEL", "Bélgica", "G", "be"), ("EGY", "Egipto", "G", "eg"), ("IRN", "IR Irán", "G", "ir"), ("NZL", "Nueva Zelanda", "G", "nz"),
        ("ESP", "España", "H", "es"), ("CPV", "Cabo Verde", "H", "cv"), ("KSA", "Arabia Saudita", "H", "sa"), ("URU", "Uruguay", "H", "uy"),
        ("FRA", "Francia", "I", "fr"), ("SEN", "Senegal", "I", "sn"), ("IRQ", "Irak", "I", "iq"), ("NOR", "Noruega", "I", "no"),
        ("ARG", "Argentina", "J", "ar"), ("ALG", "Argelia", "J", "dz"), ("AUT", "Austria", "J", "at"), ("JOR", "Jordania", "J", "jo"),
        ("POR", "Portugal", "K", "pt"), ("COD", "Congo DR", "K", "cd"), ("UZB", "Uzbekistán", "K", "uz"), ("COL", "Colombia", "K", "co"),
        ("ENG", "Inglaterra", "L", "gb-eng"), ("CRO", "Croacia", "L", "hr"), ("GHA", "Ghana", "L", "gh"), ("PAN", "Panamá", "L", "pa"),
    ]
    return [{"id": code, "nombre": name, "grupo": group, "bandera": f"https://flagcdn.com/w80/{flag}.png"} for code, name, group, flag in teams]


def seed_estadios():
    # Imágenes remotas editables: se pueden reemplazar por archivos en static/img.
    data = [
        ("MEXCITY", "Mexico City Stadium", "Estadio Azteca", "Ciudad de México", "México", 87523, "Estadio Azteca"),
        ("GDL", "Estadio Guadalajara", "Estadio Akron", "Guadalajara", "México", 48071, "Estadio Akron"),
        ("MTY", "Estadio Monterrey", "Estadio BBVA", "Monterrey", "México", 53500, "Estadio BBVA Monterrey"),
        ("TOR", "Toronto Stadium", "BMO Field", "Toronto", "Canadá", 45000, "BMO Field Toronto"),
        ("VAN", "BC Place Vancouver", "BC Place", "Vancouver", "Canadá", 54500, "BC Place Vancouver"),
        ("LA", "Los Angeles Stadium", "SoFi Stadium", "Los Ángeles", "Estados Unidos", 70240, "SoFi Stadium"),
        ("SFBAY", "San Francisco Bay Area Stadium", "Levi's Stadium", "Santa Clara", "Estados Unidos", 68500, "Levis Stadium Santa Clara"),
        ("SEA", "Seattle Stadium", "Lumen Field", "Seattle", "Estados Unidos", 68740, "Lumen Field Seattle"),
        ("BOS", "Boston Stadium", "Gillette Stadium", "Foxborough", "Estados Unidos", 65878, "Gillette Stadium Foxborough"),
        ("NYNJ", "New York New Jersey Stadium", "MetLife Stadium", "East Rutherford", "Estados Unidos", 82500, "MetLife Stadium"),
        ("PHI", "Philadelphia Stadium", "Lincoln Financial Field", "Filadelfia", "Estados Unidos", 69796, "Lincoln Financial Field"),
        ("HOU", "Houston Stadium", "NRG Stadium", "Houston", "Estados Unidos", 72220, "NRG Stadium Houston"),
        ("DAL", "Dallas Stadium", "AT&T Stadium", "Arlington", "Estados Unidos", 80000, "AT&T Stadium Arlington"),
        ("KC", "Kansas City Stadium", "Arrowhead Stadium", "Kansas City", "Estados Unidos", 76416, "Arrowhead Stadium Kansas City"),
        ("MIA", "Miami Stadium", "Hard Rock Stadium", "Miami", "Estados Unidos", 64767, "Hard Rock Stadium Miami"),
        ("ATL", "Atlanta Stadium", "Mercedes-Benz Stadium", "Atlanta", "Estados Unidos", 71000, "Mercedes Benz Stadium Atlanta"),
    ]
    return [
        {
            "id": code,
            "nombre_fifa": fifa,
            "nombre_completo": full,
            "ciudad": city,
            "pais": country,
            "capacidad": capacity,
            "foto_estadio": f"/imagen/estadio/{code}.svg",
            "foto_ciudad": f"/imagen/ciudad/{code}.svg",
        }
        for code, fifa, full, city, country, capacity, image_query in data
    ]


def seed_partidos():
    fixtures = [
        ("A", "2026-06-11", "16:00", "MEX", "RSA", "MEXCITY"), ("A", "2026-06-11", "19:00", "KOR", "CZE", "GDL"),
        ("B", "2026-06-12", "16:00", "CAN", "BIH", "TOR"), ("D", "2026-06-12", "22:00", "USA", "PAR", "LA"),
        ("C", "2026-06-13", "16:00", "HAI", "SCO", "BOS"), ("D", "2026-06-13", "19:00", "AUS", "TUR", "VAN"),
        ("C", "2026-06-13", "22:00", "BRA", "MAR", "NYNJ"), ("B", "2026-06-13", "23:00", "QAT", "SUI", "SFBAY"),
        ("E", "2026-06-14", "13:00", "CIV", "ECU", "PHI"), ("E", "2026-06-14", "14:00", "GER", "CUW", "HOU"),
        ("F", "2026-06-14", "19:00", "NED", "JPN", "DAL"), ("F", "2026-06-14", "23:00", "SWE", "TUN", "MTY"),
        ("H", "2026-06-15", "16:00", "KSA", "URU", "MIA"), ("H", "2026-06-15", "19:00", "ESP", "CPV", "ATL"),
        ("G", "2026-06-15", "19:00", "IRN", "NZL", "LA"), ("G", "2026-06-15", "23:00", "BEL", "EGY", "SEA"),
        ("I", "2026-06-16", "16:00", "FRA", "SEN", "NYNJ"), ("I", "2026-06-16", "19:00", "IRQ", "NOR", "BOS"),
        ("J", "2026-06-16", "22:00", "ARG", "ALG", "KC"), ("J", "2026-06-16", "23:00", "AUT", "JOR", "SFBAY"),
        ("L", "2026-06-17", "16:00", "GHA", "PAN", "TOR"), ("L", "2026-06-17", "19:00", "ENG", "CRO", "DAL"),
        ("K", "2026-06-17", "22:00", "POR", "COD", "HOU"), ("K", "2026-06-17", "23:00", "UZB", "COL", "MEXCITY"),
        ("A", "2026-06-18", "16:00", "CZE", "RSA", "ATL"), ("B", "2026-06-18", "19:00", "SUI", "BIH", "LA"),
        ("B", "2026-06-18", "22:00", "CAN", "QAT", "VAN"), ("A", "2026-06-18", "23:00", "MEX", "KOR", "GDL"),
        ("C", "2026-06-19", "16:00", "BRA", "HAI", "PHI"), ("C", "2026-06-19", "19:00", "SCO", "MAR", "BOS"),
        ("D", "2026-06-19", "22:00", "TUR", "PAR", "SFBAY"), ("D", "2026-06-19", "23:00", "USA", "AUS", "SEA"),
        ("E", "2026-06-20", "16:00", "GER", "CIV", "TOR"), ("E", "2026-06-20", "19:00", "ECU", "CUW", "KC"),
        ("F", "2026-06-20", "22:00", "NED", "SWE", "HOU"), ("F", "2026-06-20", "23:00", "TUN", "JPN", "MTY"),
        ("H", "2026-06-21", "16:00", "URU", "CPV", "MIA"), ("H", "2026-06-21", "19:00", "ESP", "KSA", "ATL"),
        ("G", "2026-06-21", "22:00", "BEL", "IRN", "LA"), ("G", "2026-06-21", "23:00", "NZL", "EGY", "VAN"),
        ("I", "2026-06-22", "16:00", "NOR", "SEN", "NYNJ"), ("I", "2026-06-22", "19:00", "FRA", "IRQ", "PHI"),
        ("J", "2026-06-22", "22:00", "ARG", "AUT", "DAL"), ("J", "2026-06-22", "23:00", "JOR", "ALG", "SFBAY"),
        ("L", "2026-06-23", "16:00", "ENG", "GHA", "BOS"), ("L", "2026-06-23", "19:00", "PAN", "CRO", "TOR"),
        ("K", "2026-06-23", "22:00", "POR", "UZB", "HOU"), ("K", "2026-06-23", "23:00", "COL", "COD", "GDL"),
        ("C", "2026-06-24", "16:00", "SCO", "BRA", "MIA"), ("C", "2026-06-24", "16:00", "MAR", "HAI", "ATL"),
        ("B", "2026-06-24", "19:00", "SUI", "CAN", "VAN"), ("B", "2026-06-24", "19:00", "BIH", "QAT", "SEA"),
        ("A", "2026-06-24", "23:00", "CZE", "MEX", "MEXCITY"), ("A", "2026-06-24", "23:00", "RSA", "KOR", "MTY"),
        ("E", "2026-06-25", "16:00", "CUW", "CIV", "PHI"), ("E", "2026-06-25", "16:00", "ECU", "GER", "NYNJ"),
        ("F", "2026-06-25", "19:00", "JPN", "SWE", "DAL"), ("F", "2026-06-25", "19:00", "TUN", "NED", "KC"),
        ("D", "2026-06-25", "23:00", "TUR", "USA", "LA"), ("D", "2026-06-25", "23:00", "PAR", "AUS", "SFBAY"),
        ("I", "2026-06-26", "16:00", "NOR", "FRA", "BOS"), ("I", "2026-06-26", "16:00", "SEN", "IRQ", "TOR"),
        ("H", "2026-06-26", "21:00", "CPV", "KSA", "HOU"), ("H", "2026-06-26", "21:00", "URU", "ESP", "GDL"),
        ("G", "2026-06-27", "00:00", "EGY", "IRN", "SEA"), ("G", "2026-06-27", "00:00", "NZL", "BEL", "VAN"),
        ("L", "2026-06-27", "18:00", "PAN", "ENG", "NYNJ"), ("L", "2026-06-27", "18:00", "CRO", "GHA", "PHI"),
        ("K", "2026-06-27", "20:30", "COL", "POR", "MIA"), ("K", "2026-06-27", "20:30", "COD", "UZB", "ATL"),
        ("J", "2026-06-27", "23:00", "ALG", "AUT", "KC"), ("J", "2026-06-27", "23:00", "JOR", "ARG", "DAL"),
    ]
    return [
        {
            "id": f"M{i:03d}",
            "fase": "Grupos",
            "grupo": group,
            "fecha": date,
            "hora_arg": time,
            "local": home,
            "visitante": away,
            "estadio": stadium,
            "goles_local": None,
            "goles_visitante": None,
        }
        for i, (group, date, time, home, away, stadium) in enumerate(fixtures, 1)
    ]


def ensure_data_files():
    BASE_DIR.mkdir(exist_ok=True)
    for folder in [BASE_DIR / "templates", BASE_DIR / "static", BASE_DIR / "static" / "img"]:
        folder.mkdir(exist_ok=True)
    if not DATA_FILES["equipos"].exists() or not read_json("equipos"):
        write_json("equipos", seed_equipos())
    if not DATA_FILES["estadios"].exists() or not read_json("estadios"):
        write_json("estadios", seed_estadios())
    if not DATA_FILES["partidos"].exists() or not read_json("partidos"):
        write_json("partidos", seed_partidos())


def team_map():
    return {team["id"]: team for team in read_json("equipos")}


def stadium_map():
    return {stadium["id"]: stadium for stadium in read_json("estadios")}


def hydrate_match(match, teams=None, stadiums=None):
    teams = teams or team_map()
    stadiums = stadiums or stadium_map()
    copy = deepcopy(match)
    copy["local_data"] = teams.get(match["local"])
    copy["visitante_data"] = teams.get(match["visitante"])
    copy["estadio_data"] = stadiums.get(match["estadio"])
    return copy


def calculate_tables():
    teams = team_map()
    played_group_matches = []
    tables = {
        group: {
            code: {"equipo": teams[code], "orden_grupo": index, "pj": 0, "pg": 0, "pe": 0, "pp": 0, "gf": 0, "gc": 0, "dg": 0, "pts": 0}
            for index, code in enumerate(codes)
        }
        for group, codes in GROUPS.items()
    }

    for match in read_json("partidos"):
        if match["fase"] != "Grupos" or match["goles_local"] is None or match["goles_visitante"] is None:
            continue
        home, away = match["local"], match["visitante"]
        group = match["grupo"]
        hg, ag = int(match["goles_local"]), int(match["goles_visitante"])
        played_group_matches.append(match)
        for code, gf, gc in [(home, hg, ag), (away, ag, hg)]:
            row = tables[group][code]
            row["pj"] += 1
            row["gf"] += gf
            row["gc"] += gc
            row["dg"] = row["gf"] - row["gc"]
        if hg > ag:
            tables[group][home]["pg"] += 1
            tables[group][away]["pp"] += 1
            tables[group][home]["pts"] += 3
        elif hg < ag:
            tables[group][away]["pg"] += 1
            tables[group][home]["pp"] += 1
            tables[group][away]["pts"] += 3
        else:
            tables[group][home]["pe"] += 1
            tables[group][away]["pe"] += 1
            tables[group][home]["pts"] += 1
            tables[group][away]["pts"] += 1

    sorted_tables = {}
    for group, rows in tables.items():
        sorted_tables[group] = sort_group_rows(rows.values(), played_group_matches)
    return sorted_tables


def sort_group_rows(rows, matches):
    rows = list(rows)

    def head_to_head(team_code, tied_codes):
        stats = {"pts": 0, "gd": 0, "gf": 0}
        for match in matches:
            if match["local"] not in tied_codes or match["visitante"] not in tied_codes:
                continue
            hg, ag = int(match["goles_local"]), int(match["goles_visitante"])
            if match["local"] == team_code:
                gf, gc = hg, ag
            elif match["visitante"] == team_code:
                gf, gc = ag, hg
            else:
                continue
            stats["gf"] += gf
            stats["gd"] += gf - gc
            stats["pts"] += 3 if gf > gc else 1 if gf == gc else 0
        return stats

    grouped_by_points = {}
    for row in rows:
        grouped_by_points.setdefault(row["pts"], []).append(row)

    ordered = []
    for points in sorted(grouped_by_points.keys(), reverse=True):
        tied = grouped_by_points[points]
        tied_codes = {row["equipo"]["id"] for row in tied}
        ordered.extend(
            sorted(
                tied,
                key=lambda row: (
                    -head_to_head(row["equipo"]["id"], tied_codes)["pts"],
                    -head_to_head(row["equipo"]["id"], tied_codes)["gd"],
                    -head_to_head(row["equipo"]["id"], tied_codes)["gf"],
                    -row["dg"],
                    -row["gf"],
                    row["orden_grupo"],
                ),
            )
        )
    return ordered


def group_rankings():
    tables = calculate_tables()
    winners = {group: rows[0] for group, rows in tables.items()}
    runners = {group: rows[1] for group, rows in tables.items()}
    thirds = sorted([rows[2] | {"grupo": group} for group, rows in tables.items()], key=lambda row: (-row["pts"], -row["dg"], -row["gf"], row["equipo"]["nombre"]))
    return tables, winners, runners, thirds[:8]


def build_playoff():
    teams = team_map()
    tables, winners, runners, best_thirds = group_rankings()
    third_codes = [row["equipo"]["id"] for row in best_thirds]

    def group_complete(group):
        return all(row["pj"] == 3 for row in tables[group])

    all_groups_complete = all(group_complete(group) for group in GROUPS)

    def label(kind, group):
        source = {"1": winners, "2": runners}.get(kind)
        if source:
            return source[group]["equipo"]["id"] if group_complete(group) else f"{kind}{group}"
        return None

    def third(index, fallback):
        return third_codes[index] if all_groups_complete and index < len(third_codes) else fallback

    round32 = [
        ("R32-01", label("2", "A"), label("2", "B"), "Los Angeles Stadium"),
        ("R32-02", label("1", "E"), third(0, "3A/B/C/D/F"), "Boston Stadium"),
        ("R32-03", label("1", "F"), label("2", "C"), "Estadio Monterrey"),
        ("R32-04", label("1", "C"), label("2", "F"), "Houston Stadium"),
        ("R32-05", label("1", "I"), third(1, "3C/D/F/G/H"), "New York New Jersey Stadium"),
        ("R32-06", label("2", "E"), label("2", "I"), "Dallas Stadium"),
        ("R32-07", label("1", "A"), third(2, "3C/E/F/H/I"), "Mexico City Stadium"),
        ("R32-08", label("1", "L"), third(3, "3E/H/I/J/K"), "Atlanta Stadium"),
        ("R32-09", label("1", "D"), third(4, "3B/E/F/I/J"), "San Francisco Bay Area Stadium"),
        ("R32-10", label("1", "G"), third(5, "3A/E/H/I/J"), "Seattle Stadium"),
        ("R32-11", label("2", "D"), label("2", "G"), "Toronto Stadium"),
        ("R32-12", label("1", "B"), third(6, "3E/F/G/I/J"), "Vancouver Stadium"),
        ("R32-13", label("1", "H"), label("2", "J"), "Miami Stadium"),
        ("R32-14", label("1", "J"), label("2", "H"), "Kansas City Stadium"),
        ("R32-15", label("1", "K"), third(7, "3D/E/I/J/L"), "Philadelphia Stadium"),
        ("R32-16", label("2", "K"), label("2", "L"), "New York New Jersey Stadium"),
    ]

    stored = {m["id"]: m for m in read_json("partidos") if m["fase"] != "Grupos"}

    def winner(match_id):
        match = stored.get(match_id)
        if not match or match["goles_local"] is None or match["goles_visitante"] is None:
            return f"Ganador {match_id}"
        if int(match["goles_local"]) == int(match["goles_visitante"]):
            return f"Ganador {match_id}"
        return match["local"] if int(match["goles_local"]) > int(match["goles_visitante"]) else match["visitante"]

    rounds = {"Dieciseisavos": [], "Octavos": [], "Cuartos": [], "Semifinal": [], "Tercer puesto": [], "Final": []}
    for match_id, home, away, stadium in round32:
        rounds["Dieciseisavos"].append(make_knockout_match(match_id, "Dieciseisavos", home, away, stadium, stored))

    previous = [m["id"] for m in rounds["Dieciseisavos"]]
    for stage, prefix, count in [("Octavos", "R16", 8), ("Cuartos", "QF", 4), ("Semifinal", "SF", 2)]:
        ids = []
        for i in range(count):
            match_id = f"{prefix}-{i + 1:02d}"
            ids.append(match_id)
            rounds[stage].append(make_knockout_match(match_id, stage, winner(previous[i * 2]), winner(previous[i * 2 + 1]), "A confirmar", stored))
        previous = ids

    rounds["Tercer puesto"].append(make_knockout_match("TP-01", "Tercer puesto", "Perdedor SF-01", "Perdedor SF-02", "Miami Stadium", stored))
    rounds["Final"].append(make_knockout_match("FIN-01", "Final", winner("SF-01"), winner("SF-02"), "New York New Jersey Stadium", stored))

    return rounds, teams


def make_knockout_match(match_id, stage, home, away, stadium, stored):
    match = {
        "id": match_id,
        "fase": stage,
        "grupo": None,
        "fecha": "",
        "hora_arg": "",
        "local": home,
        "visitante": away,
        "estadio": stadium,
        "goles_local": None,
        "goles_visitante": None,
    }
    if match_id in stored:
        match["goles_local"] = stored[match_id]["goles_local"]
        match["goles_visitante"] = stored[match_id]["goles_visitante"]
    return match


@app.route("/")
def index():
    return render_template("index.html", total_partidos=len(read_json("partidos")), total_equipos=len(read_json("equipos")))


@app.route("/fixture")
def fixture():
    teams, stadiums = team_map(), stadium_map()
    matches = [hydrate_match(match, teams, stadiums) for match in read_json("partidos") if match["fase"] == "Grupos"]
    return render_template("fixture.html", matches=matches, groups=GROUPS.keys())


@app.route("/tabla")
def tabla():
    return render_template("tabla.html", tables=calculate_tables())


@app.route("/playoff")
def playoff():
    rounds, teams = build_playoff()
    return render_template("playoff.html", rounds=rounds, teams=teams)


@app.route("/api/resultado/<match_id>", methods=["POST"])
def save_result(match_id):
    payload = request.get_json(force=True)
    home_goals = payload.get("goles_local")
    away_goals = payload.get("goles_visitante")
    home_goals = None if home_goals in ("", None) else int(home_goals)
    away_goals = None if away_goals in ("", None) else int(away_goals)

    matches = read_json("partidos")
    for match in matches:
        if match["id"] == match_id:
            match["goles_local"] = home_goals
            match["goles_visitante"] = away_goals
            write_json("partidos", matches)
            return jsonify({"ok": True, "match": match})

    # Si es partido de playoff generado, se agrega al JSON para persistir el resultado.
    rounds, _ = build_playoff()
    for stage_matches in rounds.values():
        for match in stage_matches:
            if match["id"] == match_id:
                match["goles_local"] = home_goals
                match["goles_visitante"] = away_goals
                matches.append(match)
                write_json("partidos", matches)
                return jsonify({"ok": True, "match": match})

    return jsonify({"ok": False, "error": "Partido no encontrado"}), 404


@app.template_filter("team_name")
def team_name_filter(code):
    return team_map().get(code, {}).get("nombre", code)


@app.context_processor
def inject_helpers():
    teams = team_map()

    def team_label(code):
        return teams.get(code, {}).get("nombre", code)

    def team_flag(code):
        return teams.get(code, {}).get("bandera", "")

    return {"team_label": team_label, "team_flag": team_flag}


@app.route("/imagen/<kind>/<stadium_id>.svg")
def generated_image(kind, stadium_id):
    stadium = stadium_map().get(stadium_id)
    if not stadium:
        return Response("", status=404)

    primary, accent = IMAGE_THEMES.get(stadium_id, ("#0b5bd3", "#11a36a"))
    title = stadium["nombre_completo"] if kind == "estadio" else stadium["ciudad"]
    subtitle = stadium["ciudad"] if kind == "estadio" else stadium["pais"]
    label = "ESTADIO" if kind == "estadio" else "CIUDAD SEDE"
    skyline = (
        '<rect x="110" y="300" width="680" height="90" rx="45" fill="rgba(255,255,255,.20)"/>'
        '<rect x="160" y="260" width="105" height="130" rx="10" fill="rgba(255,255,255,.28)"/>'
        '<rect x="310" y="230" width="86" height="160" rx="10" fill="rgba(255,255,255,.24)"/>'
        '<rect x="442" y="280" width="130" height="110" rx="10" fill="rgba(255,255,255,.26)"/>'
        '<rect x="620" y="245" width="95" height="145" rx="10" fill="rgba(255,255,255,.22)"/>'
        if kind == "ciudad"
        else '<ellipse cx="450" cy="335" rx="310" ry="92" fill="rgba(255,255,255,.22)"/>'
             '<ellipse cx="450" cy="335" rx="230" ry="54" fill="rgba(16,32,51,.35)"/>'
             '<rect x="205" y="210" width="490" height="44" rx="22" fill="rgba(255,255,255,.25)"/>'
             '<rect x="255" y="165" width="390" height="42" rx="21" fill="rgba(255,255,255,.18)"/>'
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 540" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="bg" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0" stop-color="{primary}"/>
      <stop offset="1" stop-color="{accent}"/>
    </linearGradient>
    <radialGradient id="light" cx="70%" cy="20%" r="65%">
      <stop offset="0" stop-color="white" stop-opacity=".36"/>
      <stop offset=".55" stop-color="white" stop-opacity=".08"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="900" height="540" fill="url(#bg)"/>
  <rect width="900" height="540" fill="url(#light)"/>
  {skyline}
  <circle cx="96" cy="94" r="42" fill="rgba(255,255,255,.20)"/>
  <text x="52" y="70" fill="white" opacity=".84" font-family="Arial, sans-serif" font-size="22" font-weight="700">{label}</text>
  <text x="52" y="455" fill="white" font-family="Arial, sans-serif" font-size="50" font-weight="900">{title}</text>
  <text x="56" y="500" fill="white" opacity=".86" font-family="Arial, sans-serif" font-size="28" font-weight="700">{subtitle}</text>
</svg>"""
    return Response(svg, mimetype="image/svg+xml")


ensure_data_files()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
