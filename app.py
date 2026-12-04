import csv
import io

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from modelo import ejemplo, estimar, plantilla, preparar

st.set_page_config(page_title="Del dólar a los precios", page_icon="📊")
st.title("Del dólar a los precios")
st.write("¿En qué medida las variaciones del tipo de cambio peso-dólar se trasladan a la inflación de mercancías en México entre enero de 2023 y agosto de 2026?")
st.header("1 · Elige tus datos")
modo = st.radio("Origen", ["Practicar con datos inventados", "Usar mi archivo CSV"])
st.download_button("Descargar plantilla vacía", plantilla().to_csv(index=False).encode("utf-8-sig"),
                   "plantilla_mensual.csv", "text/csv")
if modo.startswith("Practicar"):
    base = ejemplo()
    st.info("Datos inventados para aprender. Sustitúyelos por tus series oficiales para el proyecto.")
else:
    st.write("Sube Base_regresion_FIX_rezago_3.csv o el CSV de niveles originales. Si llenas la plantilla, usa el FIX desde septiembre de 2022 y el índice de mercancías desde diciembre de 2022.")
    archivo = st.file_uploader("Sube el archivo CSV", type="csv")
    if archivo is None:
        st.stop()
    try:
        base = pd.read_csv(archivo, sep=None, engine="python", encoding="utf-8-sig")
    except (ValueError, UnicodeError, csv.Error):
        st.error("Guarda la plantilla como CSV UTF-8 y vuelve a subirla.")
        st.stop()

try:
    datos = preparar(base)
    coefs, r2 = estimar(datos)
except ValueError as error:
    st.error(str(error))
    st.stop()

a, b = coefs["Estimación"]
pa, pb = coefs["Valor p"]
datos["Y estimada"] = a + b * datos.X
datos["Residuo"] = datos.Y - datos["Y estimada"]
st.header("2 · Mira cuánto cambió cada variable")
st.write("Y mide la inflación mensual de mercancías. X usa la variación mensual del FIX de tres meses antes. Por ejemplo, para enero de 2023, X compara octubre con septiembre de 2022.")
st.dataframe(datos)
st.header("3 · Lee el resultado")
ecuacion = f"Y estimada = {a:.4f} {b:+.4f} × X"
st.code(ecuacion)
direccion = "mayor" if b >= 0 else "menor"
lectura = (f"Por cada punto porcentual adicional en la variación del FIX tres meses antes, "
           f"la recta estima una inflación de mercancías {abs(b):.4f} puntos porcentuales {direccion} en ese mes.")
st.write(lectura)
ajuste = f"El modelo recoge el {100*r2:.1f}% de la variación observada en la inflación mensual durante estos {len(datos)} meses."
st.write(ajuste)
st.subheader("Tabla 1. ¿Qué dicen los valores p?")
st.dataframe(coefs.style.format({c: "{:.4g}" for c in coefs.columns[1:]}))
st.write("Imagina que el dólar y los precios no tienen una relación lineal. Aun así, los puntos podrían formar una línea inclinada por casualidad. El valor p de la pendiente pregunta qué tan raro sería ver una señal igual de fuerte o más fuerte bajo esa idea y los supuestos del modelo.")


def lectura_p(nombre, p):
    texto = "hay evidencia de que difiere de cero" if p < 0.05 else "los datos no dan evidencia suficiente para distinguirlo de cero"
    return f"{nombre} (p = {p:.4g}): {texto} al nivel del 5%."


prueba_b = lectura_p("Coeficiente de la pendiente", pb)
prueba_a = lectura_p("Término constante", pa)
st.write(prueba_b)
st.write(f"Si la variación del FIX tres meses antes fuera cero, la recta estima una inflación de {a:.4f}%. {prueba_a}")
limite = ("La pendiente mide una asociación con el cambio del FIX de tres meses antes. Otros factores también pueden mover los precios "
          "y el ajuste puede tardar varios meses. Los valores p y los intervalos son los clásicos de MCO "
          "y pueden ser imprecisos si los errores de meses cercanos se parecen o cambia su variabilidad.")
