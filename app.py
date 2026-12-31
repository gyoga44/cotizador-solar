import streamlit as st
import pandas as pd
import math
from datetime import datetime
from fpdf import FPDF

# Configuración inicial de la página
st.set_page_config(
    page_title="GigaSolectric | Cotizador Solar",
    page_icon="☀️",
    layout="wide"
)

# Datos de contacto fijos
TELEFONO_WSP = "3152302347"
CORREO_CONTACTO = "gyoga44@gmail.com"

# --- BASE DE DATOS DE HSP PROMEDIO (kWh/m²/día) POR DEPARTAMENTO Y MUNICIPIO ---
# Valores aproximados de referencia basados en atlas de radiación solar (IDEAM Colombia)
HSP_COLOMBIA = {
    "Santander": {
        "Piedecuesta": 4.6,
        "Bucaramanga": 4.5,
        "Floridablanca": 4.5,
        "Girón": 4.7,
        "Socorro": 4.6,
        "San Gil": 4.6,
        "Barrancabermeja": 4.8,
        "Lebrija": 4.8,
        "Rionegro": 4.6,
        "Málaga": 4.5,
        "Vélez": 4.3,
        "Zapatoca": 4.7,
        "Otro municipio (Santander)": 4.6,
    },
    "Norte de Santander": {
        "Cúcuta": 5.0,
        "Ocaña": 4.7,
        "Pamplona": 4.2,
        "Los Patios": 4.9,
        "Villa del Rosario": 5.0,
    },
    "Antioquia": {
        "Medellín": 4.6,
        "Envigado": 4.5,
        "Bello": 4.6,
        "Rionegro": 4.3,
        "Apartadó": 4.5,
        "Caucasia": 4.8,
    },
    "Cundinamarca / Bogotá": {
        "Bogotá D.C.": 4.3,
        "Chía": 4.3,
        "Soacha": 4.4,
        "Girardot": 5.0,
        "Fusagasugá": 4.4,
        "Zipaquirá": 4.3,
    },
    "Atlántico": {
        "Barranquilla": 5.4,
        "Soledad": 5.4,
        "Sabanalarga": 5.5,
    },
    "Bolívar": {
        "Cartagena": 5.3,
        "Magangué": 5.0,
        "Turbaco": 5.2,
    },
    "Magdalena": {
        "Santa Marta": 5.5,
        "Ciénaga": 5.4,
        "Fundación": 5.1,
    },
    "La Guajira": {
        "Riohacha": 5.8,
        "Maicao": 5.9,
        "Uribia": 6.0,
    },
    "Cesar": {
        "Valledupar": 5.4,
        "Aguachica": 4.9,
    },
    "Sucre": {
        "Sincelejo": 5.2,
        "San Onofre / Rincón del Mar": 5.3,
    },
    "Córdoba": {
        "Montería": 5.0,
        "Lorica": 5.1,
    },
    "Valle del Cauca": {
        "Cali": 4.7,
        "Palmira": 4.8,
        "Buga": 4.7,
        "Buenaventura": 3.5,
    },
    "Meta": {
        "Villavicencio": 4.5,
        "Acacías": 4.5,
        "Granada": 4.6,
    },
    "Boyacá": {
        "Tunja": 4.5,
        "Duitama": 4.6,
        "Sogamoso": 4.6,
        "Chiquinquirá": 4.4,
    },
    "Tolima": {
        "Ibagué": 4.6,
        "Espinal": 5.0,
        "Melgar": 4.9,
    },
    "Huila": {
        "Neiva": 5.0,
        "Pitalito": 4.4,
        "Garzón": 4.6,
    },
}

