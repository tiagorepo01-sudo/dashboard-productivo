"""
Lógica de cálculo para la página 'RUT repetidos'.
Separado de la interfaz Streamlit para permitir pruebas unitarias independientes.
"""
import re
import pandas as pd

COL_COMP = "¿Se logra completar la migración o Alta?"

_RUT_RE      = re.compile(r"^(\d{1,8})-([0-9K])$")
_ID_ORDEN_RE = re.compile(r"^1-[0-9A-Z]{8}$")


# ── Normalización ─────────────────────────────────────────────────────────────

def normalize_rut(s) -> str | None:
    """
    Normaliza RUT chileno al formato XXXXXXXX-X (sin puntos, en mayúsculas).
    Retorna la cadena normalizada o None si el valor no tiene formato válido.
    """
    if not isinstance(s, str):
        return None
    s = s.strip().upper().replace(".", "").replace(",", "")
    s = re.sub(r"[\s\n\r]+", "", s)
    if not s:
        return None
    m = _RUT_RE.match(s)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    # Intentar insertar guion antes del último carácter
    if len(s) >= 2 and s[-1] in "0123456789K":
        m = _RUT_RE.match(f"{s[:-1]}-{s[-1]}")
        if m:
            return f"{m.group(1)}-{m.group(2)}"
    return None


# ── Procesamiento del DataFrame crudo ────────────────────────────────────────

def process_raw_rut_df(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Recibe el DataFrame crudo (todo como str, con columna _fila asignada).
    Devuelve df procesado con columnas limpias, RUT normalizado y fecha parseada.
    No descarta filas: todas se conservan con su número de fila original.
    """
    df = df_raw.copy()
    df.columns = df.columns.str.strip()

    if "SF" in df.columns:
        df = df.rename(columns={"SF": "Fecha"})

    # Limpiar columnas de texto
    for col in [
        "Fecha", "Estado Solicitud Inicial", "Estado Solicitud Final",
        COL_COMP, "Soporte HAINTECH", "Tecnico Auditado", "Comuna",
        "AREA", "Etapa 1", "Etapa 2",
    ]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).str.strip()

    # ID Orden y Rut Cliente: quitar todos los espacios y saltos de línea
    for col in ["ID Orden", "Rut Cliente"]:
        if col in df.columns:
            df[col] = (
                df[col].fillna("").astype(str)
                .str.strip()
                .str.replace(r"[\s\n\r]+", "", regex=True)
            )

    # Intercambio si Rut Cliente parece ID Orden y ID Orden parece RUT
    if "ID Orden" in df.columns and "Rut Cliente" in df.columns:
        rut_up   = df["Rut Cliente"].str.upper()
        ord_norm = df["ID Orden"].apply(normalize_rut)
        mask_swap = rut_up.str.match(r"^1-[0-9A-Z]{8}$") & ord_norm.notna()
        if mask_swap.any():
            tmp = df.loc[mask_swap, "Rut Cliente"].copy()
            df.loc[mask_swap, "Rut Cliente"] = df.loc[mask_swap, "ID Orden"]
            df.loc[mask_swap, "ID Orden"]    = tmp

    # Normalizar RUT
    if "Rut Cliente" in df.columns:
        df["_rut_norm"] = df["Rut Cliente"].apply(normalize_rut)
    else:
        df["_rut_norm"] = None

    df["_rut_valid"] = df["_rut_norm"].notna()

    # Parsear fecha
    if "Fecha" in df.columns:
        df["_fecha_dt"] = pd.to_datetime(
            df["Fecha"], dayfirst=True, errors="coerce"
        )
    else:
        df["_fecha_dt"] = pd.NaT

    return df


# ── Cálculo de RUT repetidos ──────────────────────────────────────────────────

def compute_rut_repetidos(df_proc: pd.DataFrame, start_date, end_date):
    """
    Calcula RUT repetidos en el período indicado.

    Returns:
        (df_resumen, df_detalle, n_excluidos)
        df_resumen : una fila por RUT repetido.
        df_detalle : una fila por visita de cada RUT repetido.
        n_excluidos: cantidad de filas sin RUT con formato válido.
    """
    n_excluidos = int((~df_proc["_rut_valid"]).sum())

    mask = (
        df_proc["_rut_valid"]
        & df_proc["_fecha_dt"].notna()
        & (df_proc["_fecha_dt"] >= pd.Timestamp(start_date))
        & (df_proc["_fecha_dt"] <= pd.Timestamp(end_date))
    )
    df_periodo = df_proc[mask].copy()

    if df_periodo.empty:
        return pd.DataFrame(), pd.DataFrame(), n_excluidos

    rut_counts = df_periodo.groupby("_rut_norm").size()
    ruts_rep   = rut_counts[rut_counts >= 2].index

    if len(ruts_rep) == 0:
        return pd.DataFrame(), pd.DataFrame(), n_excluidos

    df_rep = df_periodo[df_periodo["_rut_norm"].isin(ruts_rep)].copy()
    df_rep = df_rep.sort_values(["_rut_norm", "_fecha_dt", "_fila"])

    def _get(series, col):
        return str(series[col]).strip() if col in series.index else ""

    def _completado(val):
        v = str(val).strip()
        return "Si" if v == "Si" else ("Sin registrar" if v == "" else "No")

    summary_rows = []
    detail_rows  = []

    for rut, grp in df_rep.groupby("_rut_norm"):
        grp   = grp.sort_values(["_fecha_dt", "_fila"])
        first = grp.iloc[0]
        last  = grp.iloc[-1]

        summary_rows.append({
            "RUT":                 rut,
            "Visitas":             len(grp),
            "Primer Estado":       _get(first, "Estado Solicitud Inicial"),
            "Fecha Primera Visita": (
                first["_fecha_dt"].strftime("%d/%m/%Y")
                if pd.notna(first["_fecha_dt"]) else ""
            ),
            "Estado Final":        _get(last, "Estado Solicitud Final"),
            "Fecha Última Visita": (
                last["_fecha_dt"].strftime("%d/%m/%Y")
                if pd.notna(last["_fecha_dt"]) else ""
            ),
            "Completado":          _completado(_get(last, COL_COMP)),
            "Area":                _get(last, "AREA"),
            "Etapa 1":             _get(last, "Etapa 1"),
            "Etapa 2":             _get(last, "Etapa 2"),
            "_fila_primera":       int(first["_fila"]),
        })

        for _, vis in grp.iterrows():
            detail_rows.append({
                "RUT":            rut,
                "_fila":          int(vis["_fila"]),
                "Fecha":          (
                    vis["_fecha_dt"].strftime("%d/%m/%Y")
                    if pd.notna(vis["_fecha_dt"]) else ""
                ),
                "ID Orden":       _get(vis, "ID Orden"),
                "Estado Inicial": _get(vis, "Estado Solicitud Inicial"),
                "Estado Final":   _get(vis, "Estado Solicitud Final"),
                "Completado":     _completado(_get(vis, COL_COMP)),
                "Area":           _get(vis, "AREA"),
                "Etapa 1":        _get(vis, "Etapa 1"),
                "Etapa 2":        _get(vis, "Etapa 2"),
                "Comuna":         _get(vis, "Comuna"),
                "Técnico":        _get(vis, "Tecnico Auditado"),
                "Soporte":        _get(vis, "Soporte HAINTECH"),
            })

    return pd.DataFrame(summary_rows), pd.DataFrame(detail_rows), n_excluidos