st.caption(limite)
st.subheader("Prueba un cambio del dólar")
escenario = st.number_input("¿Cuánto cambió el FIX tres meses antes? (%)", value=1.0, step=0.5)
st.write(f"Inflación estimada: {a+b*escenario:.3f}%. Diferencia frente a un dólar sin cambio: {b*escenario:+.3f} puntos porcentuales.")
if not datos.X.min() <= escenario <= datos.X.max():
    st.caption("Este escenario queda fuera del rango observado.")
st.subheader("Gráfica 1. Cambio del dólar e inflación de mercancías")
fig, ax = plt.subplots(figsize=(7, 4))
ax.scatter(datos.X, datos.Y, color="#087978", alpha=.75)
orden = datos.sort_values("X")
ax.plot(orden.X, orden["Y estimada"], color="#a04721")
ax.set(xlabel="Cambio mensual del FIX tres meses antes (%)", ylabel="Inflación mensual de mercancías (%)")
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)
st.caption("Cada punto representa un mes. La línea muestra la inflación estimada para cada cambio del dólar.")
st.header("4 · Residuos por mes")
st.write("Residuo = inflación observada − inflación estimada. Un residuo positivo indica que la inflación superó la estimación. Uno negativo indica que quedó por debajo.")
residuos = datos[["Y", "Y estimada", "Residuo"]].rename(columns={
    "Y": "Observada (%)", "Y estimada": "Estimada (%)", "Residuo": "Residuo (puntos porcentuales)"
})
errores = datos["Residuo"].sort_index()
suma_cuadrados = errores.pow(2).sum()
dw = errores.diff().pow(2).sum() / suma_cuadrados if suma_cuadrados > 0 else None
st.metric("Estadístico de Durbin–Watson", f"{dw:.2f}" if dw is not None else "Indefinido")
st.caption("Compara los residuos de meses consecutivos. La escala va de 0 a 4. Cerca de 2 hay poca señal de autocorrelación de primer orden. Hacia 0, los errores tienden a parecerse de un mes al siguiente. Hacia 4, tienden a alternar de signo. Esta lectura es orientativa.")
st.dataframe(residuos.style.format("{:.4f}"))
st.subheader("Gráfica 2. Residuos mensuales")
fig, ax = plt.subplots(figsize=(8, 3))
fechas = pd.to_datetime(residuos.index)
ax.axhline(0, color="gray", linewidth=1)
ax.plot(fechas, datos["Residuo"], marker="o", markersize=3, color="#087978")
ax.set(ylabel="Residuo (puntos porcentuales)", xlabel="Mes")
fig.autofmt_xdate()
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)
st.header("5 · Descarga los resultados")
resumen = pd.DataFrame({"Resumen": [modo, "Enero 2023 a agosto 2026", ecuacion, lectura, ajuste, prueba_b, prueba_a, limite]})
salida = io.BytesIO()
with pd.ExcelWriter(salida, engine="xlsxwriter", engine_kwargs={"options":{"strings_to_formulas":False, "strings_to_urls":False}}) as writer:
    resumen.to_excel(writer, sheet_name="Lectura", index=False)
    coefs.to_excel(writer, sheet_name="Coeficientes", index=False)
    datos.to_excel(writer, sheet_name="Meses", index_label="fecha")
    residuos.to_excel(writer, sheet_name="Residuos", index_label="Mes")
    writer.sheets["Residuos"].set_column("A:D", 27)
    hoja_residuos = writer.sheets["Residuos"]
    hoja_residuos.write("F1", "Durbin–Watson")
    hoja_residuos.write("F2", dw if dw is not None else "Indefinido")
    hoja_residuos.set_column("F:F", 20)
    base.to_excel(writer, sheet_name="Archivo de entrada", index=False)
    writer.sheets["Lectura"].set_column("A:A", 95, writer.book.add_format({"text_wrap": True}))
nombre = "practica_inventada" if modo.startswith("Practicar") else "resultados_mco"
st.download_button("Descargar resultados en Excel", salida.getvalue(), nombre+".xlsx",
                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
