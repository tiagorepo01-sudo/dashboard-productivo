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


# ── HELPERS COMPARTIDOS POR RENDERS ──────────────────────────────────────────

def _panel_soporte_bar(df, agent_col, metric_col, good_val, accent, key_sfx):
    """Bar horizontal de % efectividad por soporte + línea de meta."""
    ag = compute_rank(df, agent_col, metric_col, good_val).sort_values("Pct", ascending=True)
    if ag.empty:
        st.info("Sin datos de soporte.")
        return
    fig = go.Figure()
    for _, row in ag.iterrows():
        color = rank_color(row["Pct"])
        fig.add_trace(go.Bar(
            x=[row["Pct"]], y=[row[agent_col]], orientation="h",
            marker_color=color,
            text=f"{row['Pct']}%  ({int(row['Exitosas'])}/{int(row['Total'])})",
            textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
            showlegend=False,
        ))
    fig.add_vline(x=60, line_dash="dash", line_color="#353545", line_width=1,
                  annotation_text="meta 60%", annotation_font=dict(color="#353545", size=9),
                  annotation_position="top")
    chart_layout(fig, height=max(200, len(ag) * 36 + 50))
    fig.update_xaxes(range=[0, 125], title_text="%")
    fig.update_layout(margin=dict(l=8, r=130, t=14, b=8), showlegend=False)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _panel_ranking_html(df, agent_col, metric_col, good_val, min_ord, accent, key_sfx):
    """Ranking HTML con medallas y selectbox de orden."""
    rank_df   = compute_rank(df, agent_col, metric_col, good_val)
    rank_filt = rank_df[rank_df["Total"] >= min_ord].copy()
    if rank_filt.empty:
        st.info("Sin agentes con mínimo de órdenes requerido.")
        return
    sort_key = st.selectbox(
        "Ordenar por",
        ["% Efectividad", "Total órdenes", "No exitosos"],
        key=f"sort_{key_sfx}",
    )
    sort_map = {"% Efectividad": "Pct", "Total órdenes": "Total", "No exitosos": "No_Exitosas"}
    ranked = rank_filt.sort_values(sort_map[sort_key], ascending=False).reset_index(drop=True)
    st.markdown(render_rank_html(ranked, agent_col, accent=accent), unsafe_allow_html=True)
    st.caption("🟢 ≥60%  🟡 40–60%  🔴 <40%")
    with st.expander("Ver tabla completa"):
        tbl = ranked.copy()
        tbl.columns = [agent_col, "Total", "Exitosos", "No exitosos", "% Efectividad"]
        tbl.index = range(1, len(tbl) + 1)
        st.dataframe(tbl, use_container_width=True, height=min(380, len(tbl) * 35 + 42))
        st.download_button(
            "⬇ Exportar CSV",
            tbl.to_csv().encode("utf-8"),
            f"soporte_{key_sfx}.csv", "text/csv",
            key=f"dl_{key_sfx}",
        )


def _tendencia_semanal(df, agent_col, metric_col, good_val, accent):
    """Línea de % efectividad semanal por agente (top 6 por volumen)."""
    if "Semana" not in df.columns or df.empty:
        return
    top_agents = df[agent_col].value_counts().nlargest(6).index.tolist()
    fig = go.Figure()
    for idx, agent in enumerate(top_agents):
        df_a = df[df[agent_col] == agent]
        weekly = (
            df_a.groupby("Semana")[metric_col]
            .agg(lambda x: round((x == good_val).sum() / len(x) * 100, 1))
            .reset_index()
        )
        weekly.columns = ["Semana", "Pct"]
        c = TREND_COLORS[idx % len(TREND_COLORS)]
        fig.add_trace(go.Scatter(
            x=weekly["Semana"].sort_values().astype(str), y=weekly.sort_values("Semana")["Pct"],
            name=agent, mode="lines+markers",
            line=dict(color=c, width=2), marker=dict(size=5, color=c),
            hovertemplate=f"<b>{agent}</b><br>Sem %{{x}}: %{{y}}%<extra></extra>",
        ))
    fig.add_hline(y=60, line_dash="dash", line_color="#353545", line_width=1,
                  annotation_text="meta 60%", annotation_font=dict(color="#353545", size=9))
    chart_layout(fig, height=240)
    fig.update_yaxes(title_text="%", range=[0, 110])
    fig.update_xaxes(title_text="Semana ISO")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


