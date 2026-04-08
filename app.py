import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# Configuración de la página
st.set_page_config(page_title="Hand's on Burger - Inventario", layout="wide")

# --- LÓGICA DE NAVEGACIÓN ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

def login():
    st.sidebar.title("Acceso al Sistema")
    user = st.sidebar.text_input("Usuario")
    password = st.sidebar.text_input("Contraseña", type="password")
    if st.sidebar.button("Iniciar sesión"):
        if user == "admin" and password == "1234": # Ejemplo simple
            st.session_state['logged_in'] = True
            st.rerun()
        else:
            st.sidebar.error("Credenciales incorrectas")

# --- INTERFAZ PRINCIPAL ---
if not st.session_state['logged_in']:
    st.title("🍔 Hand's on Burger")
    st.subheader("Sistema de Control de Inventarios")
    login()
else:
    menu = ["Inicio", "Registro de Productos", "Movimientos", "Consulta", "Análisis", "Formato A3", "Manual"]
    choice = st.sidebar.selectbox("Menú Principal", menu)

    if choice == "Inicio":
        st.title("Bienvenido al Panel de Control")
        st.info("Seleccione una opción en el menú lateral para comenzar.")

    elif choice == "Registro de Productos":
        st.header("📦 Registro de Nuevos Insumos")
        col1, col2 = st.columns(2)
        with col1:
            tipo = st.selectbox("Tipo", ["Materia Prima", "Producto Terminado"])
            nombre = st.text_input("Nombre del Producto")
        with col2:
            stock = st.number_input("Stock Inicial", min_value=0)
            unidad = st.selectbox("Unidad", ["Kg", "Unidades", "Litros", "Paquetes"])
        
        if st.button("Agregar al Inventario"):
            st.success(f"Producto {nombre} registrado correctamente.")

    elif choice == "Movimientos":
        st.header("🔄 Movimientos de Inventario")
        producto = st.selectbox("Seleccionar Producto", ["Pan brioche", "Carne Angus", "Queso Cheddar"])
        tipo_mov = st.radio("Tipo de Movimiento", ["Entrada", "Salida"])
        cantidad = st.number_input("Cantidad", min_value=1)
        fecha = st.date_input("Fecha", datetime.now())
        if st.button("Registrar Movimiento"):
            st.info(f"Registrada {tipo_mov} de {cantidad} {producto}")

    elif choice == "Consulta":
        st.header("📊 Consulta en Tiempo Real")
        # Ejemplo de tabla
        data = {
            "Producto": ["Carne", "Pan", "Queso"],
            "Stock": [50, 10, 5],
            "Categoría": ["Materia Prima", "Materia Prima", "Materia Prima"]
        }
        df = pd.DataFrame(data)
        st.table(df)
        
        # Alertas de Stock Bajo
        st.subheader("⚠️ Alertas de Stock Crítico")
        bajo_stock = df[df['Stock'] < 15]
        st.warning(f"Hay {len(bajo_stock)} productos con stock bajo.")

    elif choice == "Análisis":
        st.header("📈 Análisis de Demanda")
        # Gráfico de barras simple
        fig = px.bar(x=["Burger Clásica", "Burger Especial", "Papas"], y=[120, 85, 200], 
                     labels={'x': 'Productos', 'y': 'Ventas'}, title="Productos más vendidos")
        st.plotly_chart(fig)

    elif choice == "Formato A3":
        st.header("📑 Control Visual - Formato A3")
        st.markdown("""
        **1. Análisis de Problemas:** Diferencia entre inventario físico y digital.
        **2. Causas Raíz:** Falta de registro inmediato en horas pico.
        **3. Indicadores:** Precisión del inventario actual: 95%.
        """)

    if st.sidebar.button("Cerrar Sesión"):
        st.session_state['logged_in'] = False
        st.rerun()