# --- FUNCIÓN 1: PDF COMERCIAL PARA EL CLIENTE (APU COMPRIMIDO) ---
def generar_pdf_cliente(cliente, ubicacion_txt, tipo_sistema, potencia_kwp, tipo_techo, rubros, total_cop, notas_extra, vigencia_dias=15):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Encabezado azul oscuro profesional
    pdf.set_fill_color(15, 44, 89)
    pdf.rect(0, 0, 210, 36, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_xy(14, 7)
    pdf.cell(0, 9, "GigaSolectric", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_xy(14, 17)
    pdf.cell(0, 5, "Ingenieria Electrica y Soluciones en Energia Solar Fotovoltaica", ln=True)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_xy(14, 24)
    pdf.cell(0, 5, f"Tel / WhatsApp: {TELEFONO_WSP}  |  Correo: {CORREO_CONTACTO}", ln=True)

    # Fecha y referencia
    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    nro_cot = datetime.now().strftime("GS-%Y%m%d-%H%M")
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_xy(135, 9)
    pdf.cell(60, 5, f"COTIZACION Nro: {nro_cot}", align="R", ln=True)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_xy(135, 16)
    pdf.cell(60, 5, f"Fecha: {fecha_hoy}", align="R", ln=True)
    pdf.set_xy(135, 22)
    pdf.cell(60, 5, f"Validez: {vigencia_dias} dias calendario", align="R", ln=True)

    # Datos del cliente y proyecto
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(14, 44)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "1. DATOS DEL PROYECTO", ln=True)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(14, 51, 196, 51)

    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_xy(14, 54)
    cliente_txt = cliente if cliente.strip() else "Cliente Particular / Por definir"
    pdf.cell(95, 6, f"Cliente: {cliente_txt}", ln=False)
    pdf.cell(85, 6, f"Ubicacion: {ubicacion_txt}", ln=True)
    pdf.set_x(14)
    pdf.cell(95, 6, f"Sistema: {tipo_sistema}", ln=False)
    pdf.cell(85, 6, f"Capacidad Estimada: {potencia_kwp:.2f} kWp", ln=True)
    pdf.set_x(14)
    pdf.cell(180, 6, f"Tipo de cubierta / instalacion: {tipo_techo}", ln=True)

    # Tabla APU comprimido
    pdf.ln(5)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "2. RESUMEN DE INVERSION (LLAVE EN MANO)", ln=True)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(3)

    pdf.set_fill_color(232, 238, 245)
    pdf.set_text_color(15, 44, 89)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_x(14)
    pdf.cell(132, 9, "  Concepto / Alcance Tecnico", border=1, fill=True)
    pdf.cell(50, 9, "Valor Global (COP)  ", border=1, align="R", fill=True, ln=True)

    pdf.set_text_color(40, 40, 40)
    pdf.set_font("Helvetica", "", 9.1)
    for concepto, valor in rubros:
        x_ini = 14
        y_ini = pdf.get_y()
        pdf.set_xy(x_ini, y_ini)
        pdf.multi_cell(132, 6.8, f"  {concepto}", border=1)
        y_fin = pdf.get_y()
        alto_fila = y_fin - y_ini
        pdf.set_xy(x_ini + 132, y_ini)
        pdf.cell(50, alto_fila, f"${valor:,.0f}  ", border=1, align="R", ln=True)

    # Fila TOTAL destacada
    pdf.set_fill_color(15, 44, 89)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_x(14)
    pdf.cell(132, 10, "  INVERSION TOTAL ESTIMADA DEL PROYECTO", border=1, fill=True)
    pdf.cell(50, 10, f"${total_cop:,.0f} COP  ", border=1, align="R", fill=True, ln=True)

    # Notas y alcance
    pdf.set_text_color(30, 30, 30)
    pdf.ln(7)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "3. QUE INCLUYE Y CONDICIONES COMERCIALES", ln=True)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 9)
    for nota in notas_extra:
        pdf.set_x(14)
        pdf.multi_cell(182, 5.5, f"- {nota}")

    pdf.ln(4)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(0, 6, "Forma de pago sugerida:", ln=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(14)
    pdf.multi_cell(182, 5.5, "50% anticipo para inicio y adquisicion de equipos principales, 40% al avance de montaje mecanico y electrico, y 10% contra entrega y puesta en marcha. Precios sujetos a visita tecnica final y TRM vigente.")

    # Pie de página con contacto
    pdf.set_y(-22)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"GigaSolectric  |  WhatsApp: {TELEFONO_WSP}  |  {CORREO_CONTACTO}", align="C", ln=True)

    return bytes(pdf.output())


