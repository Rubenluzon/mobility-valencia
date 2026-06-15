import pandas as pd
import numpy as np
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

np.random.seed(42)

# Distritos reales de Valencia con coordenadas aproximadas
DISTRITOS = [
    {"distrito": "Ciutat Vella",       "lat": 39.4730, "lon": -0.3773, "tipo": "centro"},
    {"distrito": "L'Eixample",         "lat": 39.4660, "lon": -0.3810, "tipo": "centro"},
    {"distrito": "Extramurs",          "lat": 39.4700, "lon": -0.3900, "tipo": "centro"},
    {"distrito": "Campanar",           "lat": 39.4850, "lon": -0.3950, "tipo": "residencial"},
    {"distrito": "La Saïdia",          "lat": 39.4820, "lon": -0.3780, "tipo": "residencial"},
    {"distrito": "El Pla del Real",    "lat": 39.4780, "lon": -0.3700, "tipo": "residencial"},
    {"distrito": "L'Olivereta",        "lat": 39.4640, "lon": -0.4020, "tipo": "residencial"},
    {"distrito": "Patraix",            "lat": 39.4560, "lon": -0.3900, "tipo": "residencial"},
    {"distrito": "Jesús",              "lat": 39.4530, "lon": -0.3800, "tipo": "residencial"},
    {"distrito": "Quatre Carreres",    "lat": 39.4510, "lon": -0.3680, "tipo": "periferia"},
    {"distrito": "Poblats Marítims",   "lat": 39.4580, "lon": -0.3310, "tipo": "periferia"},
    {"distrito": "Camins al Grau",     "lat": 39.4650, "lon": -0.3500, "tipo": "periferia"},
    {"distrito": "Algirós",            "lat": 39.4730, "lon": -0.3550, "tipo": "periferia"},
    {"distrito": "Benimaclet",         "lat": 39.4840, "lon": -0.3600, "tipo": "residencial"},
    {"distrito": "Rascanya",           "lat": 39.4900, "lon": -0.3720, "tipo": "periferia"},
    {"distrito": "Benicalap",          "lat": 39.4950, "lon": -0.3870, "tipo": "periferia"},
    {"distrito": "Pobles del Nord",    "lat": 39.5200, "lon": -0.3900, "tipo": "rural"},
    {"distrito": "Pobles de l'Oest",   "lat": 39.4800, "lon": -0.4300, "tipo": "rural"},
    {"distrito": "Pobles del Sud",     "lat": 39.4200, "lon": -0.3800, "tipo": "rural"},
]

def generar_trafico():
    """Intensidad de tráfico por distrito (vehículos/hora)"""
    rows = []
    for d in DISTRITOS:
        # Centros tienen más tráfico
        base = {"centro": 1800, "residencial": 900, "periferia": 600, "rural": 200}[d["tipo"]]
        for hora in range(24):
            # Picos mañana y tarde
            if 7 <= hora <= 9 or 17 <= hora <= 19:
                factor = 1.8
            elif 10 <= hora <= 16:
                factor = 1.2
            elif 22 <= hora or hora <= 6:
                factor = 0.3
            else:
                factor = 0.8
            intensidad = int(base * factor * np.random.uniform(0.85, 1.15))
            rows.append({
                "distrito": d["distrito"],
                "lat": d["lat"] + np.random.uniform(-0.005, 0.005),
                "lon": d["lon"] + np.random.uniform(-0.005, 0.005),
                "hora": hora,
                "intensidad_vh": intensidad,
                "tipo_zona": d["tipo"]
            })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA_DIR, "trafico.csv"), index=False)
    print(f"✅ trafico.csv — {len(df)} filas")
    return df


