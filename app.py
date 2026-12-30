import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, date
import io
import html as _html
from rut_logic import process_raw_rut_df, compute_rut_repetidos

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
ACC_QA      = "#0EA5E9"
ACC_RUT     = "#F59E0B"

COL_COMP    = "¿Se logra completar la migración?"
COL_GESTION = "Gestion"
COL_DERIV   = "Veces que cliente ha sido derivado"
COL_INTERV  = "¿Se requiere intervenir al tecnico?"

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


@st.cache_data(ttl=300, show_spinner="Cargando QA Migración…")
def load_qa():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=879767691"
    df  = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    if "SF" in df.columns:
        df.rename(columns={"SF": "Fecha"}, inplace=True)
    elif "Fecha inicial" in df.columns:
        df.rename(columns={"Fecha inicial": "Fecha"}, inplace=True)
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    for col in [COL_COMP, COL_INTERV, "Estado Solicitud Inicial",
                "Estado Solicitud Final", "Soporte HAINTECH", "Tecnico Auditado"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


@st.cache_data(ttl=300, show_spinner="Cargando RUT repetidos…")
def load_rut_repetidos():
    """
    Lee la hoja BDD AY_MIGRA completa como texto para preservar los números
    de fila reales de Google Sheets antes de cualquier filtro o limpieza.
    La fila 1 es el encabezado; los datos empiezan en la fila 2.
    """
    url = (
        f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}"
        "/export?format=csv&gid=771851816"
    )
    try:
        df = pd.read_csv(
            url,
            dtype=str,
            encoding="utf-8",
            on_bad_lines="skip",
            skip_blank_lines=False,
            keep_default_na=False,
        )
    except Exception as e:
        return pd.DataFrame(), str(e)
    df.columns = df.columns.str.strip()
    # Asignar número de fila real ANTES de cualquier filtro (encabezado = fila 1)
    df["_fila"] = range(2, len(df) + 2)
    return df, None


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-section">Fuentes de datos</div>', unsafe_allow_html=True)

    df_deriv_raw   = load_seg_deriv()
    df_oriente_raw = load_seg_oriente()
    df_cert_raw    = load_cert()
    df_nps_raw     = load_nps()
    df_qa_raw      = load_qa()
    df_rut_raw, _rut_load_err = load_rut_repetidos()

    # ── Rango de fechas global ────────────────────────────────────────────────
    all_dates = pd.concat([
        df_deriv_raw["Fecha"],
        df_oriente_raw["Fecha"],
        df_cert_raw["Fecha"],
        df_nps_raw["Fecha"],
        df_qa_raw["Fecha"],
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
        df_nps_raw["Semana"].dropna().unique().tolist() +
        df_qa_raw["Semana"].dropna().unique().tolist()
    ))
    semanas_sel = st.multiselect("Semanas ISO", all_semanas, default=all_semanas)

    # ── Agentes ───────────────────────────────────────────────────────────────
    agents_haintech = sorted(set(
        df_deriv_raw["Soporte HAINTECH"].dropna().unique().tolist() +
        df_oriente_raw["Soporte HAINTECH"].dropna().unique().tolist() +
        df_cert_raw["Soporte HAINTECH"].dropna().unique().tolist() +
        (df_qa_raw["Soporte HAINTECH"].dropna().unique().tolist() if "Soporte HAINTECH" in df_qa_raw.columns else [])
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
df_qa      = apply_filters(df_qa_raw,      "Soporte HAINTECH")


total_deriv   = len(df_deriv)
total_oriente = len(df_oriente)
total_cert    = len(df_cert)
total_nps     = len(df_nps)
total_qa      = len(df_qa)
total_global  = total_deriv + total_oriente + total_cert + total_nps + total_qa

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



# ── HELPERS COMPARTIDOS POR RENDERS ──────────────────────────────────────────

def _panel_volumen_soporte(df, agent_col, accent, key_sfx):
    """Bar horizontal de volumen (#órdenes) por soporte."""
    ag = df[agent_col].value_counts().reset_index()
    ag.columns = [agent_col, "N"]
    ag = ag.sort_values("N", ascending=True)
    if ag.empty:
        st.info("Sin datos.")
        return
    fig = go.Figure(go.Bar(
        x=ag["N"], y=ag[agent_col], orientation="h",
        marker_color=accent,
        text=ag["N"], textposition="outside",
        textfont=dict(size=10, color=TEXT_COLOR),
        showlegend=False,
    ))
    chart_layout(fig, height=max(200, len(ag) * 36 + 50))
    fig.update_xaxes(title_text="Órdenes")
    fig.update_layout(margin=dict(l=8, r=50, t=14, b=8), showlegend=False)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False},
                    key=f"vol_{key_sfx}")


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
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False},
                    key=f"bar_{key_sfx}")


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


