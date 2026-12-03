# Del dólar a los precios
## Abre tu calculadora
1. Descomprime el ZIP. En GitHub crea un repositorio llamado calculadora-mco.
2. Sube app.py, modelo.py y requirements.txt al nivel principal con Add file → Upload files → Commit changes.
3. En https://share.streamlit.io crea una app desde ese repositorio. Elige la rama donde subiste los archivos, escribe app.py como archivo principal y pulsa Deploy.
4. Abre la app en modo práctica. Cambia el escenario de 0 a 1 y compara las dos estimaciones. La diferencia es la pendiente.
5. Si prefieres ejecutarla en tu computadora, instala Python 3.12 y abre una terminal dentro de la carpeta descomprimida. Ejecuta estos comandos por separado:
   
   python3 -m pip install -r requirements.txt
   
   python3 -m streamlit run app.py
   
   En Windows puedes sustituir python3 por py.
## Llena la plantilla
Descarga la plantilla vacía desde la app. En Excel importa el CSV desde Datos y selecciona texto como tipo de la columna fecha para conservar AAAA-MM. Cada fila ya tiene su mes. Llena tipo_cambio con el FIX promedio mensual en pesos por dólar e indice_mercancias con el nivel del índice de mercancías subyacentes. Usa las series nacionales del mismo mes. Guarda como CSV UTF-8. La app reconoce coma o punto y coma como separador de columnas y admite el punto o la coma como separador decimal cuando el CSV está bien delimitado. No escribas símbolos de moneda, porcentajes ni separadores de miles.
   
Fuentes: Banco de México, SIE, cuadro CF86, Fecha de determinación (FIX); cuadro CP154, Mercancías.
   
https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CF86
   
https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CP154
   
Diciembre de 2022 aporta la referencia para enero. Por ejemplo, pasar de 20 a 20.40 pesos por dólar da X = 2%. Si el índice pasa de 120 a 120.60, Y = 0.5%. Estos números ilustran el cálculo. Selecciona Usar mi archivo CSV y carga tus 45 filas. Comprueba que aparezcan 44 cambios. Al guardar las fuentes para tu trabajo anota el nombre de la serie, unidad y fecha de consulta.
## Lee y descarga
La constante es la inflación mensual estimada para X = 0. La pendiente mide la diferencia estimada en inflación (puntos porcentuales) por un punto más de variación del dólar. La tabla incluye el valor p bilateral de cada parámetro bajo la hipótesis de que vale cero. Compara cada valor p con 0.05. Un valor alto deja incertidumbre y uno pequeño por sí solo no dice si el cambio es grande. R² resume el ajuste en la muestra. La regresión usa cambios del mismo mes y no identifica causalidad ni el traspaso acumulado.
   
Al final pulsa Descargar resultados en Excel. Encontrarás la interpretación, los coeficientes, las tasas mensuales, los valores ajustados, los residuos y los niveles de origen. Los resultados de práctica se identifican en la primera hoja.
   
Para estudiar el código abre modelo.py (transformaciones y MCO) y después app.py (pantalla y descarga).
