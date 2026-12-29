"""
Pruebas unitarias para rut_logic.py.
Ejecutar: python test_rut_logic.py
No requiere Streamlit ni conexión a Google Sheets.
"""
import pandas as pd
from datetime import date
from rut_logic import normalize_rut, process_raw_rut_df, compute_rut_repetidos, COL_COMP


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_raw(rows):
    """Crea un DataFrame crudo como si viniera de read_csv(dtype=str)."""
    df = pd.DataFrame(rows, dtype=str)
    df["_fila"] = range(2, len(df) + 2)
    return df


def _base_row(**kwargs):
    defaults = {
        "SF": "01/12/2026",
        "ID Orden": "1-ABC12345",
        "Rut Cliente": "12345678-9",
        "Estado Solicitud Inicial": "Pendiente",
        "Estado Solicitud Final": "Completada",
        COL_COMP: "Si",
        "Soporte HAINTECH": "Juan",
        "Tecnico Auditado": "Pedro",
        "Comuna": "Santiago",
    }
    defaults.update(kwargs)
    return defaults


PERIODO = (date(2026, 12, 1), date(2026, 12, 31))

# ── normalize_rut ─────────────────────────────────────────────────────────────

def test_normalize_rut():
    # Formato canónico
    assert normalize_rut("12345678-9") == "12345678-9"
    assert normalize_rut("12345678-K") == "12345678-K"
    # Con puntos
    assert normalize_rut("12.345.678-9") == "12345678-9"
    # Con espacios
    assert normalize_rut("  12 345 678-9  ") == "12345678-9"
    # Sin guion → se agrega
    assert normalize_rut("123456789") == "12345678-9"
    assert normalize_rut("12345678K") == "12345678-K"
    # Lowercase K
    assert normalize_rut("12345678-k") == "12345678-K"
    # Inválidos
    assert normalize_rut("") is None
    assert normalize_rut("ABCDEF") is None
    assert normalize_rut("1-ABC12345") is None   # patrón ID Orden
    assert normalize_rut("nan") is None
    assert normalize_rut(None) is None
    print("✓ normalize_rut")


# ── Columnas invertidas ───────────────────────────────────────────────────────

def test_columnas_invertidas():
    """Si Rut Cliente tiene formato ID Orden y ID Orden tiene formato RUT, se intercambian."""
    rows = [
        _base_row(
            **{"ID Orden": "12345678-9", "Rut Cliente": "1-ABC12345",
               COL_COMP: "No"}
        ),
        _base_row(
            **{"SF": "10/12/2026", "ID Orden": "12345678-9",
               "Rut Cliente": "1-XYZ98765", COL_COMP: "Si"}
        ),
    ]
    df_raw  = _make_raw(rows)
    df_proc = process_raw_rut_df(df_raw)
    # Después del intercambio: Rut Cliente = "12345678-9", ID Orden = "1-ABC12345"
    assert df_proc.iloc[0]["Rut Cliente"] == "12345678-9"
    assert df_proc.iloc[0]["ID Orden"]    == "1-ABC12345"
    assert df_proc.iloc[0]["_rut_norm"]   == "12345678-9"
    # Segunda fila también intercambiada
    assert df_proc.iloc[1]["_rut_norm"] == "12345678-9"
    df_res, _, _ = compute_rut_repetidos(df_proc, *PERIODO)
    assert len(df_res) == 1
    assert df_res.iloc[0]["Visitas"] == 2
    print("✓ columnas_invertidas")


# ── RUT con espacios y puntos ─────────────────────────────────────────────────

def test_rut_con_espacios():
    rows = [
        _base_row(**{"Rut Cliente": "  12 345 678-9  "}),
        _base_row(**{"SF": "10/12/2026", "ID Orden": "1-DEF67890",
                     "Rut Cliente": "12.345.678-9"}),
    ]
    df_raw  = _make_raw(rows)
    df_proc = process_raw_rut_df(df_raw)
    assert df_proc.iloc[0]["_rut_norm"] == "12345678-9"
    assert df_proc.iloc[1]["_rut_norm"] == "12345678-9"

    df_res, df_det, n_exc = compute_rut_repetidos(df_proc, *PERIODO)
    assert len(df_res) == 1
    assert df_res.iloc[0]["Visitas"] == 2
    assert df_res.iloc[0]["Completado"] == "Si"  # última visita = "Si"
    print("✓ rut_con_espacios")


# ── Tres visitas: primer estado, estado final y completado ───────────────────