def _panel_efectividad_fuentes(label, df, metric_col, good_val, agent_col="Soporte HAINTECH"):
    """Tabla de efectividad agrupada por Soporte HAINTECH. PE = ef_soporte/total_soporte × 100."""
    if df.empty or metric_col not in df.columns or agent_col not in df.columns:
        st.info("Sin datos para los filtros seleccionados.")
        return

    # ── Totales globales ──────────────────────────────────────────────────────
    total_g  = len(df)
    ef_g     = int((df[metric_col] == good_val).sum())
    no_ef_g  = total_g - ef_g
    pct_g    = round(ef_g / total_g * 100, 1) if total_g else 0.0

    # ── Ranking por soporte (reutiliza compute_rank) ──────────────────────────
    rank = compute_rank(df, agent_col, metric_col, good_val)
    rank = rank[rank["Total"] > 0].sort_values("Pct", ascending=False).reset_index(drop=True)

    rows = []
    for _, r in rank.iterrows():
        ef_s  = int(r["Exitosas"])
        tot_s = int(r["Total"])
        no_s  = int(r["No_Exitosas"])
        # PE = efectivas_soporte / total_soporte × 100  (float, NO string)
        pe_s  = round(ef_s / tot_s * 100, 2) if tot_s else 0.0
        rows.append({
            "Soporte":       r[agent_col],
            "Efectivas":     ef_s,
            "No efectivas":  no_s,
            "Total órdenes": tot_s,
            "PG":            "—",
            "PE":            pe_s,          # float 0-100
        })

    # TOTAL GENERAL: suma ef / suma total (nunca promedio de porcentajes)
    pe_total = round(ef_g / total_g * 100, 2) if total_g else 0.0
    rows.append({
        "Soporte":       "▶ TOTAL GENERAL",
        "Efectivas":     ef_g,
        "No efectivas":  no_ef_g,
        "Total órdenes": total_g,
        "PG":            "—",
        "PE":            pe_total,          # float 0-100
    })

    df_tabla = pd.DataFrame(rows)

    def _color_pe(val):
        try:
            v = float(val)
            if v >= 60: return "color: #0F9B8E; font-weight: bold"
            if v >= 40: return "color: #BA7517; font-weight: bold"
            return "color: #C83050; font-weight: bold"
        except (ValueError, TypeError):
            return "color: #6A6A85"

    def _highlight_total(row):
        if "TOTAL" in str(row["Soporte"]):
            return ["background-color: #111120; font-weight: bold"] * len(row)
        return [""] * len(row)

    styled = (
        df_tabla.style
        .apply(_highlight_total, axis=1)
        .map(lambda v: "color: #0F9B8E; font-weight: bold", subset=["Efectivas"])
        .map(lambda v: "color: #C83050; font-weight: bold", subset=["No efectivas"])
        .map(_color_pe, subset=["PE"])
        .format({
            "Efectivas":     "{:,}",
            "No efectivas":  "{:,}",
            "Total órdenes": "{:,}",
            "PE":            "{:.2f}%",     # muestra el float como "54.93%"
        })
        .hide(axis="index")
    )

    # ── Métricas resumen ──────────────────────────────────────────────────────
    ca, cb, cc = st.columns(3)
    ca.metric("Efectivas",    f"{ef_g:,}",         f"{pct_g}%")
    cb.metric("No efectivas", f"{no_ef_g:,}",      f"{round(100 - pct_g, 1)}%")
    cc.metric("Total",        f"{total_g:,}")

    st.dataframe(
        styled,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Soporte":       st.column_config.TextColumn("Soporte HAINTECH"),
            "Efectivas":     st.column_config.NumberColumn("Efectivas",     format="%d"),
            "No efectivas":  st.column_config.NumberColumn("No efectivas",  format="%d"),
            "Total órdenes": st.column_config.NumberColumn("Total órdenes", format="%d"),
            "PG":            st.column_config.TextColumn("PG"),
            "PE":            st.column_config.NumberColumn("PE",            format="%.2f%%"),
        },
    )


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
    n_sop      = df["Soporte HAINTECH"].nunique() if "Soporte HAINTECH" in df.columns else 0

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
      <div class="kpi-card" style="border-color:#4A90D9">
        <div class="kpi-value" style="color:#4A90D9">{n_sop}</div>
        <div class="kpi-label">Agentes soporte</div><div class="kpi-dot" style="background:#4A90D9"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    p = f'style="border-color:{accent}"'

    # ── Fila 1: volumen · % completitud ──────────────────────────────────────────
    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Órdenes por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen total gestionado por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns:
            _panel_volumen_soporte(df, "Soporte HAINTECH", accent, f"seg_vol_{source_name}")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% órdenes completadas por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and COL_COMP in df.columns:
            _panel_soporte_bar(df, "Soporte HAINTECH", COL_COMP, "Si", accent, f"seg_sop_{source_name}")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Efectividad (ancho completo) ──────────────────────────────────────────
    st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
    st.markdown(f'<div class="panel-title">Efectividad de órdenes · {source_name}</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Desglose por estado · filtros aplicados</div>', unsafe_allow_html=True)
    _panel_efectividad_fuentes(source_name, df, COL_COMP, "Si")
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 2: derivaciones por soporte · gestión por soporte ────────────────
    c4, c5 = st.columns([1, 1.2])

    with c4:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Prom. derivaciones por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Promedio de veces derivado por agente · verde=bajo · rojo=alto</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and COL_DERIV in df.columns:
            d_sop = (df.groupby("Soporte HAINTECH")[COL_DERIV]
                       .mean().reset_index()
                       .sort_values(COL_DERIV, ascending=True))
            d_sop.columns = ["Soporte", "Prom"]
            d_sop["Prom"] = d_sop["Prom"].round(1)
            def _dcolor(v):
                return "#0F9B8E" if v <= 1.5 else ("#BA7517" if v <= 3 else "#C83050")
            fig_ds = go.Figure(go.Bar(
                x=d_sop["Prom"], y=d_sop["Soporte"], orientation="h",
                marker_color=[_dcolor(v) for v in d_sop["Prom"]],
                text=d_sop["Prom"], textposition="outside",
                textfont=dict(size=10, color=TEXT_COLOR), showlegend=False,
            ))
            chart_layout(fig_ds, height=max(200, len(d_sop) * 36 + 50))
            fig_ds.update_xaxes(title_text="Promedio derivaciones")
            fig_ds.update_layout(margin=dict(l=8, r=50, t=14, b=8), showlegend=False)
            st.plotly_chart(fig_ds, use_container_width=True, config={"displayModeBar": False},
                            key=f"deriv_sop_{source_name}")
        st.markdown('</div>', unsafe_allow_html=True)

    with c5:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Gestión por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución HAINTECH vs INTERNO por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and COL_GESTION in df.columns:
            gest = (df.groupby(["Soporte HAINTECH", COL_GESTION])
                      .size().unstack(fill_value=0).reset_index())
            fig_gs = go.Figure()
            for col_name, color in [("HAINTECH", "#0F9B8E"), ("INTERNO", "#1D6FE8")]:
                if col_name in gest.columns:
                    fig_gs.add_trace(go.Bar(
                        name=col_name, x=gest[col_name], y=gest["Soporte HAINTECH"],
                        orientation="h", marker_color=color,
                        text=gest[col_name], textposition="inside",
                        textfont=dict(size=9, color="white"),
                    ))
            fig_gs.update_layout(barmode="stack")
            chart_layout(fig_gs, height=max(200, len(gest) * 36 + 50))
            fig_gs.update_xaxes(title_text="Órdenes")
            fig_gs.update_layout(
                margin=dict(l=8, r=20, t=14, b=8),
                legend=dict(bgcolor=CHART_BG, orientation="h", y=-0.15,
                            xanchor="center", x=0.5, font=dict(size=10)),
            )
            st.plotly_chart(fig_gs, use_container_width=True, config={"displayModeBar": False},
                            key=f"gest_sop_{source_name}")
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

    # ── Fila 1: volumen · % completitud ──────────────────────────────────────────
    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Órdenes por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen total gestionado por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns:
            _panel_volumen_soporte(df, "Soporte HAINTECH", accent, "cert_vol")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% órdenes completadas correctamente por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and "Estado Solicitud Final" in df.columns:
            _panel_soporte_bar(df, "Soporte HAINTECH", "Estado Solicitud Final",
                               "Completada correctamente", accent, "cert_sop")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Efectividad (ancho completo) ──────────────────────────────────────────
    st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Efectividad de órdenes · Certificación EQ Cero</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Desglose por estado · filtros aplicados</div>', unsafe_allow_html=True)
    _panel_efectividad_fuentes("Certificación EQ Cero", df, "Estado Solicitud Final", "Completada correctamente")
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 2: completitud por técnico ───────────────────────────────────────
    if "Nombre Tecnico" in df.columns and "Estado Solicitud Final" in df.columns:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por técnico</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% completitud de cada técnico certificador</div>', unsafe_allow_html=True)
        _panel_soporte_bar(df, "Nombre Tecnico", "Estado Solicitud Final",
                           "Completada correctamente", "#7F77DD", "cert_tec")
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

    # ── Fila 1: volumen · % efectividad ──────────────────────────────────────────
    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Órdenes por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen total asignado por agente</div>', unsafe_allow_html=True)
        if "Soporte" in df.columns:
            _panel_volumen_soporte(df, "Soporte", accent, "nps_vol")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Efectividad por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% contactados exitosamente por agente</div>', unsafe_allow_html=True)
        if "Soporte" in df.columns and "Contactado" in df.columns:
            _panel_soporte_bar(df, "Soporte", "Contactado", "Contactado", accent, "nps_sop")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Efectividad (ancho completo) ──────────────────────────────────────────
    st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Efectividad de órdenes · NPS Claro</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Desglose por estado · filtros aplicados</div>', unsafe_allow_html=True)
    _panel_efectividad_fuentes("NPS Claro", df, "Contactado", "Contactado", agent_col="Soporte")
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


