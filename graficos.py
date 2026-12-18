"""Gráficas Plotly independientes de Streamlit para facilitar la edición."""
from __future__ import annotations
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

COLORS = ["#2E7DAB", "#0D9488", "#EAAD5C", "#D35B6B", "#6366F1"]


def formatear(fig, alto=380, *, separar_leyenda=False):
    fig.update_layout(
        font=dict(family="Arial, sans-serif", size=13, color="#223248"),
        margin=dict(l=18, r=18, t=48, b=26),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=alto,
        legend=dict(orientation="h", y=1.10, x=0),
        hoverlabel=dict(bgcolor="white", font_color="#17324B"),
    )
    if separar_leyenda:
        fig.update_layout(
            margin=dict(t=95),
            title=dict(y=0.97, yref="container", yanchor="top"),
            legend=dict(orientation="h", x=0, xanchor="left", y=1.03, yanchor="bottom"),
        )
    fig.update_xaxes(showgrid=True, gridcolor="#E6EDF4", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#E6EDF4", zeroline=False)
    return fig


def grafica_erupciones(df: pd.DataFrame):
    fig = go.Figure()
    colores_bar = [
        "#0D9488" if lat == "Tropical" else ("#EAAD5C" if lat == "Alta" else "#94A3B8")
        for lat in df["lat"]
    ]
    fig.add_trace(
        go.Bar(
            x=df["nombre"],
            y=df["sulfato_tg"],
            marker_color=colores_bar,
            text=[f"{v:.1f} Tg" for v in df["sulfato_tg"]],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Sulfato: %{y:.1f} Tg<extra></extra>",
        )
    )
    fig.update_layout(
        title="Inyección de aerosoles de sulfato estratosférico (últimos 250 años)",
        xaxis_title="",
        yaxis_title="Sulfato inyectado (Tg)",
    )
    fig.update_yaxes(range=[0, df["sulfato_tg"].max() * 1.18 if len(df) else 10])
    return formatear(fig, 400)


def grafica_ebm_doble(res):
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.12,
        subplot_titles=[
            "Forzamiento radiativo volcánico ΔF(t) [W/m²]",
            "Respuesta térmica global en superficie ΔT(t) [°C]",
        ],
    )
    fig.add_trace(
        go.Scatter(
            x=res.tiempos,
            y=res.forzamiento,
            mode="lines",
            name="ΔF(t) [W/m²]",
            line=dict(color=COLORS[3], width=3),
            fill="tozeroy",
            fillcolor="rgba(211, 91, 107, 0.14)",
            hovertemplate="t = %{x:.2f} años<br>ΔF = %{y:.2f} W/m²<extra></extra>",
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=res.tiempos,
            y=res.delta_t,
            mode="lines",
            name="ΔT(t) [°C]",
            line=dict(color=COLORS[0], width=3.2),
            fill="tozeroy",
            fillcolor="rgba(46, 125, 171, 0.14)",
            hovertemplate="t = %{x:.2f} años<br>ΔT = %{y:.3f} °C<extra></extra>",
        ),
        row=2,
        col=1,
    )
    fig.update_xaxes(title_text="Tiempo desde el inicio (años)", row=2, col=1)
    fig.update_yaxes(title_text="W/m²", row=1, col=1)
    fig.update_yaxes(title_text="°C", row=2, col=1)
    return formatear(fig, 520)


def grafica_mapa_anomalia(lons, lats, anom, titulo: str):
    fig = go.Figure(
        data=go.Heatmap(
            x=lons,
            y=lats,
            z=anom,
            colorscale="RdBu_r",
            zmid=0.0,
            colorbar=dict(title="ΔT (°C)", thickness=14),
            hovertemplate="Lon: %{x:.0f}°<br>Lat: %{y:.0f}°<br>ΔT: %{z:+.2f} °C<extra></extra>",
        )
    )
    fig.update_layout(
        title=titulo,
        xaxis_title="Longitud (°)",
        yaxis_title="Latitud (°)",
    )
    fig.update_yaxes(range=[-90, 90])
    fig.update_xaxes(range=[-180, 180])
    return formatear(fig, 400)


def comparar_escenarios_ebm(lista_casos):
    fig = go.Figure()
    for i, (nombre, res) in enumerate(lista_casos):
        fig.add_trace(
            go.Scatter(
                x=res.tiempos,
                y=res.delta_t,
                mode="lines",
                name=nombre,
                line=dict(color=COLORS[i % len(COLORS)], width=3),
                hovertemplate=f"<b>{nombre}</b><br>t = %{{x:.2f}} años<br>ΔT = %{{y:.3f}} °C<extra></extra>",
            )
        )
    fig.update_layout(
        title="Comparativa de anomalía térmica superficial ΔT(t)",
        xaxis_title="Tiempo (años)",
        yaxis_title="Anomalía térmica ΔT (°C)",
    )
    return formatear(fig, 420, separar_leyenda=True)
