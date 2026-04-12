import streamlit as st
import pandas as pd
import sqlite3
from fpdf import FPDF

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Hand's on Burger - Pro", layout="wide", page_icon="🍔")

# --- FUNCIONES DE BASE DE DATOS ---
def conectar_db():
    return sqlite3.connect('burger_data.db', check_same_thread=False)

def inicializar_tabla():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS productos 
                      (nombre TEXT, tipo TEXT, stock REAL, unidad TEXT)''')
    conn.commit()
    conn.close()

inicializar_tabla()

# --- FUNCIONES PARA GENERAR PDF ---
def generar_pdf_inventario(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Reporte de Inventario - Hand's on Burger", ln=True, align='C')
    pdf.ln(10)
    
    # Tabla de datos
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(60, 10, "Producto", 1)
    pdf.cell(50, 10, "Tipo", 1)
    pdf.cell(30, 10, "Cant.", 1)
    pdf.cell(30, 10, "Unidad", 1)
    pdf.ln()
    
    pdf.set_font("Arial", size=11)
    for _, row in df.iterrows():
        pdf.cell(60, 10, str(row['nombre']), 1)
        pdf.cell(50, 10, str(row['tipo']), 1)
        pdf.cell(30, 10, str(row['stock']), 1)
        pdf.cell(30, 10, str(row['unidad']), 1)
        pdf.ln()
    
    # Resumen por categorías
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Resumen por Categorías:", ln=True)
    pdf.set_font("Arial", size=12)
    resumen = df.groupby('tipo')['stock'].sum()
    for cat, total in resumen.items():
        pdf.cell(0, 10, f"- Total {cat}: {total}", ln=True)
        
    return pdf.output(dest='S').encode('latin-1')

def generar_pdf_a3():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 18)
    pdf.cell(200, 15, txt="Informe Estratégico A3 - Mejora Continua", ln=True, align='C')
    pdf.ln(10)
    
    secciones = [
        ("1. Contexto", "Optimización del flujo de insumos para reducir mermas operativas en Hand's on Burger."),
        ("2. Situación Actual", "Pérdidas detectadas por falta de control digital y errores en registros manuales."),
        ("3. Análisis de Causa Raíz", "- Hombre: Falta de pesaje exacto.\n- Método: Uso de papel.\n- Máquina: Sin software centralizado."),
        ("4. Plan de Acción", "Implementación de control digital y auditoría semanal de stock mediante esta App.")
    ]
    
    for titulo, contenido in secciones:
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, titulo, ln=True)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 8, contenido)
        pdf.ln(5)
    return pdf.output(dest='S').encode('latin-1')

def generar_pdf_manual():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Manual de Operación - Hand's on Burger", ln=True, align='C')
    pdf.ln(10)
    instrucciones = [
        ("Registro", "Vaya a 'Registro' cada vez que llegue mercancía. Ingrese nombre, tipo, cantidad y unidad."),
        ("Inventario", "Consulte el stock real antes de iniciar el turno y descargue el PDF para pedidos."),
        ("A3", "Use esta sección para reportar y analizar fallas en el proceso de inventario.")
    ]
    for tit, desc in instrucciones:
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, tit, ln=True)
        pdf.set_font("Arial", size=11)
        pdf.multi_cell(0, 8, desc)
        pdf.ln(4)
    return pdf.output(dest='S').encode('latin-1')

# --- LÓGICA DE SESIÓN (LOGIN) ---
if 'autenticado' not in st.session_state:
    st.session_state['autenticado'] = False

if not st.session_state['autenticado']:
    st.title("🍔 Acceso Hand's on Burger")
    u = st.text_input("Usuario")
    p = st.text_input("Contraseña", type="password")
    if st.button("Ingresar"):
        if u == "admin" and p == "burger2026":
            st.session_state['autenticado'] = True
            st.rerun()
        else:
            st.error("Credenciales incorrectas")
else:
    # --- MENÚ ---
    st.sidebar.title("🍔 Menú Principal")
    menu = st.sidebar.radio("Navegación", ["📊 Inventario", "📝 Registro", "📉 Formato A3", "📖 Manual"])
    if st.sidebar.button("Salir"):
        st.session_state['autenticado'] = False
        st.rerun()

    # --- SECCIONES ---
    if menu == "📊 Inventario":
        st.header("📊 Stock de la Hamburguesería")
        conn = conectar_db()
        df = pd.read_sql_query("SELECT * FROM productos", conn)
        conn.close()
        if df.empty:
            st.info("Aún no hay productos. Ve a la sección de Registro.")
        else:
            st.dataframe(df, use_container_width=True)
            st.download_button("📥 Descargar Reporte PDF", data=generar_pdf_inventario(df), file_name="inventario_burger.pdf")

    elif menu == "📝 Registro":
        st.header("📝 Cargar Insumos")
        with st.form("form_reg"):
            nom = st.text_input("Nombre del Insumo (Ej: Carne)")
            cat = st.selectbox("Categoría", ["Materia Prima", "Bebidas", "Empaques", "Limpieza"])
            can = st.number_input("Cantidad", min_value=0.0)
            uni = st.selectbox("Unidad de Medida", ["Gramos", "Kilogramos", "Unidades", "Litros"])
            if st.form_submit_button("Registrar en Base de Datos"):
                conn = conectar_db()
                conn.execute("INSERT INTO productos VALUES (?,?,?,?)", (nom, cat, can, uni))
                conn.commit()
                conn.close()
                st.success(f"¡{nom} registrado correctamente!")

    elif menu == "📉 Formato A3":
        st.header("📉 Análisis de Mejora A3")
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Problema Detectado")
            st.error("Desperdicio de insumos por falta de medición digital.")
        with col2:
            st.subheader("Meta de Ingeniería")
            st.success("Controlar el 100% del stock mediante esta plataforma.")
        st.download_button("📥 Exportar Informe A3", data=generar_pdf_a3(), file_name="A3_burger.pdf")

    elif menu == "📖 Manual":
        st.header("📖 Manual de Usuario")
        st.write("Guía rápida para el uso del sistema de inventario digital.")
        st.download_button("📥 Descargar Manual Completo", data=generar_pdf_manual(), file_name="manual_burger.pdf")