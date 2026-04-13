import io
import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CDI Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── WHG Brand palette ─────────────────────────────────────────────────────────
# Primary teal  : #0d6474   (header, cards, accents)
# Teal light    : #e8f4f6   (subtle backgrounds)
# Navy text     : #0f2535   (headings)
# Body text     : #4a5568   (paragraphs, labels)
# Divider       : #e2e8f0
# White         : #ffffff

WHG_TEAL   = "#0d6474"
WHG_TEAL2  = "#0b5464"   # slightly darker for hover / borders
WHG_LIGHT  = "#e8f4f6"
WHG_NAVY   = "#0f2535"
WHG_BODY   = "#4a5568"
WHG_DIV    = "#e2e8f0"
WHG_BG     = "#f7fafb"

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
    color: {WHG_NAVY};
}}
.stApp {{ background: {WHG_BG}; }}
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding: 0 !important; max-width: 100% !important; }}

/* ── Top navbar ── */
.whg-nav {{
    background: {WHG_TEAL};
    padding: 0.85rem 3rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0;
}}
.whg-logo {{
    font-size: 1.5rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: 2px;
    font-style: italic;
    border: 2px solid rgba(255,255,255,0.6);
    padding: 0.2rem 0.6rem;
    border-radius: 3px;
}}
.whg-nav-label {{
    font-size: 0.75rem;
    color: rgba(255,255,255,0.65);
    letter-spacing: 1px;
    text-transform: uppercase;
}}

/* ── Page body ── */
.page-body {{
    padding: 2.5rem 3rem;
}}

/* ── Page header ── */
.page-eyebrow {{
    font-size: 0.75rem;
    font-weight: 500;
    color: {WHG_TEAL};
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-bottom: 0.4rem;
}}
.page-title {{
    font-size: 2rem;
    font-weight: 700;
    color: {WHG_NAVY};
    margin: 0 0 0.4rem;
    letter-spacing: -0.5px;
}}
.page-sub {{
    font-size: 0.85rem;
    color: {WHG_BODY};
    margin-bottom: 2rem;
}}

