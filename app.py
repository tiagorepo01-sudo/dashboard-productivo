import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(
    page_title="Productividad Soporte · HAINTECH",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── ESTILOS ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Work+Sans:wght@300;400;500;600&family=Barlow+Condensed:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Work Sans', sans-serif; }
.stApp { background-color: #07070F; }
section[data-testid="stSidebar"] { background-color: #0C0C18; border-right: 1px solid #1C1C2C; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 1rem 1rem 1rem !important; }

.dash-header {
    background: #0A0A16;
    border-bottom: 3px solid;
    padding: 14px 20px;
    display: flex; align-items: center; gap: 20px;
    margin: 0 -1rem 1.2rem -1rem;
}
.logo-box {
    padding: 6px 16px;
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 22px; font-weight: 700; color: white; letter-spacing: 1px;
}
.header-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 22px; font-weight: 700; color: white; letter-spacing: 1px;
}
.header-sub { font-size: 11px; color: #6A6A85; margin-top: 2px; }

.kpi-grid { display: flex; gap: 8px; margin-bottom: 14px; }
.kpi-card {
    flex: 1; background: #0D0D1A;
    border: 1px solid #1C1C2C; border-top: 3px solid; border-left: 3px solid;
    padding: 12px 14px 10px; position: relative;
}
.kpi-value { font-family: 'Barlow Condensed', sans-serif; font-size: 38px; font-weight: 700; line-height: 1; margin-bottom: 4px; }
.kpi-label { font-size: 10px; color: #6A6A85; letter-spacing: 0.08em; text-transform: uppercase; }
.kpi-dot { width: 8px; height: 8px; border-radius: 50%; position: absolute; bottom: 8px; right: 8px; }

.panel {
    background: #0D0D1A; border: 1px solid #1C1C2C;
    border-top: 3px solid; border-left: 3px solid;
    padding: 14px 16px; margin-bottom: 10px;
}
.panel-title { font-family: 'Barlow Condensed', sans-serif; font-size: 13px; font-weight: 600; color: white; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 2px; }
.panel-sub { font-size: 10px; color: #353545; margin-bottom: 10px; }

.sidebar-section {
    font-family: 'Barlow Condensed', sans-serif; font-size: 12px; font-weight: 600;
    color: #1D6FE8; letter-spacing: 0.1em; text-transform: uppercase;
    padding: 8px 0 4px; border-bottom: 1px solid #1C1C2C; margin-bottom: 8px;
}

.rank-panel {
    background: #0D0D1A; border: 1px solid #1C1C2C;
    border-top: 3px solid; border-left: 3px solid;
    padding: 14px 16px; margin-bottom: 10px;
}
.rank-row {
    display: flex; align-items: center; gap: 10px;
    padding: 7px 10px; margin-bottom: 4px;
    border-radius: 4px; background: #0A0A16; border: 1px solid #1C1C2C;
}
.rank-pos { font-family: 'Barlow Condensed', sans-serif; font-size: 15px; font-weight: 700; min-width: 28px; text-align: center; }
.rank-name { flex: 1; font-size: 12px; color: #D0D0E0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rank-bar-wrap { width: 60px; height: 5px; background: #1C1C2C; border-radius: 3px; overflow: hidden; }
.rank-bar-fill { height: 100%; border-radius: 3px; }
.rank-metric { font-family: 'Barlow Condensed', sans-serif; font-size: 13px; font-weight: 700; min-width: 46px; text-align: right; }
.rank-metric-sm { font-size: 10px; color: #4A4A6A; min-width: 40px; text-align: right; }

.dash-footer {
    background: #090914; border-top: 2px solid #1D6FE8;
    padding: 8px 20px; font-size: 9px; color: #2E2E40;
    display: flex; justify-content: space-between; margin: 1rem -1rem 0;
}

.src-label {
    display: inline-block; border-radius: 3px;
    padding: 2px 8px; font-size: 10px; font-weight: 600; letter-spacing: .05em;
    margin-right: 4px;
}
</style>
""", unsafe_allow_html=True)


# ── CONSTANTES ────────────────────────────────────────────────────────────────
HAINTECH_SHEET = "1xH0flWB44fl0qrqCnoVQ53ZkDgMEkJtBHjxKwhLSuU8"

CHART_BG    = "#0D0D1A"
GRID_COLOR  = "#1C1C2C"
TEXT_COLOR  = "#8A8A9A"
FONT_FAMILY = "Work Sans"

ACC_GLOBAL  = "#1D6FE8"
ACC_DERIV   = "#0F9B8E"
ACC_ORIENTE = "#7F77DD"
ACC_CERT    = "#E8891D"
ACC_NPS     = "#C8102E"

COL_COMP    = "¿Se logra completar la migración?"
COL_GESTION = "Gestion"
COL_DERIV   = "Veces que cliente ha sido derivado"

MESES_ES = {
    1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril", 5:"Mayo", 6:"Junio",
    7:"Julio", 8:"Agosto", 9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre",
}

CERT_ESTADOS_COLORS = {
    "Completada correctamente":  "#0F9B8E",
    "Completada sin Asistencia": "#378ADD",
    "Direccion no encontrada":   "#C83050",
    "Sin Moradores":             "#BA7517",
    "Cliente desiste":           "#C83050",
    "Sin acceso a vivienda":     "#7F77DD",
    "Pendiente":                 "#888780",
}

NPS_CONTACT_COLORS = {
    "Contactado":    "#0F9B8E",
    "No Contactado": "#C83050",
    "Intento 3":     "#BA7517",
}

TREND_COLORS = ["#0F9B8E", "#378ADD", "#BA7517", "#7F77DD", "#C83050", "#D85A30", "#14b8a6", "#a78bfa"]


# ── HELPERS ───────────────────────────────────────────────────────────────────
def chart_layout(fig, height=260):
    fig.update_layout(
        paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY, size=11),
        margin=dict(l=8, r=8, t=14, b=8), height=height,
        legend=dict(
            bgcolor=CHART_BG, bordercolor=GRID_COLOR, borderwidth=1,
            font=dict(size=10), orientation="h",
            yanchor="bottom", y=-0.28, xanchor="left", x=0,
        ),
        xaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=10)),
        yaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=10)),
    )
    return fig


def rank_color(pct):
    if pct >= 60: return "#0F9B8E"
    if pct >= 40: return "#BA7517"
    return "#C83050"


def rank_pos_html(pos):
    if pos == 1: return '<span class="rank-pos" style="color:#FFD700">🥇</span>'
    if pos == 2: return '<span class="rank-pos" style="color:#C0C0C0">🥈</span>'
    if pos == 3: return '<span class="rank-pos" style="color:#CD7F32">🥉</span>'
    return f'<span class="rank-pos" style="color:#353550">{pos}</span>'


def compute_rank(df, agent_col, metric_col, good_val):
    """Calcula métricas por agente: total, exitosas, no exitosas, % efectividad."""
    if df.empty or agent_col not in df.columns or metric_col not in df.columns:
        return pd.DataFrame(columns=[agent_col, "Total", "Exitosas", "No_Exitosas", "Pct"])
    grp    = df.groupby(agent_col)
    result = pd.DataFrame({"Total": grp.size()}).reset_index()
    buenos = grp[metric_col].apply(lambda x: (x == good_val).sum()).reset_index()
    buenos.columns = [agent_col, "Exitosas"]
    result = result.merge(buenos, on=agent_col, how="left").fillna(0)
    result["No_Exitosas"] = result["Total"] - result["Exitosas"]
    result["Pct"]         = (result["Exitosas"] / result["Total"] * 100).round(1)
    return result.sort_values("Pct", ascending=False).reset_index(drop=True)


def render_rank_html(rank_df, agent_col, accent="#1D6FE8"):
    rows = ""
    for i, row in rank_df.iterrows():
        name   = row[agent_col]
        pct    = row["Pct"]
        total  = int(row["Total"])
        buenos = int(row["Exitosas"])
        color  = rank_color(pct)
        bar_w  = min(int(pct), 100)
        rows += f"""
        <div class="rank-row">
          {rank_pos_html(i + 1)}
          <span class="rank-name" title="{name}">{name}</span>
          <div class="rank-bar-wrap"><div class="rank-bar-fill" style="width:{bar_w}%;background:{color}"></div></div>
          <span class="rank-metric" style="color:{color}">{pct}%</span>
          <span class="rank-metric-sm">{buenos}✓</span>
          <span class="rank-metric-sm">{total} órd.</span>
        </div>"""
    return f'<div class="rank-panel" style="border-color:{accent};padding:10px 12px">{rows}</div>'


# ── CARGA DE DATOS ────────────────────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner="Cargando Seguimiento Derivaciones…")
def load_seg_deriv():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=758087206"
    df  = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    if "SF" in df.columns:
        df.rename(columns={"SF": "Fecha"}, inplace=True)
    elif "Fecha inicial" in df.columns:
        df.rename(columns={"Fecha inicial": "Fecha"}, inplace=True)
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    for col in [COL_COMP, COL_GESTION, "Estado Solicitud Inicial",
                "Estado Solicitud Final", "Soporte HAINTECH"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    if COL_DERIV in df.columns:
        df[COL_DERIV] = pd.to_numeric(df[COL_DERIV], errors="coerce")
    return df


@st.cache_data(ttl=300, show_spinner="Cargando Seguimiento Oriente…")
def load_seg_oriente():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=758087206"
    df  = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    if "SF" in df.columns:
        df.rename(columns={"SF": "Fecha"}, inplace=True)
    elif "Fecha inicial" in df.columns:
        df.rename(columns={"Fecha inicial": "Fecha"}, inplace=True)
    df = df.iloc[489:].reset_index(drop=True)
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    if "ID Orden" in df.columns:
        df = df.dropna(subset=["ID Orden"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    for col in [COL_COMP, COL_GESTION, "Estado Solicitud Inicial",
                "Estado Solicitud Final", "Soporte HAINTECH"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    if COL_DERIV in df.columns:
        df[COL_DERIV] = pd.to_numeric(df[COL_DERIV], errors="coerce")
    return df


@st.cache_data(ttl=300, show_spinner="Cargando Certificación EQ Cero…")
def load_cert():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=435226814"
    df  = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    for col in ["Estado Solicitud Final", "Soporte HAINTECH", "Nombre Tecnico", "Comuna"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


@st.cache_data(ttl=300, show_spinner="Cargando NPS Claro…")
def load_nps():
    url = "https://docs.google.com/spreadsheets/d/10Gkvo98fO-aLa5FKLdDNR9Iv0OLm3r6POejykHdkGkM/export?format=csv&gid=1940977728"
    df  = pd.read_csv(url, on_bad_lines="skip")
    rename_map = {}
    for col in df.columns:
        s = col.strip()
        if s == "Unnamed: 0":
            rename_map[col] = "Fecha"
        elif s.startswith("Asignaci"):
            rename_map[col] = "Soporte"
    if rename_map:
        df = df.rename(columns=rename_map)
    df.columns = df.columns.str.strip()
    for col in ["Contactado", "Soporte", "Tipo_Red", "Zona", "Area"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    if "Semana_Actual" in df.columns:
        sem_num = pd.to_numeric(df["Semana_Actual"], errors="coerce")
        df["Semana"] = sem_num.where(sem_num.notna(), df["Semana"]).astype(int)
    return df


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-section">Fuentes de datos</div>', unsafe_allow_html=True)

    df_deriv_raw   = load_seg_deriv()
    df_oriente_raw = load_seg_oriente()
    df_cert_raw    = load_cert()
    df_nps_raw     = load_nps()

    # ── Rango de fechas global ────────────────────────────────────────────────
    all_dates = pd.concat([
        df_deriv_raw["Fecha"],
        df_oriente_raw["Fecha"],
        df_cert_raw["Fecha"],
        df_nps_raw["Fecha"],
    ]).dropna()
    min_d = all_dates.min().date()
    max_d = all_dates.max().date()

    st.markdown('<div class="sidebar-section" style="margin-top:10px">Filtros</div>',
                unsafe_allow_html=True)

    date_range = st.date_input("Período", value=(min_d, max_d),
                               min_value=min_d, max_value=max_d)

    # ── Mes ───────────────────────────────────────────────────────────────────
    all_months  = sorted(all_dates.dt.month.dropna().unique().tolist())
    meses_disp  = [MESES_ES[m] for m in all_months]
    meses_sel   = st.multiselect("Mes", meses_disp, default=meses_disp)
    meses_num_sel = [k for k, v in MESES_ES.items() if v in meses_sel]

    # ── Semana ────────────────────────────────────────────────────────────────
    all_semanas = sorted(set(
        df_deriv_raw["Semana"].dropna().unique().tolist() +
        df_oriente_raw["Semana"].dropna().unique().tolist() +
        df_cert_raw["Semana"].dropna().unique().tolist() +
        df_nps_raw["Semana"].dropna().unique().tolist()
    ))
    semanas_sel = st.multiselect("Semanas ISO", all_semanas, default=all_semanas)

    # ── Agentes ───────────────────────────────────────────────────────────────
    agents_haintech = sorted(set(
        df_deriv_raw["Soporte HAINTECH"].dropna().unique().tolist() +
        df_oriente_raw["Soporte HAINTECH"].dropna().unique().tolist() +
        df_cert_raw["Soporte HAINTECH"].dropna().unique().tolist()
    ) - {"nan"})
    agents_nps = sorted(set(
        df_nps_raw["Soporte"].dropna().unique().tolist()
    ) - {"nan"})

    all_agents_union = sorted(set(agents_haintech) | set(agents_nps))
    agents_sel = st.multiselect("Soporte HAINTECH", all_agents_union,
                                default=all_agents_union)

    # ── Mínimo órdenes para ranking ───────────────────────────────────────────
    min_ordenes = st.slider("Mín. órdenes (ranking)", 1, 15, 3)

    st.markdown("---")
    st.markdown(
        '<p style="font-size:10px;color:#353545;text-align:center">'
        'Datos actualizados automáticamente<br>cada 5 minutos</p>',
        unsafe_allow_html=True,
    )
    if st.button("🔄 Recargar datos", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


# ── APLICAR FILTROS ───────────────────────────────────────────────────────────
start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else all_dates.min()
end   = pd.Timestamp(date_range[1]) if len(date_range) == 2 else all_dates.max()


def apply_filters(df, agent_col):
    d = df[(df["Fecha"] >= start) & (df["Fecha"] <= end)].copy()
    if meses_num_sel:
        d = d[d["Fecha"].dt.month.isin(meses_num_sel)]
    if semanas_sel:
        d = d[d["Semana"].isin(semanas_sel)]
    if agents_sel and agent_col in d.columns:
        d = d[d[agent_col].isin(agents_sel)]
    return d


df_deriv   = apply_filters(df_deriv_raw,   "Soporte HAINTECH")
df_oriente = apply_filters(df_oriente_raw, "Soporte HAINTECH")
df_cert    = apply_filters(df_cert_raw,    "Soporte HAINTECH")
df_nps     = apply_filters(df_nps_raw,     "Soporte")


# ── KPIs GLOBALES ─────────────────────────────────────────────────────────────
def safe_sum(df, col, val):
    return int((df[col] == val).sum()) if col in df.columns and not df.empty else 0


total_deriv   = len(df_deriv)
total_oriente = len(df_oriente)
total_cert    = len(df_cert)
total_nps     = len(df_nps)
total_global  = total_deriv + total_oriente + total_cert + total_nps

comp_deriv   = safe_sum(df_deriv,   COL_COMP,               "Si")
comp_oriente = safe_sum(df_oriente, COL_COMP,               "Si")
comp_cert    = safe_sum(df_cert,    "Estado Solicitud Final","Completada correctamente")
comp_nps     = safe_sum(df_nps,     "Contactado",           "Contactado")
total_comp   = comp_deriv + comp_oriente + comp_cert + comp_nps

pct_global   = round(total_comp / total_global * 100, 1) if total_global else 0
kpi_color    = rank_color(pct_global)

agents_activos = len(set(
    df_deriv["Soporte HAINTECH"].dropna().unique().tolist() +
    df_oriente["Soporte HAINTECH"].dropna().unique().tolist() +
    df_cert["Soporte HAINTECH"].dropna().unique().tolist() +
    df_nps["Soporte"].dropna().unique().tolist()
) - {"nan"})

periodo = f"{start.strftime('%d/%m/%Y')} → {end.strftime('%d/%m/%Y')}"


# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="dash-header" style="border-color:{ACC_GLOBAL}">
  <div class="logo-box" style="background:{ACC_GLOBAL}">HAINTECH</div>
  <div>
    <div class="header-title">PRODUCTIVIDAD · SOPORTE HAINTECH</div>
    <div class="header-sub">PANEL CONSOLIDADO · {total_global} registros · {periodo}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── KPI STRIP ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card" style="border-color:{ACC_GLOBAL}">
    <div class="kpi-value" style="color:{ACC_GLOBAL}">{total_global:,}</div>
    <div class="kpi-label">Total registros</div>
    <div class="kpi-dot" style="background:{ACC_GLOBAL}"></div>
  </div>
  <div class="kpi-card" style="border-color:#0F9B8E">
    <div class="kpi-value" style="color:#0F9B8E">{total_comp:,}</div>
    <div class="kpi-label">Exitosos (global)</div>
    <div class="kpi-dot" style="background:#0F9B8E"></div>
  </div>
  <div class="kpi-card" style="border-color:{kpi_color}">
    <div class="kpi-value" style="color:{kpi_color}">{pct_global}%</div>
    <div class="kpi-label">% Efectividad global</div>
    <div class="kpi-dot" style="background:{kpi_color}"></div>
  </div>
  <div class="kpi-card" style="border-color:#7F77DD">
    <div class="kpi-value" style="color:#7F77DD">{agents_activos}</div>
    <div class="kpi-label">Agentes activos</div>
    <div class="kpi-dot" style="background:#7F77DD"></div>
  </div>
  <div class="kpi-card" style="border-color:{ACC_DERIV}">
    <div class="kpi-value" style="color:{ACC_DERIV}">{total_deriv}</div>
    <div class="kpi-label">Derivaciones</div>
    <div class="kpi-dot" style="background:{ACC_DERIV}"></div>
  </div>
  <div class="kpi-card" style="border-color:{ACC_ORIENTE}">
    <div class="kpi-value" style="color:{ACC_ORIENTE}">{total_oriente}</div>
    <div class="kpi-label">Oriente</div>
    <div class="kpi-dot" style="background:{ACC_ORIENTE}"></div>
  </div>
  <div class="kpi-card" style="border-color:{ACC_CERT}">
    <div class="kpi-value" style="color:{ACC_CERT}">{total_cert}</div>
    <div class="kpi-label">EQ Cero</div>
    <div class="kpi-dot" style="background:{ACC_CERT}"></div>
  </div>
  <div class="kpi-card" style="border-color:{ACC_NPS}">
    <div class="kpi-value" style="color:{ACC_NPS}">{total_nps}</div>
    <div class="kpi-label">NPS Claro</div>
    <div class="kpi-dot" style="background:{ACC_NPS}"></div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── RANKING GLOBAL CRUZADO ────────────────────────────────────────────────────
st.markdown(
    '<div class="panel-title" style="color:white;font-family:\'Barlow Condensed\',sans-serif;'
    'font-size:15px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;'
    f'margin:4px 0 10px;border-left:3px solid {ACC_GLOBAL};padding-left:10px">'
    '🌐 RANKING GLOBAL · TODAS LAS FUENTES</div>',
    unsafe_allow_html=True,
)

# Construir matriz agente × fuente
def _agent_pct(df, agent_col, metric_col, good_val, min_n):
    """Retorna dict {agente: (pct, n)} para agentes con >= min_n registros."""
    if df.empty or agent_col not in df.columns or metric_col not in df.columns:
        return {}
    out = {}
    for agent, grp in df.groupby(agent_col):
        if str(agent) in ("nan", ""):
            continue
        n   = len(grp)
        pct = round((grp[metric_col] == good_val).sum() / n * 100, 1)
        out[agent] = (pct, n)
    return out

SOURCES_DEF = {
    "Derivaciones": (_agent_pct(df_deriv,   "Soporte HAINTECH", COL_COMP,               "Si",                      min_ordenes), ACC_DERIV),
    "Oriente":      (_agent_pct(df_oriente, "Soporte HAINTECH", COL_COMP,               "Si",                      min_ordenes), ACC_ORIENTE),
    "EQ Cero":      (_agent_pct(df_cert,    "Soporte HAINTECH", "Estado Solicitud Final","Completada correctamente", min_ordenes), ACC_CERT),
    "NPS Claro":    (_agent_pct(df_nps,     "Soporte",          "Contactado",           "Contactado",               min_ordenes), ACC_NPS),
}

all_agents_matrix = set()
for (data_dict, _) in SOURCES_DEF.values():
    all_agents_matrix.update(data_dict.keys())
all_agents_matrix = sorted(all_agents_matrix)

if all_agents_matrix:
    source_names = list(SOURCES_DEF.keys())
    source_colors = [acc for (_, acc) in SOURCES_DEF.values()]

    # ── Heatmap ──────────────────────────────────────────────────────────────
    z_data, text_data = [], []
    for src_name in source_names:
        data_dict, _ = SOURCES_DEF[src_name]
        z_row, t_row = [], []
        for agent in all_agents_matrix:
            if agent in data_dict:
                pct, n = data_dict[agent]
                z_row.append(pct)
                t_row.append(f"{pct}%<br>n={n}")
            else:
                z_row.append(None)
                t_row.append("—")
        z_data.append(z_row)
        text_data.append(t_row)

    fig_hm = go.Figure(go.Heatmap(
        z=z_data,
        x=all_agents_matrix,
        y=source_names,
        text=text_data,
        texttemplate="%{text}",
        textfont=dict(size=10),
        colorscale=[
            [0.0,  "#C83050"],
            [0.4,  "#BA7517"],
            [0.65, "#1D6FE8"],
            [1.0,  "#0F9B8E"],
        ],
        zmin=0, zmax=100,
        colorbar=dict(
            title="%",
            tickfont=dict(color=TEXT_COLOR, size=10),
            titlefont=dict(color=TEXT_COLOR, size=10),
            thickness=12,
        ),
        hovertemplate="<b>%{x}</b><br>%{y}: %{text}<extra></extra>",
    ))
    fig_hm.update_layout(
        paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY, size=10),
        margin=dict(l=90, r=60, t=10, b=90),
        height=240,
        xaxis=dict(tickangle=-30, gridcolor=GRID_COLOR, linecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR),
    )

    st.markdown('<div class="panel" style="border-color:#1D6FE8">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Mapa de efectividad por fuente</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">% efectividad de cada agente en cada fuente · solo agentes con mín. órdenes configurado</div>', unsafe_allow_html=True)
    st.plotly_chart(fig_hm, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Ranking global promedio ───────────────────────────────────────────────
    global_rows = []
    for agent in all_agents_matrix:
        pcts, vols, src_labels = [], [], []
        for src_name, (data_dict, acc) in SOURCES_DEF.items():
            if agent in data_dict:
                pct, n = data_dict[agent]
                pcts.append(pct)
                vols.append(n)
                src_labels.append(src_name)
        if not pcts:
            continue
        avg_pct  = round(sum(pcts) / len(pcts), 1)
        total_n  = sum(vols)
        n_fuentes = len(pcts)
        global_rows.append({
            "Agente": agent, "Pct_Avg": avg_pct, "Total": total_n,
            "N_Fuentes": n_fuentes, "Fuentes": " · ".join(src_labels),
        })

    if global_rows:
        global_df = pd.DataFrame(global_rows).sort_values("Pct_Avg", ascending=False).reset_index(drop=True)

        col_gl, col_gr = st.columns([1.1, 1.9])

        with col_gl:
            rows_html = ""
            for i, row in global_df.iterrows():
                name   = row["Agente"]
                pct    = row["Pct_Avg"]
                total  = int(row["Total"])
                n_src  = int(row["N_Fuentes"])
                color  = rank_color(pct)
                bar_w  = min(int(pct), 100)
                rows_html += f"""
                <div class="rank-row">
                  {rank_pos_html(i + 1)}
                  <span class="rank-name" title="{name}">{name}</span>
                  <div class="rank-bar-wrap"><div class="rank-bar-fill" style="width:{bar_w}%;background:{color}"></div></div>
                  <span class="rank-metric" style="color:{color}">{pct}%</span>
                  <span class="rank-metric-sm">{total} órd.</span>
                  <span class="rank-metric-sm">{n_src}🔗</span>
                </div>"""
            st.markdown(
                f'<div class="rank-panel" style="border-color:{ACC_GLOBAL};padding:10px 12px">'
                f'<div class="panel-title" style="margin-bottom:8px">Ranking promedio</div>'
                f'{rows_html}</div>',
                unsafe_allow_html=True,
            )
            st.caption("🟢 ≥60%  🟡 40–60%  🔴 <40%  · 🔗 = fuentes activas")

        with col_gr:
            # Barras apiladas por fuente
            fig_gl = go.Figure()
            source_colors_map = {
                "Derivaciones": ACC_DERIV,
                "Oriente":      ACC_ORIENTE,
                "EQ Cero":      ACC_CERT,
                "NPS Claro":    ACC_NPS,
            }
            for src_name, (data_dict, acc) in SOURCES_DEF.items():
                x_vals, y_vals = [], []
                for _, row in global_df.iterrows():
                    agent = row["Agente"]
                    if agent in data_dict:
                        pct, n = data_dict[agent]
                        x_vals.append(agent)
                        y_vals.append(pct)
                    else:
                        x_vals.append(agent)
                        y_vals.append(None)
                fig_gl.add_trace(go.Bar(
                    name=src_name,
                    x=x_vals,
                    y=y_vals,
                    marker_color=acc,
                    text=[f"{v}%" if v is not None else "" for v in y_vals],
                    textposition="inside",
                    textfont=dict(size=9, color="white"),
                ))
            fig_gl.add_hline(y=60, line_dash="dash", line_color="#353545", line_width=1,
                             annotation_text="meta 60%",
                             annotation_font=dict(color="#353545", size=9))
            fig_gl.update_layout(barmode="group")
            chart_layout(fig_gl, height=300)
            fig_gl.update_yaxes(title_text="%", range=[0, 115])
            fig_gl.update_layout(
                margin=dict(l=8, r=8, t=14, b=50),
                legend=dict(orientation="h", y=-0.22, x=0, font=dict(size=10)),
            )
            st.markdown('<div class="panel" style="border-color:#1D6FE8">', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">% Efectividad por agente y fuente</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Comparativa entre fuentes para cada agente</div>', unsafe_allow_html=True)
            st.plotly_chart(fig_gl, use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)

else:
    st.info("Sin datos suficientes para el ranking global con los filtros actuales.")

st.divider()


# ── FUNCIÓN GENÉRICA POR FUENTE ───────────────────────────────────────────────
def render_source(df, agent_col, metric_col, good_val, source_name, accent, min_ord,
                  extra_col=None, extra_colors=None):
    """Renderiza KPIs, ranking, volumen, tendencia y tabla detalle para una fuente."""
    if df.empty or agent_col not in df.columns:
        st.info(f"Sin datos para **{source_name}** con los filtros actuales.")
        return
    if metric_col not in df.columns:
        st.warning(f"Columna '{metric_col}' no encontrada en {source_name}.")
        return

    total     = len(df)
    exitosas  = int((df[metric_col] == good_val).sum())
    no_exit   = total - exitosas
    pct       = round(exitosas / total * 100, 1) if total else 0
    kc        = rank_color(pct)
    n_agents  = df[agent_col].nunique()

    # ── KPIs ─────────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{accent}">
        <div class="kpi-value" style="color:{accent}">{total:,}</div>
        <div class="kpi-label">Total registros</div>
        <div class="kpi-dot" style="background:{accent}"></div>
      </div>
      <div class="kpi-card" style="border-color:#0F9B8E">
        <div class="kpi-value" style="color:#0F9B8E">{exitosas:,}</div>
        <div class="kpi-label">Exitosos</div>
        <div class="kpi-dot" style="background:#0F9B8E"></div>
      </div>
      <div class="kpi-card" style="border-color:#C83050">
        <div class="kpi-value" style="color:#C83050">{no_exit:,}</div>
        <div class="kpi-label">No exitosos</div>
        <div class="kpi-dot" style="background:#C83050"></div>
      </div>
      <div class="kpi-card" style="border-color:{kc}">
        <div class="kpi-value" style="color:{kc}">{pct}%</div>
        <div class="kpi-label">% Efectividad</div>
        <div class="kpi-dot" style="background:{kc}"></div>
      </div>
      <div class="kpi-card" style="border-color:#7F77DD">
        <div class="kpi-value" style="color:#7F77DD">{n_agents}</div>
        <div class="kpi-label">Agentes activos</div>
        <div class="kpi-dot" style="background:#7F77DD"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Ranking + Volumen ─────────────────────────────────────────────────────
    rank_df = compute_rank(df, agent_col, metric_col, good_val)
    rank_filt = rank_df[rank_df["Total"] >= min_ord].copy()

    col_r, col_v = st.columns([1, 1.3])

    with col_r:
        st.markdown(f'<div class="panel" style="border-color:{accent}">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Ranking por agente</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Ordenado por % efectividad</div>', unsafe_allow_html=True)
        if not rank_filt.empty:
            sort_key = st.selectbox(
                "Ordenar por",
                ["% Efectividad", "Total órdenes", "No exitosos"],
                key=f"sort_{source_name}",
            )
            sort_map = {"% Efectividad": "Pct", "Total órdenes": "Total", "No exitosos": "No_Exitosas"}
            rank_sorted = rank_filt.sort_values(sort_map[sort_key], ascending=False).reset_index(drop=True)
            st.markdown(render_rank_html(rank_sorted, agent_col, accent=accent), unsafe_allow_html=True)
            st.caption("🟢 ≥60%  🟡 40–60%  🔴 <40%")
        else:
            st.info("Sin agentes con mín. órdenes requerido.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_v:
        st.markdown(f'<div class="panel" style="border-color:{accent}">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Volumen por agente</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Exitosos vs no exitosos</div>', unsafe_allow_html=True)
        if not rank_filt.empty:
            rank_bar = rank_filt.sort_values("Total", ascending=True)
            bar_h = max(220, len(rank_bar) * 32 + 50)
            fig_vol = go.Figure()
            fig_vol.add_trace(go.Bar(
                name="Exitosos", y=rank_bar[agent_col], x=rank_bar["Exitosas"],
                orientation="h", marker_color="#0F9B8E",
                text=rank_bar["Exitosas"].astype(int),
                textposition="inside", textfont=dict(size=9, color="white"),
            ))
            fig_vol.add_trace(go.Bar(
                name="No exitosos", y=rank_bar[agent_col], x=rank_bar["No_Exitosas"],
                orientation="h", marker_color="#C83050",
                text=rank_bar["No_Exitosas"].astype(int),
                textposition="inside", textfont=dict(size=9, color="white"),
            ))
            fig_vol.update_layout(barmode="stack")
            chart_layout(fig_vol, height=bar_h)
            fig_vol.update_layout(margin=dict(l=8, r=20, t=14, b=8))
            st.plotly_chart(fig_vol, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Tendencia semanal ─────────────────────────────────────────────────────
    if "Semana" in df.columns:
        st.markdown(f'<div class="panel" style="border-color:{accent}">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tendencia semanal por agente</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% efectividad por semana ISO · top 6 agentes por volumen</div>', unsafe_allow_html=True)

        top_agents = df[agent_col].value_counts().nlargest(6).index.tolist()
        fig_trend  = go.Figure()

        for idx, agent in enumerate(top_agents):
            df_a   = df[df[agent_col] == agent]
            weekly = (
                df_a.groupby("Semana")[metric_col]
                .agg(lambda x: round((x == good_val).sum() / len(x) * 100, 1))
                .reset_index()
            )
            weekly.columns = ["Semana", "Pct"]
            weekly = weekly.sort_values("Semana")
            c = TREND_COLORS[idx % len(TREND_COLORS)]
            fig_trend.add_trace(go.Scatter(
                x=weekly["Semana"].astype(str), y=weekly["Pct"],
                name=agent, mode="lines+markers",
                line=dict(color=c, width=2),
                marker=dict(size=5, color=c),
                hovertemplate=f"<b>{agent}</b><br>Semana %{{x}}: %{{y}}%<extra></extra>",
            ))

        fig_trend.add_hline(y=60, line_dash="dash", line_color="#353545", line_width=1,
                            annotation_text="meta 60%",
                            annotation_font=dict(color="#353545", size=9))
        chart_layout(fig_trend, height=250)
        fig_trend.update_yaxes(title_text="%", range=[0, 110])
        fig_trend.update_xaxes(title_text="Semana ISO")
        st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Distribución del campo métrico (si se pide) ───────────────────────────
    if extra_col and extra_col in df.columns and extra_colors:
        st.markdown(f'<div class="panel" style="border-color:{accent}">', unsafe_allow_html=True)
        st.markdown(f'<div class="panel-title">Distribución · {extra_col}</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Conteo por categoría</div>', unsafe_allow_html=True)
        cnt = df[extra_col].value_counts().reset_index()
        cnt.columns = ["Categoria", "N"]
        cnt["Pct"]   = (cnt["N"] / cnt["N"].sum() * 100).round(1)
        cnt["Color"] = cnt["Categoria"].map(extra_colors).fillna("#64748b")
        cnt = cnt.sort_values("N", ascending=True)
        fig_dist = go.Figure(go.Bar(
            x=cnt["N"], y=cnt["Categoria"], orientation="h",
            marker_color=cnt["Color"].tolist(),
            text=cnt.apply(lambda r: f"{r['N']}  ({r['Pct']}%)", axis=1),
            textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
        ))
        chart_layout(fig_dist, height=max(200, len(cnt) * 28 + 50))
        fig_dist.update_layout(showlegend=False, margin=dict(l=8, r=120, t=14, b=8))
        st.plotly_chart(fig_dist, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Tabla detalle por agente ──────────────────────────────────────────────
    with st.expander("Ver tabla completa por agente"):
        tbl = rank_df.copy()
        tbl.columns = [agent_col, "Total", "Exitosos", "No exitosos", "% Efectividad"]
        tbl.index = range(1, len(tbl) + 1)
        st.dataframe(tbl, use_container_width=True, height=min(420, len(tbl) * 35 + 42))
        st.download_button(
            f"⬇ Exportar {source_name} CSV",
            tbl.to_csv().encode("utf-8"),
            f"productividad_{source_name.lower().replace(' ', '_')}.csv",
            "text/csv",
            key=f"dl_{source_name}",
        )


# ── TABS POR FUENTE ───────────────────────────────────────────────────────────
tab_d, tab_o, tab_c, tab_n = st.tabs([
    f"📋  Seguimiento Derivaciones  ({total_deriv})",
    f"🗺  Seguimiento Oriente  ({total_oriente})",
    f"🔧  Certificación EQ Cero  ({total_cert})",
    f"📞  NPS Claro  ({total_nps})",
])

with tab_d:
    render_source(
        df=df_deriv,
        agent_col="Soporte HAINTECH",
        metric_col=COL_COMP,
        good_val="Si",
        source_name="Derivaciones",
        accent=ACC_DERIV,
        min_ord=min_ordenes,
        extra_col="Estado Solicitud Final",
        extra_colors={
            "Completada correctamente":         "#0F9B8E",
            "Pendiente de Contacto":            "#378ADD",
            "Cliente desiste validado":         "#C83050",
            "Sin Moradores validado":           "#BA7517",
            "Problema Comercial validado":      "#D85A30",
            "Sin acceso a vivienda validado":   "#7F77DD",
            "Ductos tapados (Deriva Supervisor)":"#888780",
            "Orden Suspendida":                 "#6A6A85",
        },
    )

with tab_o:
    render_source(
        df=df_oriente,
        agent_col="Soporte HAINTECH",
        metric_col=COL_COMP,
        good_val="Si",
        source_name="Oriente",
        accent=ACC_ORIENTE,
        min_ord=min_ordenes,
        extra_col="Estado Solicitud Final",
        extra_colors={
            "Completada correctamente":         "#0F9B8E",
            "Pendiente de Contacto":            "#378ADD",
            "Cliente desiste validado":         "#C83050",
            "Sin Moradores validado":           "#BA7517",
            "Problema Comercial validado":      "#D85A30",
            "Sin acceso a vivienda validado":   "#7F77DD",
            "Ductos tapados (Deriva Supervisor)":"#888780",
            "Orden Suspendida":                 "#6A6A85",
        },
    )

with tab_c:
    render_source(
        df=df_cert,
        agent_col="Soporte HAINTECH",
        metric_col="Estado Solicitud Final",
        good_val="Completada correctamente",
        source_name="EQ Cero",
        accent=ACC_CERT,
        min_ord=min_ordenes,
        extra_col="Estado Solicitud Final",
        extra_colors=CERT_ESTADOS_COLORS,
    )

with tab_n:
    render_source(
        df=df_nps,
        agent_col="Soporte",
        metric_col="Contactado",
        good_val="Contactado",
        source_name="NPS Claro",
        accent=ACC_NPS,
        min_ord=min_ordenes,
        extra_col="Contactado",
        extra_colors=NPS_CONTACT_COLORS,
    )


# ── FOOTER ────────────────────────────────────────────────────────────────────
ts = datetime.now().strftime("%d/%m/%Y %H:%M")
st.markdown(f"""
<div class="dash-footer">
  <span>Fuentes: Seguimiento Derivaciones · Oriente · Certificación EQ Cero · NPS Claro · Actualización cada 5 min</span>
  <span>HAINTECH · Productividad Soporte · {ts}</span>
</div>
""", unsafe_allow_html=True)
