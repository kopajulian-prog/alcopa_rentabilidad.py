# alcopa_rentabilidad.py
import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd

st.title("Analizador de Rentabilidad - Alcopa Auction")

# Configuración predefinida
MARGEN_GANANCIA_MIN = 1500
MARGEN_GANANCIA_MAX = 2000
GASTOS_ESTIMADOS = 1000
PRESUPUESTO_MAX = 10000

st.write(f"Margen de ganancia: {MARGEN_GANANCIA_MIN}-{MARGEN_GANANCIA_MAX}€")
st.write(f"Gastos estimados por coche: hasta {GASTOS_ESTIMADOS}€")
st.write(f"Presupuesto máximo de compra: {PRESUPUESTO_MAX}€")

url_subasta = st.text_input("URL de la subasta de Alcopa Auction:")

if st.button("Analizar ofertas"):
    if not url_subasta:
        st.warning("Por favor, ingresa la URL de la subasta.")
    else:
        st.info("Analizando ofertas...")
        try:
            response = requests.get(url_subasta)
            soup = BeautifulSoup(response.text, "html.parser")

            coches_data = []

            # Ajusta los selectores según la página real
            ofertas_html = soup.find_all("div", class_="oferta")  # ejemplo

            for oferta in ofertas_html:
                try:
                    modelo = oferta.find("span", class_="modelo").text.strip()
                    precio_venta = float(
                        oferta.find("span", class_="precio")
                        .text.replace("€", "")
                        .replace(",", "")
                        .strip()
                    )
                    año = oferta.find("span", class_="año").text.strip() if oferta.find("span", class_="año") else "N/A"

                    # Calculamos el precio máximo de compra
                    precio_max = precio_venta - (GASTOS_ESTIMADOS + MARGEN_GANANCIA_MIN)
                    rentable = "Sí" if precio_max >= precio_venta and precio_venta <= PRESUPUESTO_MAX else "No"

                    coches_data.append(
                        {
                            "Modelo": modelo,
                            "Año": año,
                            "Precio Venta": precio_venta,
                            "Precio Máx Compra": precio_max,
                            "Rentable": rentable,
                        }
                    )
                except:
                    continue

            df = pd.DataFrame(coches_data)
            st.success(f"Análisis completado: {len(df)} ofertas encontradas")
            st.dataframe(df)

            # Botón para descargar CSV
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Descargar resultados CSV",
                data=csv,
                file_name="coches_rentables.csv",
                mime="text/csv",
            )
        except Exception as e:
            st.error(f"Error al analizar la subasta: {e}")