# ── RENDER: QA MIGRACIÓN ─────────────────────────────────────────────────────
def render_qa(df, accent, min_ord):
    if df.empty:
        st.info("Sin datos para QA Migración con los filtros actuales.")
        return

    total      = len(df)
    comp       = int((df[COL_COMP] == "Si").sum()) if COL_COMP in df.columns else 0
    no_comp    = total - comp
    pct        = round(comp / total * 100, 1) if total else 0
    kc         = rank_color(pct)
    interv     = int((df[COL_INTERV] == "Si").sum()) if COL_INTERV in df.columns else 0
    n_sop      = df["Soporte HAINTECH"].nunique() if "Soporte HAINTECH" in df.columns else 0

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
        <div class="kpi-value" style="color:#BA7517">{interv:,}</div>
        <div class="kpi-label">Requieren intervención</div><div class="kpi-dot" style="background:#BA7517"></div>
      </div>
      <div class="kpi-card" style="border-color:#7F77DD">
        <div class="kpi-value" style="color:#7F77DD">{n_sop}</div>
        <div class="kpi-label">Agentes soporte</div><div class="kpi-dot" style="background:#7F77DD"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    p = f'style="border-color:{accent}"'

    # ── Fila 1: volumen · % completitud ──────────────────────────────────────────
    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Órdenes por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen total auditado por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns:
            _panel_volumen_soporte(df, "Soporte HAINTECH", accent, "qa_vol")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% órdenes completadas por agente</div>', unsafe_allow_html=True)
        if "Soporte HAINTECH" in df.columns and COL_COMP in df.columns:
            _panel_soporte_bar(df, "Soporte HAINTECH", COL_COMP, "Si", accent, "qa_sop")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Efectividad (ancho completo) ──────────────────────────────────────────
    st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Efectividad de órdenes · QA Migración</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Desglose por estado · filtros aplicados</div>', unsafe_allow_html=True)
    _panel_efectividad_fuentes("QA Migración", df, COL_COMP, "Si")
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Fila 2: % intervención por soporte ────────────────────────────────────
    if "Soporte HAINTECH" in df.columns and COL_INTERV in df.columns:
        st.markdown(f'<div class="panel" {p}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Intervención requerida por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% órdenes donde se requirió intervenir al técnico · verde=bajo · rojo=alto</div>', unsafe_allow_html=True)
        _panel_soporte_bar(df, "Soporte HAINTECH", COL_INTERV, "Si", "#BA7517", "qa_interv")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Ranking soporte ───────────────────────────────────────────────────────
    if "Soporte HAINTECH" in df.columns and COL_COMP in df.columns:
        st.markdown(
            f'<div class="panel-title" style="color:white;font-family:\'Barlow Condensed\',sans-serif;'
            f'font-size:15px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;'
            f'margin:14px 0 8px;border-left:3px solid {accent};padding-left:10px">'
            f'🏆 RANKING · SOPORTE HAINTECH · QA MIGRACIÓN</div>',
            unsafe_allow_html=True,
        )
        _panel_ranking_html(df, "Soporte HAINTECH", COL_COMP, "Si", min_ord, accent, "qa")