# --- FUNCIÓN 2: PDF INTERNO (PLAN DE ACTIVIDADES E INSTALACIÓN) ---
def generar_pdf_interno(cliente, ubicacion_txt, tipo_sistema, potencia_kwp, num_paneles, potencia_panel_w, tipo_techo, etapa_neg, total_cop, detalle_bateria="N/A"):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_fill_color(24, 90, 60)
    pdf.rect(0, 0, 210, 30, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(14, 7)
    pdf.cell(0, 8, "GigaSolectric - DOCUMENTO INTERNO DE OBRA", ln=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_xy(14, 17)
    pdf.cell(0, 6, f"Plan de Actividades e Instalacion  |  Etapa actual: {etapa_neg}", ln=True)

    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(14, 36)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 7, "RESUMEN TECNICO DEL PROYECTO (USO INTERNO)", ln=True)
    pdf.line(14, 43, 196, 43)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_xy(14, 46)
    pdf.cell(95, 6, f"Cliente: {cliente if cliente.strip() else 'Por definir'}", ln=False)
    pdf.cell(85, 6, f"Ubicacion: {ubicacion_txt}", ln=True)
    pdf.set_x(14)
    pdf.cell(95, 6, f"Sistema: {tipo_sistema}", ln=False)
    pdf.cell(85, 6, f"Arreglo: {num_paneles} paneles x {potencia_panel_w}W ({potencia_kwp:.2f} kWp)", ln=True)
    pdf.set_x(14)
    pdf.cell(95, 6, f"Cubierta: {tipo_techo}", ln=False)
    pdf.cell(85, 6, f"Presupuesto venta: ${total_cop:,.0f} COP", ln=True)
    if detalle_bateria != "N/A":
        pdf.set_x(14)
        pdf.cell(180, 6, f"Banco baterias: {detalle_bateria}", ln=True)

    pdf.ln(5)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 7, "LISTA DE ACTIVIDADES POR FASE DE EJECUCION", ln=True)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(2)

    fases = [
        ("FASE 1: Visita Tecnica y Diseno", [
            "[ ] Confirmar sombras en techo, orientacion e inclinacion.",
            "[ ] Inspeccionar estado de tejas/placa y estructura portante (correas/madera).",
            "[ ] Verificar tablero electrico existente, calibre de acometida y sistema puesta a tierra.",
            "[ ] Medir distancias reales de ruta DC (paneles a inversor) y ruta AC (inversor a tablero).",
            "[ ] Confirmar recepcion de anticipo (50%) antes de ordenar equipos."
        ]),
        ("FASE 2: Compras, Logistica y Alistamiento", [
            f"[ ] Adquirir {num_paneles} paneles de {potencia_panel_w}W, inversor y protecciones DC/AC.",
            f"[ ] Comprar estructura compatible con cubierta: {tipo_techo}.",
            "[ ] Alistamiento de consumibles: conectores MC4, cable FV 4/6mm2, tuberia EMT/PVC, Sikaflex.",
            "[ ] Verificar EPP completos para trabajo seguro en alturas (arnes, eslinga, casco, linea de vida)."
        ]),
        ("FASE 3: Montaje Mecanico y Cableado", [
            "[ ] Trazar y fijar anclajes garantizando impermeabilizacion (empaques EPDM / sellador).",
            "[ ] Nivelar rieles de aluminio, fijar paneles con grampas y aterrizar marcos.",
            "[ ] Canalizar cableado solar DC hasta el sitio del inversor (fresco y ventilado).",
            "[ ] Instalar tablero de protecciones DC (fusibles, breaker DC, DPS) y tablero AC.",
            "[ ] Instalar y conectar inversor (y banco de baterias si aplica Off-Grid)."
        ]),
        ("FASE 4: Pruebas, Puesta en Marcha y Cierre", [
            "[ ] Medir voltaje de circuito abierto (Voc) y polaridad de cada string antes de energizar.",
            "[ ] Configurar parametros de red/bateria y vincular monitoreo por app/Wi-Fi.",
            "[ ] Entregar al cliente manual basico de operacion y limpieza de paneles.",
            "[ ] Firmar acta de entrega y recibir saldo final (10%)."
        ])
    ]

    if "On-Grid" in tipo_sistema:
        fases.append(("FASE 5: Tramite ESSA y Certificacion RETIE", [
            "[ ] Radicar solicitud de disponibilidad y conexion en plataforma ESSA.",
            "[ ] Recopilar certificados de conformidad de producto RETIE de paneles e inversor.",
            "[ ] Coordinar inspeccion RETIE con organismo acreditado y cerrar hallazgos si existen.",
            "[ ] Gestionar instalacion de medidor bidireccional y contrato AGPE."
        ]))

    pdf.set_font("Helvetica", "", 9)
    for titulo_fase, tareas in fases:
        pdf.ln(2)
        pdf.set_x(14)
        pdf.set_fill_color(235, 243, 238)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.cell(182, 7, f"  {titulo_fase}", fill=True, ln=True)
        pdf.set_font("Helvetica", "", 8.8)
        for t in tareas:
            pdf.set_x(16)
            pdf.multi_cell(178, 5, t)

    pdf.set_y(-18)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"Documento de uso interno - GigaSolectric ({TELEFONO_WSP} | {CORREO_CONTACTO})", align="C", ln=True)

    return bytes(pdf.output())