# ── RENDER: SEGUIMIENTO (Derivaciones y Oriente) ──────────────────────────────
SEG_ESTADO_FIN_COLORS = {
    "Completada correctamente":           "#0F9B8E",
    "Pendiente de Contacto":              "#378ADD",
    "Cliente desiste validado":           "#C83050",
    "Sin Moradores validado":             "#BA7517",
    "Problema Comercial validado":        "#D85A30",
    "Sin acceso a vivienda validado":     "#7F77DD",
    "Ductos tapados (Deriva Supervisor)": "#888780",
    "NAP Problema ubicación validado":    "#D85A30",
    "Cliente reagenda validado":          "#4A90D9",
    "Orden Suspendida":                   "#6A6A85",
}
SEG_ESTADO_INI_COLORS = {
    "Cliente reagenda validado":  "#378ADD",
    "Sin Moradores validado":     "#BA7517",
    "Cliente desiste validado":   "#C83050",
}
GESTION_COLORS = {"INTERNO": "#1D6FE8", "HAINTECH": "#0F9B8E"}


def render_seguimiento(df, source_name, accent, min_ord):
    if df.empty:
        st.info(f"Sin datos para {source_name} con los filtros actuales.")
        return

    # ── KPIs ─────────────────────────────────────────────────────────────────
    total      = len(df)
    comp       = int((df[COL_COMP] == "Si").sum()) if COL_COMP in df.columns else 0
    no_comp    = total - comp
    pct        = round(comp / total * 100, 1) if total else 0
    kc         = rank_color(pct)
    prom_deriv = round(df[COL_DERIV].mean(), 1) if COL_DERIV in df.columns and not df[COL_DERIV].isna().all() else 0
    haintech   = int((df[COL_GESTION] == "HAINTECH").sum()) if COL_GESTION in df.columns else 0

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{accent}">
        <div class="kpi-value" style="color:{accent}">{total:,}</div>
        <div class="kpi-label">Total órdenes</div><div class="kpi-dot" style="background:{accent}"></div>
      </div>
      <div class="kpi-card" style="border-color:#0F9B8E">
        <div class="kpi-value" style="color:#0F9B8E">{comp:,}</div>
        <div class="kpi-label">Completadas</div><div class="kpi-dot" style="background:#0F9B8E"></div>
      </div>
      <div class="kpi-card" style="border-color:#C83050">
        <div class="kpi-value" style="color:#C83050">{no_comp:,}</div>
        <div class="kpi-label">No completadas</div><div class="kpi-dot" style="background:#C83050"></div>
      </div>
      <div class="kpi-card" style="border-color:{kc}">
        <div class="kpi-value" style="color:{kc}">{pct}%</div>
        <div class="kpi-label">% Completitud</div><div class="kpi-dot" style="background:{kc}"></div>
      </div>
      <div class="kpi-card" style="border-color:#BA7517">
        <div class="kpi-value" style="color:#BA7517">{prom_deriv}x</div>
        <div class="kpi-label">Prom. derivaciones</div><div class="kpi-dot" style="background:#BA7517"></div>
      </div>
      <div class="kpi-card" style="border-color:#7F77DD">
        <div class="kpi-value" style="color:#7F77DD">{haintech}</div>
        <div class="kpi-label">Gestión HAINTECH</div><div class="kpi-dot" style="background:#7F77DD"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    p = f'style="border-color:{accent}"'

    # ── Fila 1: semanal · estado inicial · completitud diaria ─────────────────
    c1, c2, c3 = st.columns([1.1, 1.6, 1.3])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Completadas vs no completadas por semana</div>', unsafe_allow_html=True)
        if COL_COMP in df.columns and "Semana" in df.columns:
            pvt = df.groupby(["Semana", COL_COMP]).size().unstack(fill_value=0).reset_index().sort_values("Semana")
            for c in ["Si", "No"]:
                if c not in pvt.columns: pvt[c] = 0
            fig_sem = go.Figure()
            fig_sem.add_trace(go.Bar(name="Completada", x=pvt["Semana"].astype(str), y=pvt["Si"],
                                     marker_color="#0F9B8E", text=pvt["Si"], textposition="inside",
                                     textfont=dict(size=10, color="white")))
            fig_sem.add_trace(go.Bar(name="No completada", x=pvt["Semana"].astype(str), y=pvt["No"],
                                     marker_color="#C83050", text=pvt["No"], textposition="inside",
                                     textfont=dict(size=10, color="white")))
            fig_sem.update_layout(barmode="stack")
            chart_layout(fig_sem, height=220)
            fig_sem.update_xaxes(title_text="Semana ISO")
            st.plotly_chart(fig_sem, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Estado solicitud inicial</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución de motivos de entrada</div>', unsafe_allow_html=True)
        if "Estado Solicitud Inicial" in df.columns:
            tab_bar, tab_pie = st.tabs(["Barras", "Donut"])
            cnt = df["Estado Solicitud Inicial"].value_counts().reset_index()
            cnt.columns = ["Estado", "N"]
            cnt["Pct"]   = (cnt["N"] / cnt["N"].sum() * 100).round(1)
            cnt["Color"] = cnt["Estado"].map(SEG_ESTADO_INI_COLORS).fillna("#64748b")
            cnt = cnt.sort_values("N", ascending=True)
            with tab_bar:
                fig_est = go.Figure(go.Bar(
                    x=cnt["N"], y=cnt["Estado"], orientation="h",
                    marker_color=cnt["Color"].tolist(),
                    text=cnt.apply(lambda r: f"{r['N']}  {r['Pct']}%", axis=1),
                    textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
                ))
                chart_layout(fig_est, height=280)
                fig_est.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                st.plotly_chart(fig_est, use_container_width=True, config={"displayModeBar": False})
            with tab_pie:
                fig_pie = go.Figure(go.Pie(
                    labels=cnt["Estado"], values=cnt["N"], hole=0.55,
                    marker_colors=cnt["Color"].tolist(),
                    textfont=dict(size=10), textinfo="percent",
                ))
                fig_pie.add_annotation(text=f"<b>{total}</b><br><span style='font-size:9px'>órdenes</span>",
                                       x=0.5, y=0.5, showarrow=False,
                                       font=dict(size=14, color="white", family="Barlow Condensed"))
                fig_pie.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                                      margin=dict(l=0, r=0, t=0, b=0), height=280,
                                      legend=dict(bgcolor=CHART_BG, font=dict(size=9), x=1.0, y=0.5))
                st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c3:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por día</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Tendencia diaria de completitud</div>', unsafe_allow_html=True)
        if COL_COMP in df.columns:
            daily = (df.groupby("Fecha")
                       .agg(Total=("Fecha", "count"), Comp=(COL_COMP, lambda x: (x == "Si").sum()))
                       .reset_index().sort_values("Fecha"))
            daily["Pct_C"]  = (daily["Comp"]  / daily["Total"] * 100).round(1)
            daily["Pct_NC"] = (100 - daily["Pct_C"]).round(1)
            fig_dia = go.Figure()
            fig_dia.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_C"], name="% Completada",
                                         mode="lines+markers", line=dict(color="#0F9B8E", width=2),
                                         fill="tozeroy", fillcolor="rgba(15,155,142,0.08)"))
            fig_dia.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_NC"], name="% No completada",
                                         mode="lines+markers", line=dict(color="#C83050", width=2, dash="dot")))
            fig_dia.add_hline(y=50, line_dash="dash", line_color="#353545", line_width=1,
                              annotation_text="50%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig_dia, height=280)
            fig_dia.update_yaxes(title_text="%", range=[0, 108])
            st.plotly_chart(fig_dia, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 2: soporte · gestión · derivaciones ──────────────────────────────
    c4, c5, c6 = st.columns([1.2, 0.9, 1.9])

    with c4:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Completitud por Soporte HAINTECH</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% completitud por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and COL_COMP in df.columns:
            _panel_soporte_bar(df, "Soporte HAINTECH", COL_COMP, "Si", accent, f"seg_sop_{source_name}")
        st.markdown('</div>', unsafe_allow_html=True)

    with c5:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tipo de gestión</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">INTERNO vs HAINTECH</div>', unsafe_allow_html=True)
        if COL_GESTION in df.columns:
            gest_cnt = df[COL_GESTION].value_counts().reset_index()
            gest_cnt.columns = ["Gestión", "N"]
            gest_colors = [GESTION_COLORS.get(g, "#64748b") for g in gest_cnt["Gestión"]]
            fig_gest = go.Figure(go.Pie(
                labels=gest_cnt["Gestión"], values=gest_cnt["N"], hole=0.55,
                marker_colors=gest_colors, textfont=dict(size=10), textinfo="percent+value",
            ))
            fig_gest.add_annotation(text=f"<b>{total}</b><br><span style='font-size:9px'>órdenes</span>",
                                    x=0.5, y=0.5, showarrow=False,
                                    font=dict(size=14, color="white", family="Barlow Condensed"))
            fig_gest.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                                   margin=dict(l=0, r=0, t=0, b=30), height=260,
                                   legend=dict(bgcolor=CHART_BG, font=dict(size=10), orientation="h",
                                               yanchor="bottom", y=-0.18, xanchor="center", x=0.5))
            st.plotly_chart(fig_gest, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c6:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Veces derivado · distribución</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Número de veces que el cliente fue derivado</div>', unsafe_allow_html=True)
        if COL_DERIV in df.columns:
            deriv_cnt = (df[COL_DERIV].dropna().astype(int).value_counts().sort_index().reset_index())
            deriv_cnt.columns = ["Veces", "N"]
            deriv_cnt["Pct"] = (deriv_cnt["N"] / deriv_cnt["N"].sum() * 100).round(1)
            def _dc(v):
                return "#0F9B8E" if v <= 1 else ("#BA7517" if v <= 3 else "#C83050")
            fig_der = go.Figure(go.Bar(
                x=deriv_cnt["Veces"].astype(str), y=deriv_cnt["N"],
                marker_color=[_dc(v) for v in deriv_cnt["Veces"]],
                text=deriv_cnt.apply(lambda r: f"{r['N']} ({r['Pct']}%)", axis=1),
                textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
            ))
            chart_layout(fig_der, height=260)
            fig_der.update_xaxes(title_text="Número de derivaciones")
            fig_der.update_yaxes(title_text="Órdenes")
            fig_der.update_layout(showlegend=False)
            st.plotly_chart(fig_der, use_container_width=True, config={"displayModeBar": False})
            st.caption("🟢 1 derivación   🟡 2–3   🔴 4+")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 3: estado final ──────────────────────────────────────────────────
    if "Estado Solicitud Final" in df.columns:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Estado solicitud final · distribución</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Resultado final de las órdenes</div>', unsafe_allow_html=True)
        fin = (df["Estado Solicitud Final"].replace("nan", pd.NA).dropna()
               .value_counts().reset_index())
        fin.columns = ["Estado", "N"]
        fin["Pct"]   = (fin["N"] / fin["N"].sum() * 100).round(1)
        fin["Color"] = fin["Estado"].map(SEG_ESTADO_FIN_COLORS).fillna("#64748b")
        fin = fin.sort_values("N", ascending=True)
        fig_fin = go.Figure(go.Bar(
            x=fin["N"], y=fin["Estado"], orientation="h",
            marker_color=fin["Color"].tolist(),
            text=fin.apply(lambda r: f"{r['N']}  ({r['Pct']}%)", axis=1),
            textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
        ))
        chart_layout(fig_fin, height=max(200, len(fin) * 28 + 50))
        fig_fin.update_layout(showlegend=False, margin=dict(l=8, r=110, t=14, b=8))
        fig_fin.update_xaxes(title_text="Órdenes")
        st.plotly_chart(fig_fin, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Ranking soporte HAINTECH ──────────────────────────────────────────────
    if "Soporte HAINTECH" in df.columns and COL_COMP in df.columns:
        st.markdown(
            f'<div class="panel-title" style="color:white;font-family:\'Barlow Condensed\',sans-serif;'
            f'font-size:15px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;'
            f'margin:14px 0 8px;border-left:3px solid {accent};padding-left:10px">'
            f'🏆 RANKING · SOPORTE HAINTECH · {source_name.upper()}</div>',
            unsafe_allow_html=True,
        )
        _panel_ranking_html(df, "Soporte HAINTECH", COL_COMP, "Si", min_ord, accent, f"seg_{source_name}")


# ── RENDER: CERTIFICACIÓN EQ CERO ────────────────────────────────────────────
def render_cert(df, accent, min_ord):
    if df.empty:
        st.info("Sin datos para EQ Cero con los filtros actuales.")
        return

    total     = len(df)
    comp_ok   = int((df["Estado Solicitud Final"] == "Completada correctamente").sum()) if "Estado Solicitud Final" in df.columns else 0
    sin_asist = int((df["Estado Solicitud Final"] == "Completada sin Asistencia").sum()) if "Estado Solicitud Final" in df.columns else 0
    pct       = round(comp_ok / total * 100, 1) if total else 0
    kc        = rank_color(pct)
    n_sop     = df["Soporte HAINTECH"].nunique() if "Soporte HAINTECH" in df.columns else 0

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{accent}">
        <div class="kpi-value" style="color:{accent}">{total:,}</div>
        <div class="kpi-label">Total órdenes</div><div class="kpi-dot" style="background:{accent}"></div>
      </div>
      <div class="kpi-card" style="border-color:#0F9B8E">
        <div class="kpi-value" style="color:#0F9B8E">{comp_ok:,}</div>
        <div class="kpi-label">Completadas correctamente</div><div class="kpi-dot" style="background:#0F9B8E"></div>
      </div>
      <div class="kpi-card" style="border-color:#378ADD">
        <div class="kpi-value" style="color:#378ADD">{sin_asist:,}</div>
        <div class="kpi-label">Completadas sin asistencia</div><div class="kpi-dot" style="background:#378ADD"></div>
      </div>
      <div class="kpi-card" style="border-color:{kc}">
        <div class="kpi-value" style="color:{kc}">{pct}%</div>
        <div class="kpi-label">% Completitud</div><div class="kpi-dot" style="background:{kc}"></div>
      </div>
      <div class="kpi-card" style="border-color:#7F77DD">
        <div class="kpi-value" style="color:#7F77DD">{n_sop}</div>
        <div class="kpi-label">Agentes soporte</div><div class="kpi-dot" style="background:#7F77DD"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    p = f'style="border-color:{accent}"'

    # ── Fila 1: semanal · estado final · tendencia diaria ─────────────────────
    c1, c2, c3 = st.columns([1.1, 1.6, 1.3])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        if "Estado Solicitud Final" in df.columns and "Semana" in df.columns:
            comp_col = "Estado Solicitud Final"
            pvt = df.groupby(["Semana", comp_col]).size().unstack(fill_value=0).reset_index().sort_values("Semana")
            comp_ok_col = "Completada correctamente"
            if comp_ok_col not in pvt.columns:
                pvt[comp_ok_col] = 0
            otras_cols = [c for c in pvt.columns if c not in ["Semana", comp_ok_col]]
            pvt["Otras"] = pvt[otras_cols].sum(axis=1)
            fig_sem = go.Figure()
            fig_sem.add_trace(go.Bar(name="Completada OK", x=pvt["Semana"].astype(str), y=pvt[comp_ok_col],
                                     marker_color="#0F9B8E", text=pvt[comp_ok_col], textposition="inside",
                                     textfont=dict(size=9, color="white")))
            fig_sem.add_trace(go.Bar(name="Otras", x=pvt["Semana"].astype(str), y=pvt["Otras"],
                                     marker_color="#C83050", text=pvt["Otras"], textposition="inside",
                                     textfont=dict(size=9, color="white")))
            fig_sem.update_layout(barmode="stack")
            chart_layout(fig_sem, height=220)
            st.plotly_chart(fig_sem, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Estado solicitud final</div>', unsafe_allow_html=True)
        if "Estado Solicitud Final" in df.columns:
            tab_bar, tab_pie = st.tabs(["Barras", "Donut"])
            cnt = df["Estado Solicitud Final"].value_counts().reset_index()
            cnt.columns = ["Estado", "N"]
            cnt["Pct"]   = (cnt["N"] / cnt["N"].sum() * 100).round(1)
            cnt["Color"] = cnt["Estado"].map(CERT_ESTADOS_COLORS).fillna("#64748b")
            cnt_asc = cnt.sort_values("N", ascending=True)
            with tab_bar:
                fig_est = go.Figure(go.Bar(
                    x=cnt_asc["N"], y=cnt_asc["Estado"], orientation="h",
                    marker_color=cnt_asc["Color"].tolist(),
                    text=cnt_asc.apply(lambda r: f"{r['N']}  {r['Pct']}%", axis=1),
                    textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
                ))
                chart_layout(fig_est, height=280)
                fig_est.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                st.plotly_chart(fig_est, use_container_width=True, config={"displayModeBar": False})
            with tab_pie:
                fig_pie = go.Figure(go.Pie(
                    labels=cnt["Estado"], values=cnt["N"], hole=0.55,
                    marker_colors=cnt["Color"].tolist(), textfont=dict(size=10), textinfo="percent",
                ))
                fig_pie.add_annotation(text=f"<b>{total}</b>", x=0.5, y=0.5, showarrow=False,
                                       font=dict(size=14, color="white", family="Barlow Condensed"))
                fig_pie.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                                      margin=dict(l=0, r=0, t=0, b=0), height=280,
                                      legend=dict(bgcolor=CHART_BG, font=dict(size=9), x=1.0, y=0.5))
                st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c3:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tendencia de completitud</div>', unsafe_allow_html=True)
        if "Estado Solicitud Final" in df.columns:
            daily = (df.groupby("Fecha")
                       .agg(Total=("Fecha", "count"),
                            Comp=("Estado Solicitud Final", lambda x: (x == "Completada correctamente").sum()))
                       .reset_index().sort_values("Fecha"))
            daily["Pct"] = (daily["Comp"] / daily["Total"] * 100).round(1)
            fig_dia = go.Figure(go.Scatter(
                x=daily["Fecha"], y=daily["Pct"], mode="lines+markers",
                line=dict(color=accent, width=2), marker=dict(size=5),
                fill="tozeroy", fillcolor=f"rgba(232,137,29,0.08)",
            ))
            fig_dia.add_hline(y=60, line_dash="dash", line_color="#353545", line_width=1,
                              annotation_text="60%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig_dia, height=280)
            fig_dia.update_yaxes(title_text="%", range=[0, 108])
            st.plotly_chart(fig_dia, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 2: soporte · técnico ─────────────────────────────────────────────
    c4, c5 = st.columns([1, 1])

    with c4:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Completitud por Soporte HAINTECH</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% órdenes completadas correctamente por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and "Estado Solicitud Final" in df.columns:
            _panel_soporte_bar(df, "Soporte HAINTECH", "Estado Solicitud Final",
                               "Completada correctamente", accent, "cert_sop")
        st.markdown('</div>', unsafe_allow_html=True)

    with c5:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Completitud por técnico</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% completitud por Nombre Técnico</div>', unsafe_allow_html=True)
        if "Nombre Tecnico" in df.columns and "Estado Solicitud Final" in df.columns:
            _panel_soporte_bar(df, "Nombre Tecnico", "Estado Solicitud Final",
                               "Completada correctamente", "#7F77DD", "cert_tec")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Tendencia semanal por soporte ─────────────────────────────────────────
    if "Soporte HAINTECH" in df.columns and "Estado Solicitud Final" in df.columns:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tendencia semanal · Soporte HAINTECH</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% completitud por semana ISO · top 6 agentes por volumen</div>', unsafe_allow_html=True)
        _tendencia_semanal(df, "Soporte HAINTECH", "Estado Solicitud Final",
                           "Completada correctamente", accent)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Ranking soporte ───────────────────────────────────────────────────────
    if "Soporte HAINTECH" in df.columns and "Estado Solicitud Final" in df.columns:
        st.markdown(
            f'<div class="panel-title" style="color:white;font-family:\'Barlow Condensed\',sans-serif;'
            f'font-size:15px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;'
            f'margin:14px 0 8px;border-left:3px solid {accent};padding-left:10px">'
            f'🏆 RANKING · SOPORTE HAINTECH · CERTIFICACIÓN EQ CERO</div>',
            unsafe_allow_html=True,
        )
        _panel_ranking_html(df, "Soporte HAINTECH", "Estado Solicitud Final",
                            "Completada correctamente", min_ord, accent, "cert")


# ── RENDER: NPS CLARO ─────────────────────────────────────────────────────────
def render_nps(df, accent, min_ord):
    if df.empty:
        st.info("Sin datos para NPS Claro con los filtros actuales.")
        return

    total      = len(df)
    contact    = int((df["Contactado"] == "Contactado").sum()) if "Contactado" in df.columns else 0
    no_contact = int((df["Contactado"] == "No Contactado").sum()) if "Contactado" in df.columns else 0
    intento3   = int((df["Contactado"] == "Intento 3").sum()) if "Contactado" in df.columns else 0
    pct        = round(contact / total * 100, 1) if total else 0
    kc         = rank_color(pct)
    n_sop      = df["Soporte"].nunique() if "Soporte" in df.columns else 0

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{accent}">
        <div class="kpi-value" style="color:{accent}">{total:,}</div>
        <div class="kpi-label">Total asignados</div><div class="kpi-dot" style="background:{accent}"></div>
      </div>
      <div class="kpi-card" style="border-color:#0F9B8E">
        <div class="kpi-value" style="color:#0F9B8E">{contact:,}</div>
        <div class="kpi-label">Contactados</div><div class="kpi-dot" style="background:#0F9B8E"></div>
      </div>
      <div class="kpi-card" style="border-color:#C83050">
        <div class="kpi-value" style="color:#C83050">{no_contact:,}</div>
        <div class="kpi-label">No contactados</div><div class="kpi-dot" style="background:#C83050"></div>
      </div>
      <div class="kpi-card" style="border-color:{kc}">
        <div class="kpi-value" style="color:{kc}">{pct}%</div>
        <div class="kpi-label">% Efectividad contacto</div><div class="kpi-dot" style="background:{kc}"></div>
      </div>
      <div class="kpi-card" style="border-color:#BA7517">
        <div class="kpi-value" style="color:#BA7517">{intento3:,}</div>
        <div class="kpi-label">Intento 3</div><div class="kpi-dot" style="background:#BA7517"></div>
      </div>
      <div class="kpi-card" style="border-color:#7F77DD">
        <div class="kpi-value" style="color:#7F77DD">{n_sop}</div>
        <div class="kpi-label">Agentes soporte</div><div class="kpi-dot" style="background:#7F77DD"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    p = f'style="border-color:{accent}"'

    # ── Fila 1: semanal · distribución contacto · tendencia diaria ────────────
    c1, c2, c3 = st.columns([1.1, 1.6, 1.3])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        if "Contactado" in df.columns and "Semana" in df.columns:
            pvt = df.groupby(["Semana", "Contactado"]).size().unstack(fill_value=0).reset_index().sort_values("Semana")
            fig_sem = go.Figure()
            for cat, color in [("Contactado","#0F9B8E"),("No Contactado","#C83050"),("Intento 3","#BA7517")]:
                if cat in pvt.columns:
                    fig_sem.add_trace(go.Bar(name=cat, x=pvt["Semana"].astype(str), y=pvt[cat],
                                             marker_color=color, text=pvt[cat], textposition="inside",
                                             textfont=dict(size=9, color="white")))
            fig_sem.update_layout(barmode="stack")
            chart_layout(fig_sem, height=220)
            st.plotly_chart(fig_sem, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Distribución de contacto</div>', unsafe_allow_html=True)
        if "Contactado" in df.columns:
            tab_bar, tab_pie = st.tabs(["Barras", "Donut"])
            cnt = df["Contactado"].value_counts().reset_index()
            cnt.columns = ["Estado", "N"]
            cnt["Pct"]   = (cnt["N"] / cnt["N"].sum() * 100).round(1)
            cnt["Color"] = cnt["Estado"].map(NPS_CONTACT_COLORS).fillna("#64748b")
            with tab_bar:
                fig_bar = go.Figure(go.Bar(
                    x=cnt.sort_values("N", ascending=True)["N"],
                    y=cnt.sort_values("N", ascending=True)["Estado"],
                    orientation="h",
                    marker_color=cnt.sort_values("N", ascending=True)["Color"].tolist(),
                    text=cnt.sort_values("N", ascending=True).apply(lambda r: f"{r['N']}  {r['Pct']}%", axis=1),
                    textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
                ))
                chart_layout(fig_bar, height=280)
                fig_bar.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})
            with tab_pie:
                fig_pie = go.Figure(go.Pie(
                    labels=cnt["Estado"], values=cnt["N"], hole=0.55,
                    marker_colors=cnt["Color"].tolist(), textfont=dict(size=10), textinfo="percent+value",
                ))
                fig_pie.add_annotation(text=f"<b>{total}</b>", x=0.5, y=0.5, showarrow=False,
                                       font=dict(size=14, color="white", family="Barlow Condensed"))
                fig_pie.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                                      margin=dict(l=0, r=0, t=0, b=0), height=280,
                                      legend=dict(bgcolor=CHART_BG, font=dict(size=9), x=1.0, y=0.5))
                st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with c3:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tendencia de efectividad</div>', unsafe_allow_html=True)
        if "Contactado" in df.columns:
            daily = (df.groupby("Fecha")
                       .agg(Total=("Fecha", "count"),
                            Cont=("Contactado", lambda x: (x == "Contactado").sum()))
                       .reset_index().sort_values("Fecha"))
            daily["Pct"] = (daily["Cont"] / daily["Total"] * 100).round(1)
            fig_dia = go.Figure(go.Scatter(
                x=daily["Fecha"], y=daily["Pct"], mode="lines+markers",
                line=dict(color=accent, width=2), marker=dict(size=5),
                fill="tozeroy", fillcolor="rgba(200,16,46,0.08)",
            ))
            fig_dia.add_hline(y=60, line_dash="dash", line_color="#353545", line_width=1,
                              annotation_text="60%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig_dia, height=280)
            fig_dia.update_yaxes(title_text="%", range=[0, 108])
            st.plotly_chart(fig_dia, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 2: soporte · área ────────────────────────────────────────────────
    c4, c5 = st.columns([1, 1])

    with c4:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Efectividad por Soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% contactados por agente soporte</div>', unsafe_allow_html=True)
        if "Soporte" in df.columns and "Contactado" in df.columns:
            _panel_soporte_bar(df, "Soporte", "Contactado", "Contactado", accent, "nps_sop")
        st.markdown('</div>', unsafe_allow_html=True)

    with c5:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Distribución por área</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen de casos por área responsable</div>', unsafe_allow_html=True)
        if "Area" in df.columns:
            area_cnt = df["Area"].value_counts().reset_index()
            area_cnt.columns = ["Area", "N"]
            area_cnt["Pct"] = (area_cnt["N"] / area_cnt["N"].sum() * 100).round(1)
            area_cnt = area_cnt.sort_values("N", ascending=True)
            fig_area = go.Figure(go.Bar(
                x=area_cnt["N"], y=area_cnt["Area"], orientation="h",
                marker_color=accent,
                text=area_cnt.apply(lambda r: f"{r['N']}  ({r['Pct']}%)", axis=1),
                textposition="outside", textfont=dict(size=10, color=TEXT_COLOR),
            ))
            chart_layout(fig_area, height=max(200, len(area_cnt) * 28 + 50))
            fig_area.update_layout(showlegend=False, margin=dict(l=8, r=110, t=14, b=8))
            st.plotly_chart(fig_area, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Tendencia semanal por soporte ─────────────────────────────────────────
    if "Soporte" in df.columns and "Contactado" in df.columns:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tendencia semanal · Soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% efectividad de contacto por semana · top 6 agentes</div>', unsafe_allow_html=True)
        _tendencia_semanal(df, "Soporte", "Contactado", "Contactado", accent)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Ranking soporte ───────────────────────────────────────────────────────
    if "Soporte" in df.columns and "Contactado" in df.columns:
        st.markdown(
            f'<div class="panel-title" style="color:white;font-family:\'Barlow Condensed\',sans-serif;'
            f'font-size:15px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;'
            f'margin:14px 0 8px;border-left:3px solid {accent};padding-left:10px">'
            f'🏆 RANKING · SOPORTE · NPS CLARO</div>',
            unsafe_allow_html=True,
        )
        _panel_ranking_html(df, "Soporte", "Contactado", "Contactado", min_ord, accent, "nps")


# ── TABS ──────────────────────────────────────────────────────────────────────
tab_d, tab_o, tab_c, tab_n = st.tabs([
    f"📋  Seguimiento Derivaciones  ({total_deriv})",
    f"🗺  Seguimiento Oriente  ({total_oriente})",
    f"🔧  Certificación EQ Cero  ({total_cert})",
    f"📞  NPS Claro  ({total_nps})",
])

with tab_d:
    render_seguimiento(df_deriv, "Derivaciones", ACC_DERIV, min_ordenes)

with tab_o:
    render_seguimiento(df_oriente, "Oriente", ACC_ORIENTE, min_ordenes)

with tab_c:
    render_cert(df_cert, ACC_CERT, min_ordenes)

with tab_n:
    render_nps(df_nps, ACC_NPS, min_ordenes)



# ── FOOTER ────────────────────────────────────────────────────────────────────
ts = datetime.now().strftime("%d/%m/%Y %H:%M")
st.markdown(f"""
<div class="dash-footer">
  <span>Fuentes: Seguimiento Derivaciones · Oriente · Certificación EQ Cero · NPS Claro · Actualización cada 5 min</span>
  <span>HAINTECH · Productividad Soporte · {ts}</span>
</div>
""", unsafe_allow_html=True)