# ── RUT REPETIDOS ─────────────────────────────────────────────────────────────

def _sheet_link_rut(fila: int) -> str:
    return (
        f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}"
        f"/edit?gid=771851816#gid=771851816&range=A{fila}:U{fila}"
    )


def render_rut_repetidos(df_raw: pd.DataFrame, load_err, accent: str = ACC_RUT):
    # ── Cabecera ──────────────────────────────────────────────────────────────
    st.markdown(
        f'<div style="border-left:3px solid {accent};padding-left:10px;margin-bottom:16px">'
        f'<div style="font-family:\'Barlow Condensed\',sans-serif;font-size:18px;'
        f'font-weight:700;color:white;letter-spacing:0.08em;text-transform:uppercase">'
        f'CLIENTES CON VISITAS REPETIDAS · RESPALDO AY MIGRA</div>'
        f'<div style="font-size:11px;color:#6A6A85;margin-top:2px">'
        f'RUT que aparecen en 2 o más visitas dentro del período seleccionado</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if load_err:
        st.error(f"No se pudo cargar la hoja: {load_err}")
        return

    if df_raw.empty:
        st.warning("La hoja está vacía o no se recibieron datos.")
        return

    # ── Selector de período + botón actualizar ────────────────────────────────
    col_d, col_r = st.columns([4, 1])
    with col_d:
        rut_range = st.date_input(
            "Período",
            value=(date(2026, 12, 1), date(2026, 12, 31)),
            format="DD/MM/YYYY",
            key="rut_date_range",
        )
    with col_r:
        st.write("")
        if st.button("🔄 Actualizar datos", key="rut_reload", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    if len(rut_range) < 2:
        st.info("Selecciona fecha de inicio y fin del período.")
        return
    start_dt, end_dt = rut_range

    # ── Procesar datos ────────────────────────────────────────────────────────
    try:
        df_proc = process_raw_rut_df(df_raw)
        df_res, df_det, n_exc = compute_rut_repetidos(df_proc, start_dt, end_dt)
    except Exception as e:
        st.error(f"Error al procesar los datos: {e}")
        return

    if n_exc > 0:
        st.caption(f"⚠️ {n_exc} filas excluidas por no tener RUT con formato válido.")

    if df_res.empty:
        st.info("No hay RUT con visitas repetidas en el período seleccionado.")
        return

    # ── Métricas ──────────────────────────────────────────────────────────────
    total_ruts    = len(df_res)
    total_visitas = int(df_res["Visitas"].sum())
    completados   = int((df_res["Completado"] == "Si").sum())
    no_comp       = int((df_res["Completado"] == "No").sum())

    st.markdown(
        f'<div class="kpi-grid">'
        f'<div class="kpi-card" style="border-color:{accent}">'
        f'  <div class="kpi-value" style="color:{accent}">{total_ruts}</div>'
        f'  <div class="kpi-label">RUT Repetidos</div>'
        f'  <div class="kpi-dot" style="background:{accent}"></div>'
        f'</div>'
        f'<div class="kpi-card" style="border-color:#8A8A9A">'
        f'  <div class="kpi-value" style="color:#8A8A9A">{total_visitas}</div>'
        f'  <div class="kpi-label">Visitas Totales</div>'
        f'  <div class="kpi-dot" style="background:#8A8A9A"></div>'
        f'</div>'
        f'<div class="kpi-card" style="border-color:#0F9B8E">'
        f'  <div class="kpi-value" style="color:#0F9B8E">{completados}</div>'
        f'  <div class="kpi-label">Completados</div>'
        f'  <div class="kpi-dot" style="background:#0F9B8E"></div>'
        f'</div>'
        f'<div class="kpi-card" style="border-color:#C83050">'
        f'  <div class="kpi-value" style="color:#C83050">{no_comp}</div>'
        f'  <div class="kpi-label">No Completados</div>'
        f'  <div class="kpi-dot" style="background:#C83050"></div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Filtros ───────────────────────────────────────────────────────────────
    col_f, col_s = st.columns([2, 3])
    with col_f:
        filtro = st.radio(
            "Mostrar",
            ["Todos", "Completados", "No completados"],
            horizontal=True,
            key="rut_filtro",
        )
    with col_s:
        buscar = st.text_input(
            "Buscar por RUT, orden, estado, área, etapa, comuna o técnico",
            placeholder="Ej: 12345678-9",
            key="rut_buscar",
        )

    # Aplicar filtro de estado
    df_res_f = df_res.copy()
    if filtro == "Completados":
        df_res_f = df_res_f[df_res_f["Completado"] == "Si"]
    elif filtro == "No completados":
        df_res_f = df_res_f[df_res_f["Completado"] == "No"]

    # Aplicar búsqueda
    if buscar.strip():
        q = buscar.strip().upper()
        # Buscar en resumen
        mask_res = (
            df_res_f["RUT"].str.upper().str.contains(q, na=False)
            | df_res_f["Primer Estado"].str.upper().str.contains(q, na=False)
            | df_res_f["Estado Final"].str.upper().str.contains(q, na=False)
            | df_res_f["Area"].str.upper().str.contains(q, na=False)
            | df_res_f["Etapa 1"].str.upper().str.contains(q, na=False)
            | df_res_f["Etapa 2"].str.upper().str.contains(q, na=False)
        )
        # Buscar en detalle (orden, área, etapa, comuna, técnico, soporte)
        ruts_via_det = set()
        if not df_det.empty:
            mask_det = (
                df_det["ID Orden"].str.upper().str.contains(q, na=False)
                | df_det["Completado"].str.upper().str.contains(q, na=False)
                | df_det["Area"].str.upper().str.contains(q, na=False)
                | df_det["Etapa 1"].str.upper().str.contains(q, na=False)
                | df_det["Etapa 2"].str.upper().str.contains(q, na=False)
                | df_det["Comuna"].str.upper().str.contains(q, na=False)
                | df_det["Técnico"].str.upper().str.contains(q, na=False)
                | df_det["Soporte"].str.upper().str.contains(q, na=False)
            )
            ruts_via_det = set(df_det.loc[mask_det, "RUT"].unique())
        df_res_f = df_res_f[mask_res | df_res_f["RUT"].isin(ruts_via_det)]

    if df_res_f.empty:
        st.info("No hay resultados para los filtros aplicados.")
        return

    # ── Tabla resumen con filas expandibles (details/summary nativo HTML5) ────
    st.markdown(
        f'<div class="panel-title" style="color:{accent};'
        f'font-family:\'Barlow Condensed\',sans-serif;font-size:15px;font-weight:700;'
        f'letter-spacing:0.1em;text-transform:uppercase;'
        f'margin:14px 0 6px;border-left:3px solid {accent};padding-left:10px">'
        f'📋 TABLA RESUMEN — {len(df_res_f)} RUT'
        f'<span style="font-size:10px;color:#353545;font-weight:400;'
        f'text-transform:none;letter-spacing:0"> · haz clic en una fila para ver las visitas</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    def _comp_color(val):
        return "#0F9B8E" if val == "Si" else ("#C83050" if val == "No" else "#888780")

    # Columnas: icono | RUT | vis. | primer estado | fecha | estado final | fecha | completado | area | etapa1 | etapa2
    _COL = "14px 1.6fr 46px 1.6fr 90px 1.6fr 90px 90px 1fr 1fr 1fr"

    ruts_visibles = df_res_f["RUT"].tolist()
    df_det_f = df_det[df_det["RUT"].isin(ruts_visibles)] if not df_det.empty else pd.DataFrame()

    # Bloque de estilos para hover y estado abierto
    styles = (
        f'<style>'
        f'details.rr summary {{cursor:pointer;list-style:none;display:block}}'
        f'details.rr summary::-webkit-details-marker {{display:none}}'
        f'details.rr .rr-row:hover {{background:#0F0F1E}}'
        f'details.rr[open] .rr-row {{background:#0D0D22;border-bottom:none}}'
        f'details.rr[open] .rr-icon::before {{content:"▼"}}'
        f'details.rr:not([open]) .rr-icon::before {{content:"▶"}}'
        f'</style>'
    )

    # Encabezado
    header = (
        f'<div style="display:grid;grid-template-columns:{_COL};gap:0 6px;'
        f'padding:6px 8px;border-bottom:2px solid #1C1C2C;'
        f'color:#6A6A85;font-size:10px;text-transform:uppercase;letter-spacing:.06em">'
        f'<span></span>'
        f'<span>RUT</span>'
        f'<span style="text-align:center">Vis.</span>'
        f'<span>Primer Estado</span>'
        f'<span>Fecha 1ª Visita</span>'
        f'<span>Estado Final</span>'
        f'<span>Fecha Últ. Visita</span>'
        f'<span>Completado</span>'
        f'<span>Area</span>'
        f'<span>Etapa 1</span>'
        f'<span>Etapa 2</span>'
        f'</div>'
    )

    filas_html = ""
    for _, row in df_res_f.iterrows():
        rut    = row["RUT"]
        link   = _sheet_link_rut(int(row["_fila_primera"]))
        comp   = row["Completado"]
        cc     = _comp_color(comp)
        rut_e   = _html.escape(rut)
        pest_e  = _html.escape(row["Primer Estado"])
        fest_e  = _html.escape(row["Fecha Primera Visita"])
        efin_e  = _html.escape(row["Estado Final"])
        ffin_e  = _html.escape(row["Fecha Última Visita"])
        comp_e  = _html.escape(comp)
        area_e  = _html.escape(row.get("Area", ""))
        etap1_e = _html.escape(row.get("Etapa 1", ""))
        etap2_e = _html.escape(row.get("Etapa 2", ""))

        # Filas de visitas para esta fila del resumen
        df_rut   = df_det_f[df_det_f["RUT"] == rut] if not df_det_f.empty else pd.DataFrame()
        det_rows = ""
        for _, drow in df_rut.iterrows():
            fila  = int(drow["_fila"])
            vlink = _sheet_link_rut(fila)
            cc_d  = _comp_color(drow["Completado"])
            det_rows += (
                f'<tr style="border-bottom:1px solid #0D0D1A">'
                f'<td style="padding:4px 6px;white-space:nowrap">'
                f'<a href="{vlink}" target="_blank" '
                f'style="color:#4A4A6A;text-decoration:none;font-size:11px">↗ {fila}</a></td>'
                f'<td style="padding:4px 6px">{_html.escape(drow["Fecha"])}</td>'
                f'<td style="padding:4px 6px;font-family:monospace;font-size:11px">'
                f'{_html.escape(drow["ID Orden"])}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow["Estado Inicial"])}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow["Estado Final"])}</td>'
                f'<td style="padding:4px 6px;color:{cc_d};font-weight:600">'
                f'{_html.escape(drow["Completado"])}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow.get("Area", ""))}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow.get("Etapa 1", ""))}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow.get("Etapa 2", ""))}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow["Comuna"])}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow["Técnico"])}</td>'
                f'<td style="padding:4px 6px">{_html.escape(drow["Soporte"])}</td>'
                f'</tr>'
            )
        det_table = (
            f'<div style="background:#070710;padding:6px 8px 10px 24px;'
            f'border-bottom:1px solid #1C1C2C">'
            f'<table style="width:100%;border-collapse:collapse;font-size:11px;color:#D0D0E0">'
            f'<thead><tr style="color:#6A6A85;text-transform:uppercase;font-size:9px;'
            f'border-bottom:1px solid #1C1C2C">'
            f'<th style="padding:3px 6px;text-align:left">Fila</th>'
            f'<th style="padding:3px 6px;text-align:left">Fecha</th>'
            f'<th style="padding:3px 6px;text-align:left">ID Orden</th>'
            f'<th style="padding:3px 6px;text-align:left">Estado Inicial</th>'
            f'<th style="padding:3px 6px;text-align:left">Estado Final</th>'
            f'<th style="padding:3px 6px;text-align:left">Completado</th>'
            f'<th style="padding:3px 6px;text-align:left">Area</th>'
            f'<th style="padding:3px 6px;text-align:left">Etapa 1</th>'
            f'<th style="padding:3px 6px;text-align:left">Etapa 2</th>'
            f'<th style="padding:3px 6px;text-align:left">Comuna</th>'
            f'<th style="padding:3px 6px;text-align:left">Técnico</th>'
            f'<th style="padding:3px 6px;text-align:left">Soporte</th>'
            f'</tr></thead>'
            f'<tbody>{det_rows}</tbody>'
            f'</table></div>'
        ) if det_rows else (
            f'<div style="padding:6px 24px 8px;color:#353545;font-size:11px;'
            f'border-bottom:1px solid #1C1C2C">Sin visitas en el período.</div>'
        )

        filas_html += (
            f'<details class="rr">'
            f'<summary>'
            f'<div class="rr-row" style="display:grid;grid-template-columns:{_COL};'
            f'gap:0 6px;padding:7px 8px;color:#D0D0E0;'
            f'border-bottom:1px solid #1C1C2C;font-size:12px">'
            f'<span class="rr-icon" style="color:#353545;font-size:8px;'
            f'display:flex;align-items:center"></span>'
            f'<span style="font-weight:600;color:{accent}">{rut_e}</span>'
            f'<span style="text-align:center">{row["Visitas"]}</span>'
            f'<span>{pest_e}</span>'
            f'<span style="color:#6A6A85">{fest_e}</span>'
            f'<span>{efin_e}</span>'
            f'<span style="color:#6A6A85">{ffin_e}</span>'
            f'<span style="color:{cc};font-weight:600">{comp_e}</span>'
            f'<span style="color:#C0C0D0">{area_e}</span>'
            f'<span style="color:#C0C0D0">{etap1_e}</span>'
            f'<span style="color:#C0C0D0">{etap2_e}</span>'
            f'</div>'
            f'</summary>'
            f'{det_table}'
            f'</details>'
        )

    # Link a Sheets dentro del detalle de cada RUT — reemplazamos el RUT
    # con un enlace que aparece solo al expandir, para evitar conflicto de click
    # (el RUT en la fila del resumen activa expand, no el link directo)
    # → el link está en la tabla de visitas (columna Fila)

    st.markdown(
        f'{styles}'
        f'<div class="panel" style="border-color:{accent};overflow-x:auto;padding:0">'
        f'{header}'
        f'{filas_html}'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Descarga Excel ────────────────────────────────────────────────────────
    st.markdown("---")
    try:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df_res_f.drop(columns=["_fila_primera"], errors="ignore").to_excel(
                writer, sheet_name="Resumen", index=False
            )
            if not df_det_f.empty:
                df_det_f.drop(columns=["_fila"], errors="ignore").to_excel(
                    writer, sheet_name="Detalle", index=False
                )
        buf.seek(0)
        st.download_button(
            label="⬇️ Descargar Excel (Resumen + Detalle)",
            data=buf.getvalue(),
            file_name=(
                f"rut_repetidos_{start_dt.strftime('%Y%m%d')}"
                f"_{end_dt.strftime('%Y%m%d')}.xlsx"
            ),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="rut_download",
        )
    except ImportError:
        st.warning("Para descargar Excel instala: pip install openpyxl")
    except Exception as e:
        st.error(f"Error al generar el Excel: {e}")


# ── TABS ──────────────────────────────────────────────────────────────────────
tab_o, tab_c, tab_n, tab_qa, tab_d, tab_rut = st.tabs([
    f"🗺  Seguimiento Oriente  ({total_oriente})",
    f"🔧  Certificación EQ Cero  ({total_cert})",
    f"📞  NPS Claro  ({total_nps})",
    f"🔍  QA Migración  ({total_qa})",
    f"📋  Seguimiento Derivaciones  ({total_deriv})",
    "🔁  RUT Repetidos",
])

with tab_o:
    render_seguimiento(df_oriente, "Oriente", ACC_ORIENTE, min_ordenes)

with tab_d:
    render_seguimiento(df_deriv, "Derivaciones", ACC_DERIV, min_ordenes)

with tab_c:
    render_cert(df_cert, ACC_CERT, min_ordenes)

with tab_n:
    render_nps(df_nps, ACC_NPS, min_ordenes)

with tab_qa:
    render_qa(df_qa, ACC_QA, min_ordenes)

with tab_rut:
    render_rut_repetidos(df_rut_raw, _rut_load_err)


# ── FOOTER ────────────────────────────────────────────────────────────────────
ts = datetime.now().strftime("%d/%m/%Y %H:%M")
st.markdown(f"""
<div class="dash-footer">
  <span>Fuentes: Seguimiento Derivaciones · Oriente · Certificación EQ Cero · NPS Claro · QA Migración · RUT Repetidos · Actualización cada 5 min</span>
  <span>HAINTECH · Productividad Soporte · {ts}</span>
</div>
""", unsafe_allow_html=True)
