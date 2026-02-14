import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta

# Configuración de página para móviles
st.set_page_config(page_title="Parking Control", layout="centered")


def crear_db():
    conn = sqlite3.connect('parking.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS clientes
                 (
                     id
                     INTEGER
                     PRIMARY
                     KEY
                     AUTOINCREMENT,
                     nombre
                     TEXT,
                     placa
                     TEXT,
                     monto
                     REAL,
                     vencimiento
                     DATE,
                     estado
                     TEXT
                 )''')
    conn.commit()
    conn.close()


crear_db()

st.title("🚗 Control Parking")

# Tabs para mejor navegación en celular
tab1, tab2 = st.tabs(["➕ Registro", "📋 Listado"])

with tab1:
    st.subheader("Nuevo Cliente")
    with st.form("form_registro", clear_on_submit=True):
        nombre = st.text_input("Nombre")
        placa = st.text_input("Placa/Patente")
        monto = st.number_input("Monto $", min_value=0)
        fecha_pago = st.date_input("Fecha de hoy", datetime.now())

        btn_guardar = st.form_submit_button("GUARDAR EN BASE DE DATOS")

        if btn_guardar:
            vencimiento = fecha_pago + timedelta(days=30)
            conn = sqlite3.connect('parking.db')
            c = conn.cursor()
            c.execute("INSERT INTO clientes (nombre, placa, monto, vencimiento, estado) VALUES (?,?,?,?,?)",
                      (nombre, placa, monto, vencimiento, "Activo"))
            conn.commit()
            conn.close()
            st.success("✅ ¡Guardado!")

with tab2:
    st.subheader("Estado de Pagos")
    conn = sqlite3.connect('parking.db')
    df = pd.read_sql_query("SELECT nombre, placa, vencimiento FROM clientes", conn)
    conn.close()

    if not df.empty:
        hoy = datetime.now().date()
        df['vencimiento'] = pd.to_datetime(df['vencimiento']).dt.date

        for index, row in df.iterrows():
            color = "🔴" if row['vencimiento'] < hoy else "🟢"
            st.warning(f"{color} **{row['placa']}** - {row['nombre']}\nVence: {row['vencimiento']}")
            st.divider()
    else:
        st.info("No hay registros.")