"""Every model the game loads, by the module that builds it."""
VEHICLES = ["car", "hatch_small", "suv", "taxi", "van", "bus", "scooter", "motorbike", "estate", "truck", "police_national", "police_local", "guardia_civil"]
PROPS = [
    "parrot", "bench", "street_lamp", "cruceiro", "bust", "statue", "stele", "fountain", "modern_sculpture", "horreo",
    "railing", "river_railing", "bus_stop", "bin", "recycling", "bollard", "bike_rack", "traffic_light", "street_sign",
    "cafe_table", "parasol", "planter", "pharmacy_cross", "modern_lamp", "tile_bench",
]
LANDMARKS = [
    "peregrina",
    "santa_maria",
    "san_francisco",
    "san_bartolomeu",
    "san_domingos",
    "concello",
    "pasaron",
    "ponte_burgo",
    "ponte_tirantes",
    "hospital_provincial",
    "museo_pontevedra",
    "pazo_mugartegui",
    "mercado_abastos",
    "liceo_teatro",
    "edificio_moderno",
    "casino_mercantil",
    "afundacion",
    "subdelegacion",
    "instituto_valle_inclan",
    "santa_clara",
    "parador",
    "deputacion",
    "casa_das_campas",
    "edificio_castelao",
    "muralla_santa_maria",
    "muralla_arcebispo_malvar",
    "torres_arcebispais",
    "san_salvador_lerez",
    "recinto_feiral",
    "pazo_cultura",
    "comisaria_nacional",
    "garda_civil",
    "policia_autonomica",
    "conservatorio",
    "calasancio",
    "piscinas_campolongo",
    "explanada_cruz_caidos",
    "praza_barcelos",
    "parque_barcelos",
    "rampa_barcelos_oeste",
    "rampa_barcelos_leste",
    "colexio_barcelos",
    "hospital_dominguez",
    "adeslas",
    "facultade_belas_artes",
    "escola_normal",
    "banco_espana",
    "correos",
    "virxe_do_camino",
    "estacion_tren",
]
MONUMENTS = [
    "ravachol", "fonte_ferraria", "valle_inclan", "heroes_ponte_sampaio", "cafe_moderno", "teucro", "fiel_contraste",
    "castelao", "cruceiro_lena", "cruceiro_santa_maria", "cruceiro_cinco_ruas", "cruceiro_san_domingos",
    "cruceiro_campino", "fonte_nenos", "liberdade", "cruz_caidos", "alexandre_boveda", "manuel_quiroga",
    "muller_galinas", "fonte_peirao", "manuel_barreiro", "labirinto", "casina", "saavedra", "piramide", "xustos",
    "estela", "pontevedra_line", "folie",
    "fonte_barcelos", "arbore_barcelos",
]
VENUES = ["ptv", "buho_azul", "groove_house", "animas", "tropicana", "zennet", "la_cueva", "cherry_club", "pool_house", "culebra_studio", "bar_celos"]
GROUPS = {"vehicles": VEHICLES, "props": PROPS, "monuments": MONUMENTS, "landmarks": LANDMARKS, "venues": VENUES}


def model_id(module_name):
    return module_name.replace("_", "-")
