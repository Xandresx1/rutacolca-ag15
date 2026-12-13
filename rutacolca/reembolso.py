"""HU-RC-21 · Calcular el reembolso por cancelación.

Implementado con TDD a partir de specs/hu-rc-21/spec.md y tests/test_reembolso.py.
Función pura: no envía correos, no toca la red ni el sistema de archivos.
Las reglas compartidas (límite del agente, motivos válidos) viven en rutacolca/politica.py.
"""
from decimal import ROUND_HALF_UP, Decimal

from rutacolca.politica import LIMITE_AGENTE, MOTIVOS

MOTIVOS_REEMBOLSO_TOTAL = ("clima", "operador")   # motivos ajenos al cliente: se devuelve todo
MONTO_MINIMO = Decimal("0")                        # exclusivo: el pago debe ser mayor que cero
MONTO_MAXIMO = Decimal("10000")                    # inclusivo: tope de una reserva en soles
HORAS_REEMBOLSO_TOTAL = 72                         # >= 72 h antes del tour -> 100 %
HORAS_REEMBOLSO_MEDIO = 24                         # >= 24 h y < 72 h       -> 50 %
CENTIMOS = Decimal("0.01")


def _validar(monto: Decimal, horas_antes: float, motivo: str) -> None:
    """Rechaza con ValueError las entradas fuera de la especificación."""
    if not MONTO_MINIMO < monto <= MONTO_MAXIMO:
        raise ValueError(f"Monto pagado fuera de rango (0, {MONTO_MAXIMO}]: {monto}")
    if horas_antes < 0:
        raise ValueError(f"Las horas antes del tour no pueden ser negativas: {horas_antes}")
    if motivo not in MOTIVOS:
        raise ValueError(f"Motivo desconocido {motivo!r}; los válidos son {MOTIVOS}")


def porcentaje_reembolso(horas_antes: float, motivo: str) -> int:
    """Porcentaje a devolver según el motivo y la anticipación de la cancelación."""
    if motivo in MOTIVOS_REEMBOLSO_TOTAL:
        return 100
    if horas_antes >= HORAS_REEMBOLSO_TOTAL:
        return 100
    if horas_antes >= HORAS_REEMBOLSO_MEDIO:
        return 50
    return 0


def calcular_reembolso(monto_pagado, horas_antes: float, motivo: str) -> dict:
    """Calcula el reembolso de una reserva cancelada.

    Devuelve un dict con `monto` (Decimal en soles, dos decimales, mitad hacia arriba),
    `porcentaje` (0, 50 o 100) y `requiere_supervisor` (True si el monto supera
    politica.LIMITE_AGENTE).
    """
    monto = Decimal(str(monto_pagado))
    _validar(monto, horas_antes, motivo)
    pct = porcentaje_reembolso(horas_antes, motivo)
    reembolso = (monto * pct / 100).quantize(CENTIMOS, rounding=ROUND_HALF_UP)
    return {
        "monto": reembolso,
        "porcentaje": pct,
        "requiere_supervisor": reembolso > LIMITE_AGENTE,
    }
