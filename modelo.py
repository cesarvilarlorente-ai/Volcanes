"""Modelo físico de Balance Energético Climático (EBM) para forzado volcánico.

Ecuación diferencial de capa de mezcla oceánica:
    C * d(ΔT)/dt = ΔF(t) - λ * ΔT(t)

Unidades:
    - t: años
    - ΔF: W/m² (forzamiento radiativo en la cima de la atmósfera)
    - C: W·año / (m²·K) (capacidad calorífica efectiva de la capa de mezcla)
    - λ: W / (m²·K) (parámetro de retroalimentación climática)
    - ΔT: K (o °C) anomalía térmica global en superficie
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np


# Datos de referencia basados en la conferencia de Alan Robock (Rutgers University)
ERUPCIONES_HISTORICAS = [
    {"nombre": "Tambora (1815, Indonesia)", "sulfato_tg": 109.8, "lat": "Tropical", "pico_f": -4.2},
    {"nombre": "Laki (1783, Islandia)", "sulfato_tg": 93.0, "lat": "Alta", "pico_f": -2.8},
    {"nombre": "Desconocida (1809)", "sulfato_tg": 53.7, "lat": "Tropical", "pico_f": -2.1},
    {"nombre": "Monte Pinatubo (1991, Filipinas)", "sulfato_tg": 30.1, "lat": "Tropical", "pico_f": -3.0},
    {"nombre": "Krakatau (1883, Indonesia)", "sulfato_tg": 21.9, "lat": "Tropical", "pico_f": -1.6},
    {"nombre": "Monte Santa Helena (1980, EE. UU.)", "sulfato_tg": 0.0, "lat": "Lateral", "pico_f": 0.0},
]


@dataclass
class ResultadoClima:
    tiempos: np.ndarray       # años
    forzamiento: np.ndarray   # W/m²
    delta_t: np.ndarray       # K (°C)
    sulfato_tg: float         # Tg H₂SO₄
    tau_anos: float           # tiempo de vida estratosférico (años)
    lam: float                # parámetro de feedback (W m⁻² K⁻¹)
    cap_c: float              # capacidad calorífica (W·año m⁻² K⁻¹)
    invierno_calido: float    # índice relativo de calentamiento invernal (AO+)

    @property
    def pico_enfriamiento(self) -> float:
        return float(np.min(self.delta_t))

    @property
    def tiempo_pico(self) -> float:
        return float(self.tiempos[np.argmin(self.delta_t)])

    @property
    def forzamiento_pico(self) -> float:
        return float(np.min(self.forzamiento))

    @property
    def tiempo_respuesta_c_lam(self) -> float:
        return float(self.cap_c / self.lam)


def forzamiento_volcanico(
    t: np.ndarray,
    sulfato_tg: float,
    tau_anos: float = 1.2,
    t_erupcion: float = 0.5,
    factor_escala: float = 0.08,
    latitud_tropical: bool = True,
) -> np.ndarray:
    """Genera el pulso de forzamiento radiativo ΔF(t) en W/m².

    Modeliza la formación rápida de aerosoles H₂SO₄ (~2 meses) y su
    decaimiento exponencial en la estratosfera con constante tau_anos.
    """
    dt = t - t_erupcion
    f = np.zeros_like(t, dtype=float)
    mask = dt >= 0

    # Si es tropical se distribuye por ambos hemisferios (mayor eficiencia global)
    eficiencia = 1.0 if latitud_tropical else 0.55
    f_max = -factor_escala * sulfato_tg * eficiencia

    # Rampa de oxidación SO2 -> H2SO4 (~0.2 años) y decaimiento exponencial
    tau_form = 0.2
    pulso = (1.0 - np.exp(-dt[mask] / tau_form)) * np.exp(-dt[mask] / tau_anos)
    if np.max(pulso) > 0:
        pulso = pulso / np.max(pulso)
    f[mask] = f_max * pulso
    return f


def simular_ebm(
    sulfato_tg: float,
    tau_anos: float = 1.2,
    lam: float = 1.25,
    cap_c: float = 7.5,
    t_max: float = 10.0,
    n_puntos: int = 500,
    latitud_tropical: bool = True,
) -> ResultadoClima:
    """Resuelve C * d(ΔT)/dt = ΔF(t) - λ * ΔT(t) mediante integración exacta (Crank-Nicolson / Euler implícito)."""
    t = np.linspace(0.0, t_max, n_puntos)
    dt = t[1] - t[0]
    f = forzamiento_volcanico(
        t, sulfato_tg=sulfato_tg, tau_anos=tau_anos, latitud_tropical=latitud_tropical
    )

    delta_t = np.zeros_like(t)
    # Integración implícita Crank-Nicolson (incondicionalmente estable)
    for i in range(n_puntos - 1):
        rhs = (
            delta_t[i] * (1.0 - 0.5 * dt * lam / cap_c)
            + 0.5 * (dt / cap_c) * (f[i] + f[i + 1])
        )
        delta_t[i + 1] = rhs / (1.0 + 0.5 * dt * lam / cap_c)

    # Estimación heurística del gradiente estratosférico (Winter Warming)
    # Mayor en erupciones tropicales por calentamiento ecuatorial estratosférico
    invierno = (0.12 * sulfato_tg) if latitud_tropical else (0.02 * sulfato_tg)

    return ResultadoClima(
        tiempos=t,
        forzamiento=f,
        delta_t=delta_t,
        sulfato_tg=sulfato_tg,
        tau_anos=tau_anos,
        lam=lam,
        cap_c=cap_c,
        invierno_calido=min(invierno, 3.5),
    )


def mapa_anomalia_2d(
    pico_enfriamiento: float,
    invierno_calido: float,
    estacion: str = "Media anual",
    n_lat: int = 60,
    n_lon: int = 120,
):
    """Genera un mapa esquemático latitud-longitud de anomalías de temperatura (°C).

    Representa conceptualmente el enfriamiento global frente al patrón de
    'Winter Warming' (calentamiento invernal en Eurasia/Europa norte).
    """
    lats = np.linspace(-90, 90, n_lat)
    lons = np.linspace(-180, 180, n_lon)
    LON, LAT = np.meshgrid(lons, lats)

    # Enfriamiento de fondo ligeramente mayor en continentes/latitudes medias
    base = pico_enfriamiento * (0.7 + 0.5 * np.cos(np.deg2rad(LAT)))

    if estacion == "Invierno boreal (Winter Warming)":
        # Anomalía positiva sobre Eurasia/Norte de Europa (45°N-75°N, -10°E a 110°E)
        gauss_eu = np.exp(-((LAT - 60) / 14) ** 2 - ((LON - 40) / 55) ** 2)
        anom = base + (invierno_calido * 1.1) * gauss_eu
        # Enfriamiento adicional en Oriente Medio / Norte de África
        gauss_af = np.exp(-((LAT - 25) / 12) ** 2 - ((LON - 35) / 30) ** 2)
        anom -= 0.45 * abs(pico_enfriamiento) * gauss_af
    else:
        anom = base

    return lons, lats, anom