# --- ENCABEZADO / MARCA ---
st.title("☀️ GigaSolectric")
st.markdown(f"### Cotizador de Sistemas Solares Fotovoltaicos  |  📱 {TELEFONO_WSP}  |  ✉️ {CORREO_CONTACTO}")
st.markdown("Cálculo automático de **HSP por municipio**, ajuste por tipo de cubierta, **PDF Cliente** y **PDF Interno de Obra**.")
st.divider()

# --- BARRA LATERAL: CONFIGURACIÓN DE PRECIOS UNITARIOS (COP) ---
st.sidebar.markdown("## ⚡ GigaSolectric")
st.sidebar.header("⚙️ Ajuste de Precios (COP)")
st.sidebar.caption("Valores de venta unitarios (incluyen tu margen). Ajústalos según tus proveedores:")

precio_watt_panel = st.sidebar.number_input("Precio por Wp (Paneles)", value=1450, step=50)
potencia_panel_w = st.sidebar.selectbox("Potencia comercial del panel (W)", [450, 500, 550, 580, 600], index=3)
precio_watt_inversor_ongrid = st.sidebar.number_input("Inversor On-Grid ($/W)", value=1100, step=50)
precio_watt_inversor_offgrid = st.sidebar.number_input("Inversor Híbrido/Off-Grid ($/W)", value=1600, step=50)
precio_bos_base_por_wp = st.sidebar.number_input("Estructuras/cables base ($/Wp)", value=750, step=50)
precio_mano_obra_por_wp = st.sidebar.number_input("Mano de obra e ingeniería ($/Wp)", value=850, step=50)
costo_tramite_essa_retie = st.sidebar.number_input("Trámites ESSA + RETIE ($)", value=3500000, step=200000)

st.sidebar.divider()
st.sidebar.subheader("🔋 Baterías (COP por kWh nominal)")
costo_kwh_plomo = st.sidebar.number_input("Plomo-Ácido ($/kWh)", value=750000, step=50000)
costo_kwh_gel = st.sidebar.number_input("GEL / AGM ($/kWh)", value=900000, step=50000)
costo_kwh_litio = st.sidebar.number_input("Litio LiFePO4 ($/kWh)", value=1250000, step=50000)