def test_tres_visitas():
    rows = [
        _base_row(**{"SF": "01/12/2026", "ID Orden": "1-AAA11111",
                     "Rut Cliente": "11111111-1",
                     "Estado Solicitud Inicial": "Pendiente",
                     "Estado Solicitud Final": "No completada",
                     COL_COMP: "No"}),
        _base_row(**{"SF": "10/12/2026", "ID Orden": "1-BBB22222",
                     "Rut Cliente": "11111111-1",
                     "Estado Solicitud Inicial": "Reingreso",
                     "Estado Solicitud Final": "No completada",
                     COL_COMP: ""}),
        _base_row(**{"SF": "20/12/2026", "ID Orden": "1-CCC33333",
                     "Rut Cliente": "11111111-1",
                     "Estado Solicitud Inicial": "Reingreso 2",
                     "Estado Solicitud Final": "Completada",
                     COL_COMP: "Si"}),
    ]
    df_raw  = _make_raw(rows)
    df_proc = process_raw_rut_df(df_raw)
    df_res, df_det, _ = compute_rut_repetidos(df_proc, *PERIODO)

    assert len(df_res) == 1
    r = df_res.iloc[0]
    assert r["Visitas"]             == 3
    assert r["Primer Estado"]       == "Pendiente"
    assert r["Fecha Primera Visita"] == "01/12/2026"
    assert r["Estado Final"]        == "Completada"
    assert r["Fecha Última Visita"] == "20/12/2026"
    assert r["Completado"]          == "Si"
    assert len(df_det) == 3
    # Fila del detalle 2 (segunda visita): Completado = Sin registrar
    assert df_det.iloc[1]["Completado"] == "Sin registrar"
    print("✓ tres_visitas")


# ── Resultado vacío (solo 1 visita → no repetido) ────────────────────────────

def test_resultado_vacio():
    rows = [_base_row()]
    df_raw  = _make_raw(rows)
    df_proc = process_raw_rut_df(df_raw)
    df_res, df_det, _ = compute_rut_repetidos(df_proc, *PERIODO)
    assert df_res.empty
    assert df_det.empty
    print("✓ resultado_vacio")


# ── Visitas fuera del período no cuentan ─────────────────────────────────────

def test_visitas_fuera_de_periodo():
    rows = [
        _base_row(**{"SF": "01/11/2026", "ID Orden": "1-AAA11111",
                     "Rut Cliente": "11111111-1", COL_COMP: "No"}),
        _base_row(**{"SF": "01/12/2026", "ID Orden": "1-BBB22222",
                     "Rut Cliente": "11111111-1", COL_COMP: "Si"}),
    ]
    df_raw  = _make_raw(rows)
    df_proc = process_raw_rut_df(df_raw)
    # Período solo diciembre → 1 visita en diciembre → no repetido
    df_res, _, _ = compute_rut_repetidos(df_proc, *PERIODO)
    assert df_res.empty
    print("✓ visitas_fuera_de_periodo")


# ── Completado vacío → "Sin registrar" ───────────────────────────────────────

def test_completado_sin_registrar():
    rows = [
        _base_row(**{"ID Orden": "1-AAA11111", "Rut Cliente": "22222222-2",
                     COL_COMP: "No"}),
        _base_row(**{"SF": "15/12/2026", "ID Orden": "1-BBB22222",
                     "Rut Cliente": "22222222-2",
                     "Estado Solicitud Final": "Sin resultado",
                     COL_COMP: ""}),
    ]
    df_raw  = _make_raw(rows)
    df_proc = process_raw_rut_df(df_raw)
    df_res, _, _ = compute_rut_repetidos(df_proc, *PERIODO)
    assert len(df_res) == 1
    assert df_res.iloc[0]["Completado"] == "Sin registrar"
    print("✓ completado_sin_registrar")


# ── Números de fila se asignan antes de filtrar ───────────────────────────────

def test_numeros_de_fila():
    rows = [
        _base_row(**{"SF": "",         "Rut Cliente": ""}),   # fila 2: sin fecha ni RUT
        _base_row(**{"SF": "05/12/2026", "Rut Cliente": "33333333-3"}),  # fila 3
        _base_row(**{"SF": "15/12/2026", "Rut Cliente": "33333333-3",    # fila 4
                     "ID Orden": "1-DEF67890"}),
    ]
    df_raw  = _make_raw(rows)
    assert list(df_raw["_fila"]) == [2, 3, 4]
    df_proc = process_raw_rut_df(df_raw)
    df_res, df_det, n_exc = compute_rut_repetidos(df_proc, *PERIODO)
    assert n_exc >= 1  # fila 2 excluida por RUT inválido
    assert len(df_res) == 1
    assert df_res.iloc[0]["_fila_primera"] == 3   # primera visita válida en fila 3
    filas_det = list(df_det["_fila"])
    assert 3 in filas_det and 4 in filas_det
    print("✓ numeros_de_fila")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    test_normalize_rut()
    test_columnas_invertidas()
    test_rut_con_espacios()
    test_tres_visitas()
    test_resultado_vacio()
    test_visitas_fuera_de_periodo()
    test_completado_sin_registrar()
    test_numeros_de_fila()
    print("\n✅ Todos los tests pasaron.")