/* ── Metric cards (teal, like WHG product cards) ── */
.metric-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 2rem;
}}
.metric-card {{
    background: {WHG_TEAL};
    border-radius: 8px;
    padding: 1.4rem 1.6rem;
    color: #fff;
    position: relative;
    overflow: hidden;
}}
.metric-card::after {{
    content: '';
    position: absolute;
    bottom: -20px; right: -20px;
    width: 80px; height: 80px;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
}}
.mc-label {{
    font-size: 0.7rem;
    font-weight: 500;
    color: rgba(255,255,255,0.65);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.6rem;
}}
.mc-value {{
    font-size: 2rem;
    font-weight: 700;
    color: #fff;
    line-height: 1;
    margin-bottom: 0.45rem;
    letter-spacing: -1.5px;
}}
.mc-value span {{ font-size: 1rem; font-weight: 400; opacity: 0.7; }}
.mc-delta-up   {{ font-size: 0.75rem; color: #7fffd4; font-weight: 500; }}
.mc-delta-down {{ font-size: 0.75rem; color: #fca5a5; font-weight: 500; }}
.mc-delta-neu  {{ font-size: 0.75rem; color: rgba(255,255,255,0.5); font-weight: 500; }}
.mc-sub        {{ font-size: 0.7rem; color: rgba(255,255,255,0.5); margin-top: 0.3rem; }}

/* ── Section label ── */
.section-label {{
    font-size: 0.7rem;
    font-weight: 600;
    color: {WHG_BODY};
    text-transform: uppercase;
    letter-spacing: 1.3px;
    margin: 0 0 1rem;
    display: flex;
    align-items: center;
    gap: 0.75rem;
}}
.section-label::after {{
    content: '';
    flex: 1;
    height: 1px;
    background: {WHG_DIV};
}}

/* ── Download button override ── */
div[data-testid="stDownloadButton"] > button {{
    background: {WHG_TEAL} !important;
    color: #fff !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 0.5rem 1.25rem !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.3px !important;
    cursor: pointer !important;
    transition: background 0.2s !important;
}}
div[data-testid="stDownloadButton"] > button:hover {{
    background: {WHG_TEAL2} !important;
}}

/* ── Table ── */
.table-wrap {{
    background: #fff;
    border: 1px solid {WHG_DIV};
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}}
.styled-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.83rem;
}}
.styled-table thead tr {{ background: {WHG_LIGHT}; }}
.styled-table thead th {{
    padding: 0.75rem 1.25rem;
    text-align: left;
    color: {WHG_TEAL};
    font-weight: 600;
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    border-bottom: 1px solid {WHG_DIV};
}}
.styled-table tbody tr {{ border-bottom: 1px solid #f1f5f9; transition: background 0.12s; }}
.styled-table tbody tr:last-child {{ border-bottom: none; }}
.styled-table tbody tr:hover {{ background: {WHG_LIGHT}; }}
.styled-table tbody td {{ padding: 0.65rem 1.25rem; color: {WHG_BODY}; }}
.styled-table tbody td.num {{ color: {WHG_NAVY}; font-weight: 600; font-variant-numeric: tabular-nums; }}
.styled-table tbody td.idx {{ color: #a0aec0; }}
.tag-up   {{ background: #d1fae5; color: #065f46; border-radius: 4px; padding: 2px 7px; font-size: 0.7rem; font-weight: 500; }}
.tag-down {{ background: #fee2e2; color: #991b1b; border-radius: 4px; padding: 2px 7px; font-size: 0.7rem; font-weight: 500; }}
.tag-neu  {{ background: #f1f5f9; color: #64748b; border-radius: 4px; padding: 2px 7px; font-size: 0.7rem; font-weight: 500; }}

/* ── Footer ── */
.whg-footer {{
    background: {WHG_TEAL};
    color: rgba(255,255,255,0.5);
    font-size: 0.72rem;
    text-align: center;
    padding: 1.25rem 3rem;
    margin-top: 3rem;
    letter-spacing: 0.3px;
}}
</style>
""", unsafe_allow_html=True)

# ── Data fetching ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def fetch_cdi(start_date: str, end_date: str) -> pd.DataFrame:
    url = (
        "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados"
        f"?formato=json&dataInicial={start_date}&dataFinal={end_date}"
    )
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    df["data"]  = pd.to_datetime(df["data"], dayfirst=True)
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df.dropna(subset=["valor"]).sort_values("data").reset_index(drop=True)

def build_excel(df: pd.DataFrame) -> bytes:
    """Create a formatted Excel workbook and return as bytes."""
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        # ── Sheet 1: full history ──────────────────────────────────────────
        full = df.copy()
        full["data_fmt"] = full["data"].dt.strftime("%d/%m/%Y")
        full["anualizado"] = ((1 + full["valor"] / 100) ** 252 - 1) * 100
        full["variacao"]   = full["valor"].diff()
        export_full = full[["data_fmt", "valor", "anualizado", "variacao"]].copy()
        export_full.columns = ["Data", "CDI ao dia (%)", "CDI anualizado (%)", "Variação (%)"]
        export_full = export_full.iloc[::-1].reset_index(drop=True)
        export_full.to_excel(writer, sheet_name="Histórico 12 meses", index=False)

        # ── Sheet 2: last 30 days ──────────────────────────────────────────
        last30 = full.tail(30).copy().iloc[::-1].reset_index(drop=True)
        last30["variacao"] = last30["valor"].diff(-1)
        export_30 = last30[["data_fmt", "valor", "anualizado", "variacao"]].copy()
        export_30.columns = ["Data", "CDI ao dia (%)", "CDI anualizado (%)", "Variação (%)"]
        export_30.to_excel(writer, sheet_name="Últimos 30 dias", index=False)

        # ── Formatting ─────────────────────────────────────────────────────
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter

        teal_fill  = PatternFill("solid", fgColor="0D6474")
        light_fill = PatternFill("solid", fgColor="E8F4F6")
        white_fill = PatternFill("solid", fgColor="FFFFFF")
        thin_side  = Side(style="thin", color="E2E8F0")
        thin_border = Border(bottom=Side(style="thin", color="E2E8F0"))

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            col_widths = [14, 16, 18, 14]

            for col_idx, width in enumerate(col_widths, start=1):
                ws.column_dimensions[get_column_letter(col_idx)].width = width

            # Header row
            for cell in ws[1]:
                cell.font      = Font(bold=True, color="FFFFFF", name="Calibri", size=10)
                cell.fill      = teal_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border    = Border(bottom=Side(style="thin", color="0B5464"))

            # Data rows
            for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
                fill = light_fill if row_idx % 2 == 0 else white_fill
                for cell in row:
                    cell.fill      = fill
                    cell.font      = Font(name="Calibri", size=10, color="0F2535")
                    cell.alignment = Alignment(horizontal="center")
                    cell.border    = thin_border

            ws.row_dimensions[1].height = 22

        # ── Sheet 3: summary ──────────────────────────────────────────────
        ws_sum = writer.book.create_sheet("Resumo")
        last_val  = df.iloc[-1]
        prev_val  = df.iloc[-2] if len(df) > 1 else last_val
        cdi_now   = last_val["valor"]
        annual_n  = ((1 + cdi_now / 100) ** 252 - 1) * 100
        summary_data = [
            ("Indicador", "Valor"),
            ("CDI ao dia (%)",           f"{cdi_now:.4f}"),
            ("CDI anualizado (% a.a.)",  f"{annual_n:.2f}"),
            ("Variação vs dia anterior", f"{cdi_now - prev_val['valor']:+.4f}"),
            ("Média 12 meses (% ao dia)",f"{df['valor'].mean():.4f}"),
            ("Mínimo 12 meses",          f"{df['valor'].min():.4f}"),
            ("Máximo 12 meses",          f"{df['valor'].max():.4f}"),
            ("Data inicial",             df['data'].min().strftime('%d/%m/%Y')),
            ("Data final",               df['data'].max().strftime('%d/%m/%Y')),
            ("Total de observações",     str(len(df))),
            ("Gerado em",                datetime.now().strftime('%d/%m/%Y %H:%M')),
        ]
        for r_idx, (k, v) in enumerate(summary_data, start=1):
            ws_sum.cell(r_idx, 1, k)
            ws_sum.cell(r_idx, 2, v)
            if r_idx == 1:
                for c in [ws_sum.cell(r_idx, 1), ws_sum.cell(r_idx, 2)]:
                    c.font = Font(bold=True, color="FFFFFF", name="Calibri", size=10)
                    c.fill = teal_fill
                    c.alignment = Alignment(horizontal="center")
            else:
                fill = light_fill if r_idx % 2 == 0 else white_fill
                for c in [ws_sum.cell(r_idx, 1), ws_sum.cell(r_idx, 2)]:
                    c.fill = fill
                    c.font = Font(name="Calibri", size=10, color="0F2535")
                    c.border = thin_border
                ws_sum.cell(r_idx, 1).font = Font(bold=True, name="Calibri", size=10, color="0D6474")
        ws_sum.column_dimensions["A"].width = 28
        ws_sum.column_dimensions["B"].width = 20

    return out.getvalue()


# ── Load data ─────────────────────────────────────────────────────────────────
end_dt   = datetime.today()
start_dt = end_dt - timedelta(days=365)

with st.spinner(""):
    try:
        df = fetch_cdi(start_dt.strftime("%d/%m/%Y"), end_dt.strftime("%d/%m/%Y"))
    except Exception as e:
        st.error(f"Erro ao buscar dados da API do BCB: {e}")
        st.stop()

if df.empty:
    st.warning("Nenhum dado retornado pela API.")
    st.stop()

# ── Derived values ────────────────────────────────────────────────────────────
last_row   = df.iloc[-1]
prev_row   = df.iloc[-2] if len(df) > 1 else last_row
cdi_day    = last_row["valor"]
cdi_date   = last_row["data"].strftime("%d/%m/%Y")
delta_day  = cdi_day - prev_row["valor"]
annual_cdi = ((1 + cdi_day / 100) ** 252 - 1) * 100
min_12m    = df["valor"].min()
max_12m    = df["valor"].max()
avg_12m    = df["valor"].mean()

def delta_html(val, cls_up="mc-delta-up", cls_dn="mc-delta-down", cls_n="mc-delta-neu"):
    if val > 0:
        return f'<span class="{cls_up}">▲ +{val:.4f}%</span>'
    elif val < 0:
        return f'<span class="{cls_dn}">▼ {val:.4f}%</span>'
    return f'<span class="{cls_n}">● {val:.4f}%</span>'

# ── Navbar ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="whg-nav">
  <span class="whg-nav-label" style="font-size:1rem;color:#fff;font-weight:600;letter-spacing:0.5px;text-transform:none;">CDI Tracker</span>
  <span class="whg-nav-label">Banco Central do Brasil &nbsp;·&nbsp; Série SGS 12</span>
</div>
""", unsafe_allow_html=True)

# ── Page body wrapper ─────────────────────────────────────────────────────────
st.markdown('<div class="page-body">', unsafe_allow_html=True)

# ── Header + download button ──────────────────────────────────────────────────
hcol, bcol = st.columns([5, 1])
with hcol:
    st.markdown(f"""
    <p class="page-eyebrow">Dados de Mercado</p>
    <h1 class="page-title">Taxa CDI — Série SGS 12</h1>
    <p class="page-sub">
      Dados diários via API pública do Banco Central do Brasil.
      Referência: <strong>{cdi_date}</strong> &nbsp;·&nbsp; Cache atualizado a cada hora.
    </p>
    """, unsafe_allow_html=True)

with bcol:
    st.markdown("<div style='height:3.2rem'></div>", unsafe_allow_html=True)
    excel_bytes = build_excel(df)
    st.download_button(
        label="⬇ Exportar Excel",
        data=excel_bytes,
        file_name=f"CDI_WHG_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

# ── Metric cards ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="metric-grid">
  <div class="metric-card">
    <div class="mc-label">CDI Atual (ao dia)</div>
    <div class="mc-value">{cdi_day:.4f}<span>%</span></div>
    {delta_html(delta_day)}
    <div class="mc-sub">vs. dia anterior · ref. {cdi_date}</div>
  </div>
  <div class="metric-card">
    <div class="mc-label">CDI Anualizado (252 d.u.)</div>
    <div class="mc-value">{annual_cdi:.2f}<span>% a.a.</span></div>
    <div class="mc-sub">Equivalência anual pelo critério 252</div>
  </div>
  <div class="metric-card">
    <div class="mc-label">Média 12 meses</div>
    <div class="mc-value">{avg_12m:.4f}<span>%</span></div>
    <div class="mc-sub">Média diária do período</div>
  </div>
  <div class="metric-card">
    <div class="mc-label">Mín / Máx 12 meses</div>
    <div class="mc-value" style="font-size:1.4rem;letter-spacing:-1px;">
      {min_12m:.4f} <span style="opacity:0.3;">/</span> {max_12m:.4f}
    </div>
    <div class="mc-sub">Intervalo de variação diária</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Chart ─────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Evolução — últimos 12 meses</p>', unsafe_allow_html=True)

ma20 = df["valor"].rolling(20).mean()

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=df["data"], y=df["valor"],
    fill="tozeroy",
    fillcolor="rgba(13,100,116,0.08)",
    line=dict(color="rgba(0,0,0,0)"),
    showlegend=False,
    hoverinfo="skip",
))
fig.add_trace(go.Scatter(
    x=df["data"], y=df["valor"],
    mode="lines",
    name="CDI diário",
    line=dict(color=WHG_TEAL, width=2),
    hovertemplate="<b>%{x|%d/%m/%Y}</b><br>CDI: %{y:.4f}%<extra></extra>",
))
fig.add_trace(go.Scatter(
    x=df["data"], y=ma20,
    mode="lines",
    name="Média móvel 20d",
    line=dict(color="#f59e0b", width=1.4, dash="dot"),
    hovertemplate="<b>%{x|%d/%m/%Y}</b><br>MM20: %{y:.4f}%<extra></extra>",
))
fig.add_annotation(
    x=last_row["data"], y=cdi_day,
    text=f"  {cdi_day:.4f}%",
    showarrow=False,
    font=dict(size=11, color=WHG_TEAL, family="Inter"),
    xanchor="left",
)
fig.update_layout(
    plot_bgcolor="#ffffff",
    paper_bgcolor=WHG_BG,
    font=dict(family="Inter", color=WHG_BODY),
    margin=dict(l=0, r=20, t=10, b=0),
    height=340,
    xaxis=dict(
        showgrid=False,
        zeroline=False,
        tickformat="%b %Y",
        tickfont=dict(size=11, color=WHG_BODY),
        linecolor=WHG_DIV,
        tickcolor=WHG_DIV,
    ),
    yaxis=dict(
        showgrid=True,
        gridcolor="#f1f5f9",
        zeroline=False,
        ticksuffix="%",
        tickfont=dict(size=11, color=WHG_BODY),
        tickformat=".4f",
    ),
    legend=dict(
        orientation="h",
        x=0, y=1.1,
        font=dict(size=11),
        bgcolor="rgba(0,0,0,0)",
    ),
    hovermode="x unified",
    hoverlabel=dict(
        bgcolor=WHG_NAVY,
        bordercolor=WHG_TEAL,
        font=dict(family="Inter", size=12, color="#fff"),
    ),
)

st.plotly_chart(fig, use_container_width=True)

# ── Table ─────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Últimos 30 dias úteis</p>', unsafe_allow_html=True)

last_30 = df.tail(30).copy().iloc[::-1].reset_index(drop=True)
last_30["delta"] = last_30["valor"].diff(-1)

rows_html = ""
for i, row in last_30.iterrows():
    date_str = row["data"].strftime("%d/%m/%Y")
    val_str  = f"{row['valor']:.4f}%"
    d        = row["delta"]
    if pd.isna(d):
        tag = '<span class="tag-neu">—</span>'
    elif d > 0:
        tag = f'<span class="tag-up">▲ +{d:.4f}%</span>'
    elif d < 0:
        tag = f'<span class="tag-down">▼ {d:.4f}%</span>'
    else:
        tag = '<span class="tag-neu">= 0.0000%</span>'

    rows_html += f"""
    <tr>
      <td class="idx">{i + 1}</td>
      <td>{date_str}</td>
      <td class="num">{val_str}</td>
      <td>{tag}</td>
    </tr>"""

st.markdown(f"""
<div class="table-wrap">
  <table class="styled-table">
    <thead>
      <tr>
        <th>#</th>
        <th>Data</th>
        <th>Taxa CDI (ao dia)</th>
        <th>Variação</th>
      </tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
""", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="whg-footer">
  Dados: API pública do Banco Central do Brasil (Série SGS 12 — Taxa CDI Over) &nbsp;·&nbsp;
  Gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M")}
</div>
""", unsafe_allow_html=True)