# --- PANEL DE ENTRADA: DATOS DEL CLIENTE Y UBICACIÓN ---
st.subheader("1. Datos del Cliente y Ubicación (Cálculo automático de HSP)")
c_cli1, c_cli2, c_cli3 = st.columns(3)
with c_cli1:
    nombre_cliente = st.text_input("Nombre del cliente o empresa", placeholder="Ej: Juan Perez / Finca El Paraiso")
with c_cli2:
    departamento = st.selectbox("Departamento", list(HSP_COLOMBIA.keys()), index=0)
with c_cli3:
    municipio = st.selectbox("Municipio", list(HSP_COLOMBIA[departamento].keys()), index=0)

hsp_auto = HSP_COLOMBIA[departamento][municipio]
ubicacion_completa = f"{municipio}, {departamento}"

col1, col2, col3, col4 = st.columns(4)
with col1:
    tipo_sistema = st.radio(
        "Tipo de Sistema",
        ["On-Grid (Conectado a Red - ESSA)", "Off-Grid (Aislado con Baterías)"]
    )
with col2:
    opciones_techo = {
        "Teja metálica / Zinc (Base)": 0,
        "Teja Eternit / Fibrocemento (+$120/Wp)": 120,
        "Teja de barro / Española (+$350/Wp)": 350,
        "Placa / Concreto plano (+$450/Wp)": 450
    }
    tipo_techo = st.selectbox("Tipo de cubierta / techo", list(opciones_techo.keys()))
    sobrecosto_techo_wp = opciones_techo[tipo_techo]
with col3:
    hsp = st.number_input(
        f"HSP en {municipio} (auto)",
        min_value=2.5, max_value=6.8, value=float(hsp_auto), step=0.1,
        help="Se carga automáticamente según el municipio, pero puedes ajustarla si el sitio tiene nubosidad especial."
    )
with col4:
    pr = st.slider("Factor de Rendimiento (PR)", 0.65, 0.90, 0.80, 0.01)

etapa_negociacion = st.selectbox(
    "Etapa de la negociación (para PDF interno de obra)",
    ["1. Precotización / Primer contacto", "2. Visita técnica confirmada", "3. Anticipo recibido / Compras", "4. En instalación / Cierre"]
)

precio_bos_total_wp = precio_bos_base_por_wp + sobrecosto_techo_wp
st.divider()

