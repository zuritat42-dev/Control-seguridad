import streamlit as st
import pandas as pd
import os
from datetime import date

# --- CONFIGURACIÓN DE SEGURIDAD ---
USUARIO_ADMIN = "Asistentes de maniobra"
PASSWORD_ADMIN = "Seguridad2026"

# --- CONFIGURACIÓN DE ARCHIVOS ---
INFRACCIONES_FILE = "infracciones.csv"
OPERARIOS_FILE = "operarios.txt"
FOTOS_DIR = "fotos"

if not os.path.exists(FOTOS_DIR): 
    os.makedirs(FOTOS_DIR)

if not os.path.exists(INFRACCIONES_FILE):
    df_init = pd.DataFrame(columns=["Fecha", "Operario", "Faltas", "Descripcion", "Sancion", "Foto_Path"])
    df_init.to_csv(INFRACCIONES_FILE, index=False)

personal_lista = ["Administrador General"]
if os.path.exists(OPERARIOS_FILE):
    with open(OPERARIOS_FILE, "r", encoding="utf-8") as f:
        personal_lista = [line.strip() for line in f.readlines() if line.strip()]

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Control de Seguridad Industrial", layout="wide")

if 'autenticado' not in st.session_state:
    st.session_state['autenticado'] = False

# --- FUNCIÓN DE LOGIN ---
def login():
    st.title("Acceso al Sistema de Seguridad")
    user = st.text_input("Usuario")
    password = st.text_input("Contraseña", type="password")
    if st.button("Ingresar"):
        if user == USUARIO_ADMIN and password == PASSWORD_ADMIN:
            st.session_state['autenticado'] = True
            st.rerun()
        else:
            st.error("Credenciales incorrectas.")

# --- CUERPO DEL PROGRAMA ---
if not st.session_state['autenticado']:
    login()
else:
    st.sidebar.title("Navegación")
    if st.sidebar.button("Cerrar Sesión"):
        st.session_state['autenticado'] = False
        st.rerun()

    st.title("Sistema de Gestión de Seguridad e Higiene")
    tab_reg, tab_hist = st.tabs(["Registro de Incidencias", "Historial de Informes"])

    # REGISTRO
    with tab_reg:
        st.subheader("Formulario de Registro")
        operario = st.selectbox("Personal Involucrado", personal_lista)
        faltas = st.multiselect("Tipos de Incumplimiento", [
            "No utiliza Cuñas/Calzas", "Situacion de riesgo", "Falta de E.P.P", 
            "Uso del celular", "Comportamiento indebido", "No cumple con el punto seguro", 
            "No espera a ser asistido en la Maniobra de reversa"
        ])
        fecha = st.date_input("Fecha del Reporte", date.today())
        sancion = st.text_input("Sanción Administrativa")
        descripcion = st.text_area("Descripción Técnica de los Hechos")
        foto = st.file_uploader("Adjuntar Evidencia Fotográfica", type=["jpg", "png", "jpeg"])
        
        if st.button("Confirmar y Guardar Registro", type="primary", use_container_width=True):
            if not faltas:
                st.error("Debe seleccionar al menos una falta.")
            else:
                f_nombre = "Sin Evidencia"
                if foto:
                    f_nombre = f"{FOTOS_DIR}/{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}_{operario.replace(' ','_')}.png"
                    with open(f_nombre, "wb") as f: f.write(foto.getbuffer())
                
                nuevo_reg = pd.DataFrame([[fecha, operario, ", ".join(faltas), descripcion, sancion, f_nombre]], 
                                        columns=["Fecha", "Operario", "Faltas", "Descripcion", "Sancion", "Foto_Path"])
                nuevo_reg.to_csv(INFRACCIONES_FILE, mode='a', header=False, index=False)
                st.success("Registro almacenado exitosamente.")
                st.rerun()

    # HISTORIAL (SIN LÍMITE DE COLUMNAS / FLUJO VERTICAL)
    with tab_hist:
        st.subheader("Administración de Registros")
        try:
            datos = pd.read_csv(INFRACCIONES_FILE)
            if not datos.empty:
                filtro_op = st.selectbox("Filtrar por Personal:", ["Mostrar Todos"] + personal_lista)
                df_mostrar = datos if filtro_op == "Mostrar Todos" else datos[datos['Operario'] == filtro_op]

                for i, fila in df_mostrar.iloc[::-1].iterrows():
                    # Cada registro es un contenedor independiente
                    with st.container(border=True):
                        st.markdown(f"### Reporte: {fila['Fecha']} | {fila['Operario']}")
                        
                        st.markdown(f"**Infracción:** {fila['Faltas']}")
                        st.markdown(f"**Sanción:** {fila['Sancion']}")
                        st.write(f"**Detalles:** {fila['Descripcion']}")
                        
                        if fila['Foto_Path'] != "Sin Evidencia" and os.path.exists(str(fila['Foto_Path'])):
                            st.image(str(fila['Foto_Path']), width=300)
                        
                        if st.button(f"Eliminar este informe", key=f"btn_{i}"):
                            if fila['Foto_Path'] != "Sin Evidencia" and os.path.exists(str(fila['Foto_Path'])):
                                try: os.remove(str(fila['Foto_Path']))
                                except: pass
                            datos_actualizados = datos.drop(i)
                            datos_actualizados.to_csv(INFRACCIONES_FILE, index=False)
                            st.rerun()
            else:
                st.warning("La base de datos se encuentra vacía.")
        except Exception as e:
            st.error(f"Error al cargar el historial: {e}")