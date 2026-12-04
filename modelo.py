import numpy as np
import pandas as pd
from scipy.stats import linregress, t

MESES = pd.period_range("2022-09", "2026-08", freq="M")
COLUMNAS_BASE = {"X_variacion_FIX_rezago_3_pct": "X", "Y_inflacion_mensual_pct": "Y"}
CAMPOS = ["tipo_cambio", "indice_mercancias"]


def plantilla():
    tabla = pd.DataFrame({"fecha": MESES.astype(str)})
    for campo in CAMPOS:
        tabla[campo] = np.nan
    return tabla


def ejemplo():
    tabla = plantilla()
    azar = np.random.default_rng(17)
    cambio = azar.normal(0, 1.6, len(tabla))
    inflacion = 0.3 + 0.1 * np.roll(cambio, 3) + azar.normal(0, 0.3, len(tabla))
    tabla["tipo_cambio"] = 18 * np.cumprod(1 + cambio / 100)
    tabla["indice_mercancias"] = 120 * np.cumprod(1 + inflacion / 100)
    return tabla


def preparar(tabla):
    procesada = set(COLUMNAS_BASE).issubset(tabla.columns)
    campos = list(COLUMNAS_BASE) if procesada else CAMPOS
    if not {"fecha", *campos}.issubset(tabla.columns):
        raise ValueError("Sube la base de regresión o el CSV de niveles originales.")
    fechas = tabla.fecha.astype(str).str.strip()
    if not fechas.str.fullmatch(r"\d{4}-(0[1-9]|1[0-2])").all():
        raise ValueError("Escribe los meses con el formato AAAA-MM, por ejemplo 2023-01.")
    tabla = tabla.copy()
    tabla.index = fechas
    if tabla.index.has_duplicates:
        raise ValueError("Hay meses repetidos. Deja una sola fila por mes.")
    meses = (MESES[4:] if procesada else MESES).astype(str)
    faltan = meses.difference(tabla.index)
    if len(faltan):
        raise ValueError("Faltan estos meses: " + ", ".join(faltan))
    tabla = tabla.loc[meses]
    for campo in campos:
        serie = tabla[campo].astype(str).str.strip().str.replace(",", ".", regex=False)
        tabla[campo] = pd.to_numeric(serie, errors="coerce")
        requeridos = tabla.index >= "2022-12" if campo == "indice_mercancias" else slice(None)
        valores = tabla.loc[requeridos, campo]
        mal = ~np.isfinite(valores) if procesada else (~np.isfinite(valores)) | (valores <= 0)
        if mal.any():
            raise ValueError(f"Revisa {campo} en {', '.join(valores.index[mal])}. Revisa que el dato sea numérico y que los niveles sean mayores que cero.")
    if procesada:
        return tabla.assign(**{destino: tabla[origen] for origen, destino in COLUMNAS_BASE.items()})
    tasas = tabla[CAMPOS].pct_change(fill_method=None).mul(100)
    return tabla.assign(X=tasas.tipo_cambio.shift(3), Y=tasas.indice_mercancias).iloc[4:].copy()


def estimar(datos):
    if any(np.ptp(datos[col]) < 1e-10 for col in ["X", "Y"]):
        raise ValueError("Una de las dos tasas es constante. Revisa si copiaste el mismo cambio en todos los meses.")
    r = linregress(datos.X, datos.Y)
    if abs(r.rvalue) >= 1 - 1e-14:
        raise ValueError("El ajuste es prácticamente perfecto. Revisa si duplicaste una serie. Los valores p usuales no son fiables aquí.")
    critico = t.ppf(0.975, len(datos) - 2)
    tabla = pd.DataFrame({"Parámetro": ["Constante", "Pendiente"], "Estimación": [r.intercept, r.slope],
                          "Error estándar": [r.intercept_stderr, r.stderr]})
    tabla["t"] = tabla["Estimación"] / tabla["Error estándar"]
    tabla["Valor p"] = 2 * t.sf(abs(tabla["t"]), len(datos) - 2)
    tabla["IC 95% inferior"] = tabla["Estimación"] - critico * tabla["Error estándar"]
    tabla["IC 95% superior"] = tabla["Estimación"] + critico * tabla["Error estándar"]
    return tabla, r.rvalue ** 2