# ==============================================================================
# MÓDULO 1: ON-GRID (CONECTADO A RED + CHECKLIST ESSA)
# ==============================================================================
if "On-Grid" in tipo_sistema:
    st.subheader("2. Consumo del Cliente (On-Grid)")
    consumo_mes_kwh = st.number_input("Consumo mensual en la factura de energía (kWh/mes)", min_value=50, value=350, step=10)
    cobertura = st.slider("Porcentaje del consumo que deseas cubrir (%)", 50, 100, 100, step=5)

    consumo_objetivo_dia = (consumo_mes_kwh * (cobertura / 100)) / 30
    potencia_requerida_kwp = consumo_objetivo_dia / (hsp * pr)
    num_paneles = math.ceil((potencia_requerida_kwp * 1000) / potencia_panel_w)
    potencia_real_wp = num_paneles * potencia_panel_w
    potencia_real_kwp = potencia_real_wp / 1000

    costo_paneles = potencia_real_wp * precio_watt_panel
    costo_inversor = potencia_real_wp * precio_watt_inversor_ongrid
    costo_bos = potencia_real_wp * precio_bos_total_wp
    costo_mano_obra = potencia_real_wp * precio_mano_obra_por_wp
    total_ongrid = costo_paneles + costo_inversor + costo_bos + costo_mano_obra + costo_tramite_essa_retie

    st.subheader("3. Resumen Técnico y Presupuesto (Vista Interna)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Potencia Instalada", f"{potencia_real_kwp:.2f} kWp")
    m2.metric("Cantidad de Paneles", f"{num_paneles} und ({potencia_panel_w} W)")
    m3.metric("Generación Estimada", f"{potencia_real_kwp * hsp * pr * 30:.0f} kWh/mes")
    m4.metric("INVERSIÓN TOTAL", f"${total_ongrid:,.0f} COP")

    df_ongrid = pd.DataFrame({
        "Ítem / Concepto": [
            f"Paneles Solares ({num_paneles} x {potencia_panel_w}W)",
            f"Inversor On-Grid ({potencia_real_kwp:.2f} kW)",
            f"Estructuras ({tipo_techo.split('(')[0].strip()}), Cableado y Protecciones",
            "Mano de Obra, Montaje e Ingeniería",
            "Trámites de Legalización ESSA y Certificación RETIE"
        ],
        "Valor Estimado (COP)": [
            f"${costo_paneles:,.0f}",
            f"${costo_inversor:,.0f}",
            f"${costo_bos:,.0f}",
            f"${costo_mano_obra:,.0f}",
            f"${costo_tramite_essa_retie:,.0f}"
        ]
    })
    st.table(df_ongrid)

    st.subheader("4. Descargar Documentos PDF")
    b1, b2 = st.columns(2)
    rubros_pdf_ongrid = [
        ("Suministro de subsistema de generacion solar fotovoltaica (paneles de alta eficiencia)", costo_paneles),
        ("Suministro de subsistema de inversion y monitoreo inteligente conectado a red", costo_inversor),
        ("Infraestructura de montaje, estructura en aluminio anodizado, cableado DC/AC y protecciones", costo_bos),
        ("Ingenieria de detalle, instalacion mecanica, conexionado electrico y puesta en marcha", costo_mano_obra),
        ("Gestion de tramites ante ESSA, medicion bidireccional y certificacion RETIE", costo_tramite_essa_retie)
    ]
    notas_ongrid = [
        f"Ubicacion de referencia: {ubicacion_completa} (HSP de diseno: {hsp:.1f} kWh/m2/dia).",
        f"Sistema dimensionado para cubrir aprox. el {cobertura}% del consumo actual ({consumo_mes_kwh} kWh/mes).",
        "Equipos con certificacion de conformidad RETIE exigida por la Electrificadora de Santander (ESSA)."
    ]
    with b1:
        pdf_cli = generar_pdf_cliente(nombre_cliente, ubicacion_completa, "On-Grid (Conectado a Red - ESSA)", potencia_real_kwp, tipo_techo.split('(')[0].strip(), rubros_pdf_ongrid, total_ongrid, notas_ongrid)
        st.download_button(
            label="📄 Descargar Cotización PDF (Para Cliente)",
            data=pdf_cli,
            file_name=f"Cotizacion_GigaSolectric_OnGrid_{municipio}_{potencia_real_kwp:.2f}kWp.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    with b2:
        pdf_int = generar_pdf_interno(nombre_cliente, ubicacion_completa, "On-Grid (ESSA)", potencia_real_kwp, num_paneles, potencia_panel_w, tipo_techo.split('(')[0].strip(), etapa_negociacion, total_ongrid)
        st.download_button(
            label="🛠️ Descargar Plan de Instalación PDF (Uso Interno)",
            data=pdf_int,
            file_name=f"Plan_Obra_GigaSolectric_OnGrid_{municipio}_{potencia_real_kwp:.2f}kWp.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# ==============================================================================
# MÓDULO 2: OFF-GRID (AISLADO CON 3 OPCIONES DE BATERÍAS)
# ==============================================================================
else:
    st.subheader("2. Necesidad Energética (Off-Grid)")
    c1, c2, c3 = st.columns(3)
    with c1:
        consumo_dia_kwh = st.number_input("Consumo diario estimado (kWh/día)", min_value=0.5, value=4.5, step=0.5)
    with c2:
        dias_autonomia = st.number_input("Días de autonomía sin sol", min_value=1, max_value=3, value=1, step=1)
    with c3:
        voltaje_sistema = st.selectbox("Voltaje del banco de baterías (V)", [12, 24, 48], index=2)

    # Recomendación técnica automática según el voltaje elegido
    if voltaje_sistema == 12:
        st.warning("⚡ **12V:** Alta corriente. Solo recomendado para sistemas pequeños (< 1.2 kW). Requiere cableado DC más grueso (ej. 2/0 o 4/0 AWG).")
        calibre_sugerido = "1/0 a 4/0 AWG (alta corriente)"
    elif voltaje_sistema == 24:
        st.info("⚡ **24V:** Ideal para sistemas medianos (1 kW a 2.5 kW). Reduce a la mitad la corriente frente a 12V.")
        calibre_sugerido = "2 AWG a 1/0 AWG"
    else:
        st.success("⚡ **48V (Recomendado):** Estándar actual para Litio y sistemas > 2 kW. Menor pérdida por calor y cables más delgados y económicos.")
        calibre_sugerido = "4 AWG a 2 AWG (baja pérdida)"

    potencia_requerida_kwp = consumo_dia_kwh / (hsp * pr)
    num_paneles = math.ceil((potencia_requerida_kwp * 1000) / potencia_panel_w)
    potencia_real_wp = num_paneles * potencia_panel_w
    potencia_real_kwp = potencia_real_wp / 1000

    costo_paneles = potencia_real_wp * precio_watt_panel
    costo_inversor = potencia_real_wp * precio_watt_inversor_offgrid
    costo_bos = potencia_real_wp * precio_bos_total_wp
    costo_mano_obra = potencia_real_wp * precio_mano_obra_por_wp
    subtotal_sin_baterias = costo_paneles + costo_inversor + costo_bos + costo_mano_obra

    energia_almacenar_kwh = consumo_dia_kwh * dias_autonomia
    opciones = [
        {"Nombre": "Opción 1: Económica (Plomo-Ácido)", "DOD": 0.50, "Costo_kWh": costo_kwh_plomo, "Vida": "2 - 3 años", "Mantenimiento": "Revisión de agua"},
        {"Nombre": "Opción 2: Intermedia (GEL / AGM)", "DOD": 0.65, "Costo_kWh": costo_kwh_gel, "Vida": "4 - 5 años", "Mantenimiento": "Libre de mantenimiento"},
        {"Nombre": "Opción 3: Recomendada (Litio LiFePO4)", "DOD": 0.85, "Costo_kWh": costo_kwh_litio, "Vida": "10+ años", "Mantenimiento": "Libre / BMS integrado"}
    ]

    st.subheader("3. Comparativa de Presupuestos Off-Grid")
    st.info(f"**Ubicación:** {ubicacion_completa} (HSP {hsp:.1f}) | **Generación:** {num_paneles} paneles de {potencia_panel_w} W ({potencia_real_kwp:.2f} kWp) | **Cableado batería sugerido ({voltaje_sistema}V):** {calibre_sugerido}")

    filas_comparativa = []
    cols = st.columns(3)
    datos_opciones_pdf = {}

    for idx, op in enumerate(opciones):
        kwh_nominal = energia_almacenar_kwh / op["DOD"]
        ah_requeridos = (kwh_nominal * 1000) / voltaje_sistema
        costo_baterias = kwh_nominal * op["Costo_kWh"]
        total_proyecto = subtotal_sin_baterias + costo_baterias

        datos_opciones_pdf[op["Nombre"]] = {
            "kwh_nominal": kwh_nominal,
            "ah": ah_requeridos,
            "costo_baterias": costo_baterias,
            "total": total_proyecto,
            "vida": op["Vida"],
            "mantenimiento": op["Mantenimiento"]
        }

        with cols[idx]:
            st.markdown(f"### {op['Nombre'].split(':')[0]}")
            st.caption(op['Nombre'].split(':')[1].strip())
            st.metric("PRESUPUESTO TOTAL", f"${total_proyecto:,.0f}")
            st.write(f"**Capacidad Banco:** {kwh_nominal:.1f} kWh nominal")
            st.write(f"**Amperaje @ {voltaje_sistema}V:** {ah_requeridos:.0f} Ah")
            st.write(f"**Solo Baterías:** ${costo_baterias:,.0f}")
            st.write(f"**Vida Útil:** {op['Vida']}")
            st.write(f"**Mantenimiento:** {op['Mantenimiento']}")

        filas_comparativa.append({
            "Opción": op["Nombre"],
            "Capacidad Nominal": f"{kwh_nominal:.1f} kWh ({ah_requeridos:.0f} Ah @ {voltaje_sistema}V)",
            "DOD": f"{int(op['DOD']*100)}%",
            "Costo Baterías": f"${costo_baterias:,.0f}",
            "TOTAL PROYECTO": f"${total_proyecto:,.0f}"
        })

    st.divider()
    st.subheader("4. Tabla Resumen y Descarga de PDFs")
    st.table(pd.DataFrame(filas_comparativa))

    opcion_elegida = st.selectbox("Elige qué opción de batería incluir en el PDF:", list(datos_opciones_pdf.keys()), index=2)
    sel = datos_opciones_pdf[opcion_elegida]

    rubros_pdf_offgrid = [
        ("Suministro de subsistema de generacion solar fotovoltaica (paneles de alta eficiencia)", costo_paneles),
        ("Suministro de inversor-cargador / hibrido para operacion aislada", costo_inversor),
        (f"Banco de almacenamiento de energia ({opcion_elegida.split(':')[1].strip()} @ {voltaje_sistema}V)", sel["costo_baterias"]),
        ("Infraestructura de montaje, cableado DC/AC, canalizacion y protecciones electricas", costo_bos),
        ("Ingenieria de detalle, instalacion, configuracion de sistema y puesta en marcha", costo_mano_obra)
    ]
    notas_offgrid = [
        f"Ubicacion de referencia: {ubicacion_completa} (HSP de diseno: {hsp:.1f} kWh/m2/dia).",
        f"Sistema autonomo dimensionado para {consumo_dia_kwh:.1f} kWh/dia con {dias_autonomia} dia(s) de autonomia.",
        f"Tecnologia seleccionada: {opcion_elegida} (vida util estimada: {sel['vida']})."
    ]

    detalle_bat_interno = f"{opcion_elegida.split(':')[1].strip()} | {sel['kwh_nominal']:.1f} kWh ({sel['ah']:.0f} Ah @ {voltaje_sistema}V) | Cable sug.: {calibre_sugerido}"

    b1, b2 = st.columns(2)
    with b1:
        pdf_cli_off = generar_pdf_cliente(nombre_cliente, ubicacion_completa, "Off-Grid (Aislado con Baterias)", potencia_real_kwp, tipo_techo.split('(')[0].strip(), rubros_pdf_offgrid, sel["total"], notas_offgrid)
        st.download_button(
            label=f"📄 Descargar Cotización PDF ({opcion_elegida.split(':')[0]})",
            data=pdf_cli_off,
            file_name=f"Cotizacion_GigaSolectric_OffGrid_{municipio}_{potencia_real_kwp:.2f}kWp.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    with b2:
        pdf_int_off = generar_pdf_interno(nombre_cliente, ubicacion_completa, "Off-Grid", potencia_real_kwp, num_paneles, potencia_panel_w, tipo_techo.split('(')[0].strip(), etapa_negociacion, sel["total"], detalle_bateria=detalle_bat_interno)
        st.download_button(
            label="🛠️ Descargar Plan de Instalación PDF (Uso Interno)",
            data=pdf_int_off,
            file_name=f"Plan_Obra_GigaSolectric_OffGrid_{municipio}_{potencia_real_kwp:.2f}kWp.pdf",
            mime="application/pdf",
            use_container_width=True
        )

st.divider()
st.caption(f"© GigaSolectric — Ingeniería Eléctrica y Energía Solar | WhatsApp: {TELEFONO_WSP} | {CORREO_CONTACTO}")
