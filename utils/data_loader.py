import pandas as pd
import xml.etree.ElementTree as ET
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def _cache(name):
    os.makedirs(DATA_DIR, exist_ok=True)
    return os.path.join(DATA_DIR, f"{name}.csv")


def _parse_xml(filepath, campos):
    """Parsea un XML WFS local y devuelve DataFrame."""
    tree = ET.parse(filepath)
    root = tree.getroot()

    rows = []
    for member in root.iter():
        if "featureMember" not in member.tag:
            continue
        for feature in member:
            row = {}
            for elem in feature:
                local = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
                if local in campos and elem.text:
                    row[local] = elem.text.strip()
                # coordenadas geometría
                if local == "the_geom" or local == "geom":
                    for pos in elem.iter():
                        if "pos" in pos.tag and pos.text:
                            coords = pos.text.strip().split()
                            if len(coords) >= 2:
                                row["x"] = float(coords[0])
                                row["y"] = float(coords[1])
            if row:
                rows.append(row)
    return pd.DataFrame(rows)


def _utm_to_latlon(df):
    """Convierte coordenadas UTM ETRS89 zona 30N (EPSG:25830) a lat/lon."""
    try:
        from pyproj import Transformer
        transformer = Transformer.from_crs("EPSG:25830", "EPSG:4326", always_xy=True)
        lons, lats = transformer.transform(df["x"].values, df["y"].values)
        df["lon"] = lons
        df["lat"] = lats
    except Exception:
        # Aproximación para Valencia si pyproj falla
        df["lat"] = (df["y"] - 4370000) / 111320 + 39.47
        df["lon"] = (df["x"] - 725000) / (111320 * 0.731) - 0.376
    return df


def load_trafico(force=False):
    path = _cache("trafico")
    if os.path.exists(path) and not force:
        return pd.read_csv(path)
    xml_path = os.path.join(DATA_DIR, "trafico.xml")
    if not os.path.exists(xml_path):
        raise FileNotFoundError("No se encontró data/trafico.xml")
    print("Procesando tráfico...")
    campos = {"gid", "idpm", "ih", "angulo", "fecha_actualizacion"}
    df = _parse_xml(xml_path, campos)
    df = _utm_to_latlon(df)
    df["ih"] = pd.to_numeric(df.get("ih", 0), errors="coerce").fillna(0)
    df.to_csv(path, index=False)
    print(f"  → {len(df)} puntos de medida de tráfico")
    return df


def load_bicis(force=False):
    path = _cache("bicis")
    if os.path.exists(path) and not force:
        return pd.read_csv(path)
    xml_path = os.path.join(DATA_DIR, "bicis.xml")
    if not os.path.exists(xml_path):
        raise FileNotFoundError("No se encontró data/bicis.xml")
    print("Procesando bicis...")
    campos = {"gid", "idpm", "ih"}
    df = _parse_xml(xml_path, campos)
    df = _utm_to_latlon(df)
    df["ih"] = pd.to_numeric(df.get("ih", 0), errors="coerce").fillna(0)
    df.to_csv(path, index=False)
    print(f"  → {len(df)} puntos de medida de bici")
    return df


def load_zonas_verdes():
    path = _cache("zonas_verdes")
    if os.path.exists(path):
        return pd.read_csv(path)
    # Buscar CSV descargado manualmente
    for f in os.listdir(DATA_DIR):
        if any(k in f.lower() for k in ["jard", "verde", "garden", "green"]):
            df = pd.read_csv(os.path.join(DATA_DIR, f))
            df.to_csv(path, index=False)
            return df
    raise FileNotFoundError("No se encontró el CSV de zonas verdes en data/")


def load_zonas_verdes_con_coords():
    """Carga zonas verdes y añade coordenadas por barrio."""
    df = load_zonas_verdes()
    from utils.barrios_coords import get_coords
    coords = df["barrio"].apply(lambda b: pd.Series(get_coords(b), index=["lat", "lon"]))
    # Añadir pequeño offset aleatorio para no superponer puntos del mismo barrio
    import numpy as np
    np.random.seed(42)
    coords["lat"] += np.random.uniform(-0.002, 0.002, len(coords))
    coords["lon"] += np.random.uniform(-0.002, 0.002, len(coords))
    return pd.concat([df, coords], axis=1)