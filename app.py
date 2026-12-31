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

# --- FUNCIÓN PARA GENERAR EL PDF PROFESIONAL (APU COMPRIMIDO) ---
def generar_pdf(cliente, ciudad, tipo_sistema, potencia_kwp, rubros, total_cop, notas_extra, vigencia_dias=15):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Encabezado con franja azul oscuro profesional
    pdf.set_fill_color(15, 44, 89)
    pdf.rect(0, 0, 210, 34, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_xy(14, 8)
    pdf.cell(0, 10, "GigaSolectric", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_xy(14, 19)
    pdf.cell(0, 6, "Ingenieria Electrica y Soluciones en Energia Solar Fotovoltaica", ln=True)

    # Fecha y referencia en la esquina derecha
    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    nro_cot = datetime.now().strftime("GS-%Y%m%d-%H%M")
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_xy(135, 10)
    pdf.cell(60, 5, f"COTIZACION Nro: {nro_cot}", align="R", ln=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(135, 16)
    pdf.cell(60, 5, f"Fecha: {fecha_hoy}", align="R", ln=True)
    pdf.set_xy(135, 22)
    pdf.cell(60, 5, f"Validez: {vigencia_dias} dias calendario", align="R", ln=True)

    # Datos del cliente y proyecto
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(14, 42)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "1. DATOS DEL PROYECTO", ln=True)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(14, 49, 196, 49)

    pdf.set_font("Helvetica", "", 10)
    pdf.set_xy(14, 52)
    cliente_txt = cliente if cliente.strip() else "Cliente Particular / Por definir"
    ciudad_txt = ciudad if ciudad.strip() else "Santander, Colombia"
    pdf.cell(95, 6, f"Cliente: {cliente_txt}", ln=False)
    pdf.cell(85, 6, f"Ubicacion: {ciudad_txt}", ln=True)
    pdf.set_x(14)
    pdf.cell(95, 6, f"Tipo de Sistema: {tipo_sistema}", ln=False)
    pdf.cell(85, 6, f"Capacidad Estimada: {potencia_kwp:.2f} kWp", ln=True)

    # Tabla APU comprimido (sin cantidades ni precios unitarios de proveedor)
    pdf.ln(6)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "2. RESUMEN DE INVERSION (LLAVE EN MANO)", ln=True)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(3)

    # Encabezado tabla
    pdf.set_fill_color(232, 238, 245)
    pdf.set_text_color(15, 44, 89)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_x(14)
    pdf.cell(132, 9, "  Concepto / Alcance Tecnico", border=1, fill=True)
    pdf.cell(50, 9, "Valor Global (COP)  ", border=1, align="R", fill=True, ln=True)

    # Filas de rubros
    pdf.set_text_color(40, 40, 40)
    pdf.set_font("Helvetica", "", 9.2)
    for concepto, valor in rubros:
        x_ini = 14
        y_ini = pdf.get_y()
        pdf.set_xy(x_ini, y_ini)
        pdf.multi_cell(132, 7, f"  {concepto}", border=1)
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

    # Condiciones generales
    pdf.ln(4)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(0, 6, "Forma de pago sugerida:", ln=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(14)
    pdf.multi_cell(182, 5.5, "50% anticipo para inicio y adquisicion de equipos principales, 40% al avance de montaje mecanico y electrico, y 10% contra entrega y puesta en marcha. Precios sujetos a visita tecnica final y TRM vigente.")

    # Pie de página
    pdf.set_y(-22)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "GigaSolectric - Soluciones en Energia Solar e Ingenieria Electrica | Documento informativo de cotizacion.", align="C", ln=True)

    return bytes(pdf.output())


# --- ENCABEZADO / MARCA ---
st.title("☀️ GigaSolectric")
st.markdown("### Cotizador de Sistemas Solares Fotovoltaicos")
st.markdown("Dimensionamiento rápido, comparativa **On-Grid (ESSA)** / **Off-Grid** y exportación de **Cotización PDF**.")
st.divider()

# --- BARRA LATERAL: CONFIGURACIÓN DE PRECIOS UNITARIOS (COP) ---
st.sidebar.markdown("## ⚡ GigaSolectric")
st.sidebar.header("⚙️ Ajuste de Precios (COP)")
st.sidebar.markdown("Modifica estos valores si tus proveedores cambian de precio:")

precio_watt_panel = st.sidebar.number_input("Precio por Wp (Paneles)", value=1600, step=100)
potencia_panel_w = st.sidebar.selectbox("Potencia comercial del panel (W)", [450, 500, 550, 580, 600], index=2)
precio_watt_inversor_ongrid = st.sidebar.number_input("Inversor On-Grid ($/W)", value=1200, step=100)
precio_watt_inversor_offgrid = st.sidebar.number_input("Inversor Híbrido/Off-Grid ($/W)", value=1800, step=100)
precio_bos_por_wp = st.sidebar.number_input("Estructuras, cables y protecciones ($/Wp)", value=900, step=100)
precio_mano_obra_por_wp = st.sidebar.number_input("Mano de obra e ingeniería ($/Wp)", value=850, step=50)
costo_tramite_essa_retie = st.sidebar.number_input("Trámites ESSA + Certificación RETIE ($)", value=3500000, step=200000)

st.sidebar.divider()
st.sidebar.subheader("🔋 Costos de Baterías (por kWh nominal)")
costo_kwh_plomo = st.sidebar.number_input("Plomo-Ácido ($/kWh)", value=900000, step=50000)
costo_kwh_gel = st.sidebar.number_input("GEL / AGM ($/kWh)", value=1350000, step=50000)
costo_kwh_litio = st.sidebar.number_input("Litio LiFePO4 ($/kWh)", value=1850000, step=50000)

# --- PANEL DE ENTRADA: DATOS DEL CLIENTE ---
st.subheader("1. Datos del Cliente y Proyecto")
c_cli1, c_cli2 = st.columns(2)
with c_cli1:
    nombre_cliente = st.text_input("Nombre del cliente o empresa (para el PDF)", placeholder="Ej: Juan Perez / Finca El Paraiso")
with c_cli2:
    ciudad_cliente = st.text_input("Ciudad / Municipio", value="Piedecuesta, Santander")

col1, col2, col3 = st.columns(3)
with col1:
    tipo_sistema = st.radio(
        "Tipo de Sistema",
        ["On-Grid (Conectado a Red - ESSA)", "Off-Grid (Aislado con Baterías)"]
    )

with col2:
    hsp = st.number_input(
        "Hora Solar Pico (HSP kWh/m²/día)",
        min_value=2.5, max_value=6.5, value=4.6, step=0.1,
        help="Santander / Bucaramanga / Piedecuesta suele estar entre 4.5 y 4.8"
    )

with col3:
    pr = st.slider(
        "Factor de Rendimiento / Pérdidas (PR)",
        min_value=0.65, max_value=0.90, value=0.80, step=0.01,
        help="Pérdidas por temperatura, cableado, inversor y suciedad."
    )

st.divider()

# ==============================================================================
# MÓDULO 1: ON-GRID (CONECTADO A RED + CHECKLIST ESSA)
# ==============================================================================
if "On-Grid" in tipo_sistema:
    st.subheader("2. Consumo del Cliente (On-Grid)")
    consumo_mes_kwh = st.number_input("Consumo mensual en la factura de energía (kWh/mes)", min_value=50, value=350, step=10)
    cobertura = st.slider("Porcentaje del consumo que deseas cubrir (%)", 50, 100, 100, step=5)

    # Cálculos técnicos
    consumo_objetivo_dia = (consumo_mes_kwh * (cobertura / 100)) / 30
    potencia_requerida_kwp = consumo_objetivo_dia / (hsp * pr)
    num_paneles = math.ceil((potencia_requerida_kwp * 1000) / potencia_panel_w)
    potencia_real_wp = num_paneles * potencia_panel_w
    potencia_real_kwp = potencia_real_wp / 1000

    # Cálculos económicos
    costo_paneles = potencia_real_wp * precio_watt_panel
    costo_inversor = potencia_real_wp * precio_watt_inversor_ongrid
    costo_bos = potencia_real_wp * precio_bos_por_wp
    costo_mano_obra = potencia_real_wp * precio_mano_obra_por_wp
    total_ongrid = costo_paneles + costo_inversor + costo_bos + costo_mano_obra + costo_tramite_essa_retie

    # Resultados principales (uso interno tuyo)
    st.subheader("3. Resumen Técnico y Presupuesto (Vista Interna)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Potencia Instalada", f"{potencia_real_kwp:.2f} kWp")
    m2.metric("Cantidad de Paneles", f"{num_paneles} und ({potencia_panel_w} W)")
    m3.metric("Generación Estimada", f"{potencia_real_kwp * hsp * pr * 30:.0f} kWh/mes")
    m4.metric("INVERSIÓN TOTAL", f"${total_ongrid:,.0f} COP")

    # Tabla de desglose
    df_ongrid = pd.DataFrame({
        "Ítem / Concepto": [
            f"Paneles Solares ({num_paneles} x {potencia_panel_w}W)",
            f"Inversor On-Grid ({potencia_real_kwp:.2f} kW)",
            "Estructuras, Cableado DC/AC y Protecciones (BOP)",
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

    # Botón para generar y descargar PDF (APU comprimido sin cantidades de paneles)
    st.subheader("4. Exportar Cotización en PDF para el Cliente")
    rubros_pdf_ongrid = [
        ("Suministro de subsistema de generacion solar fotovoltaica (paneles de alta eficiencia)", costo_paneles),
        ("Suministro de subsistema de inversion y monitoreo inteligente conectado a red", costo_inversor),
        ("Infraestructura de montaje, estructura en aluminio anodizado, cableado DC/AC y protecciones electricas", costo_bos),
        ("Ingenieria de detalle, instalacion mecanica, conexionado electrico y puesta en marcha", costo_mano_obra),
        ("Gestion de tramites ante ESSA, medicion bidireccional y certificacion RETIE", costo_tramite_essa_retie)
    ]
    notas_ongrid = [
        f"Sistema dimensionado para cubrir aprox. el {cobertura}% del consumo actual ({consumo_mes_kwh} kWh/mes).",
        "Equipos con certificacion de conformidad RETIE exigida por la Electrificadora de Santander (ESSA).",
        "Incluye acompanamiento en solicitud de factibilidad, inspeccion RETIE y cambio a medidor bidireccional."
    ]
    pdf_bytes = generar_pdf(
        cliente=nombre_cliente,
        ciudad=ciudad_cliente,
        tipo_sistema="On-Grid (Conectado a Red - ESSA)",
        potencia_kwp=potencia_real_kwp,
        rubros=rubros_pdf_ongrid,
        total_cop=total_ongrid,
        notas_extra=notas_ongrid
    )
    st.download_button(
        label="📄 Descargar Cotización PDF (APU Comprimido)",
        data=pdf_bytes,
        file_name=f"Cotizacion_GigaSolectric_OnGrid_{potencia_real_kwp:.2f}kWp.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    # Checklist ESSA
    st.subheader("5. Checklist de Legalización y Certificación (ESSA - Santander)")
    with st.expander("📋 Ver paso a paso obligatorio ante la ESSA", expanded=True):
        st.checkbox("1. Verificar factura al día y capacidad del transformador / punto de conexión.")
        st.checkbox("2. Radicar solicitud de disponibilidad y factibilidad en la plataforma de ESSA.")
        st.checkbox("3. Elaborar diseño eléctrico, memorias de cálculo y diagramas unifilares bajo RETIE.")
        st.checkbox("4. Instalar equipos con certificado de conformidad RETIE (inversor anti-isla y paneles).")
        st.checkbox("5. Realizar inspección y obtener Dictamen de Inspección RETIE por ente acreditado.")
        st.checkbox("6. Firmar contrato de conexión / autogeneración a pequeña escala (AGPE) con ESSA.")
        st.checkbox("7. Solicitar e instalar medidor bidireccional y puesta en servicio oficial.")

# ==============================================================================
# MÓDULO 2: OFF-GRID (AISLADO CON 3 OPCIONES DE BATERÍAS)
# ==============================================================================
else:
    st.subheader("2. Necesidad Energética (Off-Grid)")
    c1, c2, c3 = st.columns(3)
    with c1:
        consumo_dia_kwh = st.number_input("Consumo diario estimado (kWh/día)", min_value=0.5, value=5.0, step=0.5)
    with c2:
        dias_autonomia = st.number_input("Días de autonomía sin sol", min_value=1, max_value=5, value=2, step=1)
    with c3:
        voltaje_sistema = st.selectbox("Voltaje del banco de baterías (V)", [12, 24, 48], index=2)

    # Cálculos de generación (Paneles)
    potencia_requerida_kwp = consumo_dia_kwh / (hsp * pr)
    num_paneles = math.ceil((potencia_requerida_kwp * 1000) / potencia_panel_w)
    potencia_real_wp = num_paneles * potencia_panel_w
    potencia_real_kwp = potencia_real_wp / 1000

    # Costos base sin baterías
    costo_paneles = potencia_real_wp * precio_watt_panel
    costo_inversor = potencia_real_wp * precio_watt_inversor_offgrid
    costo_bos = potencia_real_wp * precio_bos_por_wp
    costo_mano_obra = potencia_real_wp * precio_mano_obra_por_wp
    subtotal_sin_baterias = costo_paneles + costo_inversor + costo_bos + costo_mano_obra

    # Cálculo de 3 opciones de baterías según DOD (Profundidad de Descarga)
    energia_almacenar_kwh = consumo_dia_kwh * dias_autonomia

    opciones = [
        {"Nombre": "Opción 1: Económica (Plomo-Ácido)", "DOD": 0.50, "Costo_kWh": costo_kwh_plomo, "Vida": "2 - 3 años", "Mantenimiento": "Requiere revisión de agua"},
        {"Nombre": "Opción 2: Intermedia (GEL / AGM)", "DOD": 0.65, "Costo_kWh": costo_kwh_gel, "Vida": "4 - 5 años", "Mantenimiento": "Libre de mantenimiento"},
        {"Nombre": "Opción 3: Recomendada (Litio LiFePO4)", "DOD": 0.85, "Costo_kWh": costo_kwh_litio, "Vida": "10+ años", "Mantenimiento": "Libre / BMS integrado"}
    ]

    st.subheader("3. Comparativa de Presupuestos Off-Grid")
    st.info(f"**Generación común para las 3 opciones:** {num_paneles} paneles de {potencia_panel_w} W ({potencia_real_kwp:.2f} kWp) | Costo base equipos e instalación (sin baterías): **${subtotal_sin_baterias:,.0f} COP**")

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
            "DOD Usado": f"{int(op['DOD']*100)}%",
            "Costo Baterías (COP)": f"${costo_baterias:,.0f}",
            "TOTAL PROYECTO (COP)": f"${total_proyecto:,.0f}"
        })

    st.divider()
    st.subheader("4. Tabla Resumen para el Cliente")
    st.table(pd.DataFrame(filas_comparativa))

    # Botón para descargar PDF de la opción que elijas
    st.subheader("5. Exportar Cotización PDF para el Cliente")
    opcion_elegida = st.selectbox(
        "Elige qué opción de batería quieres incluir en el PDF:",
        list(datos_opciones_pdf.keys()),
        index=2
    )
    sel = datos_opciones_pdf[opcion_elegida]
    rubros_pdf_offgrid = [
        ("Suministro de subsistema de generacion solar fotovoltaica (paneles de alta eficiencia)", costo_paneles),
        ("Suministro de inversor-cargador / hibrido para operacion aislada", costo_inversor),
        (f"Banco de almacenamiento de energia ({opcion_elegida.split(':')[1].strip()})", sel["costo_baterias"]),
        ("Infraestructura de montaje, cableado DC/AC, canalizacion y protecciones electricas", costo_bos),
        ("Ingenieria de detalle, instalacion, configuracion de sistema y puesta en marcha", costo_mano_obra)
    ]
    notas_offgrid = [
        f"Sistema autonomo dimensionado para {consumo_dia_kwh:.1f} kWh/dia con {dias_autonomia} dia(s) de autonomia sin sol.",
        f"Tecnologia de almacenamiento seleccionada: {opcion_elegida} (vida util estimada: {sel['vida']}).",
        f"Mantenimiento del banco de baterias: {sel['mantenimiento']}."
    ]
    pdf_bytes_off = generar_pdf(
        cliente=nombre_cliente,
        ciudad=ciudad_cliente,
        tipo_sistema="Off-Grid (Sistema Aislado con Baterias)",
        potencia_kwp=potencia_real_kwp,
        rubros=rubros_pdf_offgrid,
        total_cop=sel["total"],
        notas_extra=notas_offgrid
    )
    st.download_button(
        label=f"📄 Descargar Cotización PDF — {opcion_elegida.split(':')[0]}",
        data=pdf_bytes_off,
        file_name=f"Cotizacion_GigaSolectric_OffGrid_{potencia_real_kwp:.2f}kWp.pdf",
        mime="application/pdf",
        use_container_width=True
    )

# --- PIE DE PÁGINA ---
st.divider()
st.caption("© GigaSolectric — Soluciones en Energía Solar e Ingeniería Eléctrica. Valores de referencia en pesos colombianos (COP).")