def generar_aire():
    """Calidad del aire: NO2, PM10, O3 por distrito"""
    rows = []
    for d in DISTRITOS:
        # Más contaminación en zonas con más tráfico
        base_no2 = {"centro": 55, "residencial": 35, "periferia": 25, "rural": 12}[d["tipo"]]
        base_pm10 = {"centro": 40, "residencial": 28, "periferia": 22, "rural": 14}[d["tipo"]]
        base_o3 = {"centro": 60, "residencial": 70, "periferia": 75, "rural": 85}[d["tipo"]]
        rows.append({
            "distrito": d["distrito"],
            "lat": d["lat"],
            "lon": d["lon"],
            "no2_ug_m3": round(base_no2 * np.random.uniform(0.8, 1.2), 1),
            "pm10_ug_m3": round(base_pm10 * np.random.uniform(0.8, 1.2), 1),
            "o3_ug_m3": round(base_o3 * np.random.uniform(0.8, 1.2), 1),
            "tipo_zona": d["tipo"]
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA_DIR, "aire.csv"), index=False)
    print(f"✅ aire.csv — {len(df)} filas")
    return df


def generar_zonas_verdes():
    """Parques y zonas verdes de Valencia"""
    parques = [
        {"nombre": "Jardí del Túria", "lat": 39.4750, "lon": -0.3780, "area_m2": 110000},
        {"nombre": "Parc de Capçalera", "lat": 39.4840, "lon": -0.4020, "area_m2": 48000},
        {"nombre": "Jardins de Monforte", "lat": 39.4710, "lon": -0.3620, "area_m2": 15000},
        {"nombre": "Parc de l'Oest", "lat": 39.4680, "lon": -0.4050, "area_m2": 32000},
        {"nombre": "Jardins del Real", "lat": 39.4800, "lon": -0.3640, "area_m2": 45000},
        {"nombre": "Parc de Benicalap", "lat": 39.4960, "lon": -0.3880, "area_m2": 22000},
        {"nombre": "Jardí de la Rambleta", "lat": 39.4480, "lon": -0.3870, "area_m2": 18000},
        {"nombre": "Parc Marxalenes", "lat": 39.4890, "lon": -0.3820, "area_m2": 28000},
        {"nombre": "Parc de Malilla", "lat": 39.4510, "lon": -0.3740, "area_m2": 19000},
        {"nombre": "Jardins de Vivers", "lat": 39.4810, "lon": -0.3650, "area_m2": 35000},
        {"nombre": "Parc Nou Moles", "lat": 39.4650, "lon": -0.3960, "area_m2": 12000},
        {"nombre": "Jardins Aiora", "lat": 39.4690, "lon": -0.3530, "area_m2": 8000},
    ]
    df = pd.DataFrame(parques)
    df.to_csv(os.path.join(DATA_DIR, "zonas_verdes.csv"), index=False)
    print(f"✅ zonas_verdes.csv — {len(df)} filas")
    return df


def generar_carril_bici():
    """Tramos de carril bici"""
    rows = []
    tramos = [
        ("Turia Norte", 39.4780, -0.3900, 39.4820, -0.3700, 2100),
        ("Turia Sur", 39.4720, -0.3900, 39.4750, -0.3600, 3200),
        ("Av. Blasco Ibáñez", 39.4800, -0.3720, 39.4790, -0.3480, 1800),
        ("C. Colón", 39.4680, -0.3810, 39.4660, -0.3700, 900),
        ("Av. del Port", 39.4650, -0.3650, 39.4590, -0.3400, 2500),
        ("Ronda Nord", 39.4950, -0.4000, 39.4920, -0.3600, 4200),
        ("Av. Constitució", 39.4580, -0.3850, 39.4530, -0.3750, 1100),
        ("Passeig Marítim", 39.4600, -0.3350, 39.4560, -0.3200, 2800),
    ]
    for nombre, lat1, lon1, lat2, lon2, longitud in tramos:
        rows.append({
            "nombre": nombre,
            "lat_inicio": lat1, "lon_inicio": lon1,
            "lat_fin": lat2, "lon_fin": lon2,
            "lat": (lat1 + lat2) / 2,
            "lon": (lon1 + lon2) / 2,
            "longitud_m": longitud
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA_DIR, "carril_bici.csv"), index=False)
    print(f"✅ carril_bici.csv — {len(df)} filas")
    return df


def generar_todos():
    print("Generando datos sintéticos de Valencia...\n")
    generar_trafico()
    generar_aire()
    generar_zonas_verdes()
    generar_carril_bici()
    print("\n✅ Todos los datos generados en la carpeta data/")


if __name__ == "__main__":
    generar_todos()