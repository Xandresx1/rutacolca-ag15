# HU-RC-21 · Calcular el reembolso por cancelación

Como **agente de soporte** de RutaColca quiero **calcular el reembolso de una reserva cancelada**
para **proponer un monto correcto y saber si debe derivarlo a un supervisor**.

## Reglas
- Cancelación por **clima** u **operador**: se devuelve el 100 %.
- Cancelación del **cliente**: 72 h o más antes del tour → 100 %; de 24 h a menos de 72 h → 50 %; menos de 24 h → 0 %.
- El monto se calcula en soles con dos decimales, redondeando la mitad hacia arriba (S/ 60.125 → S/ 60.13).
- Si el monto supera el límite del agente (`politica.LIMITE_AGENTE`, S/ 300), se deriva a un supervisor.
- Entradas inválidas (monto ≤ 0 o > 10 000, horas negativas, motivo desconocido) se rechazan con `ValueError`.

## Criterios de aceptación
```gherkin
Escenario: cancelación del cliente con 72 horas exactas
  Dado un pago de S/ 120.00
  Cuando el cliente cancela 72 horas antes
  Entonces el reembolso es S/ 120.00 (100 %) y no se deriva

Escenario: cancelación del cliente con 30 horas
  Dado un pago de S/ 120.25
  Cuando el cliente cancela 30 horas antes
  Entonces el reembolso es S/ 60.13 (50 %)

Escenario: cancelación por clima de un tour caro
  Dado un pago de S/ 520.00
  Cuando el operador cancela por clima
  Entonces el reembolso es S/ 520.00 y se deriva a un supervisor
```

## Criterios agregados por el grupo (AG-15, Parte A, Paso 1)
```gherkin
Escenario: cancelación del cliente con 24 horas exactas (borde inferior del 50 %)
  Dado un pago de S/ 100.00
  Cuando el cliente cancela 24 horas antes
  Entonces el reembolso es S/ 50.00 (50 %) y no se deriva
  Y si en cambio cancela 23.9 horas antes, el reembolso es S/ 0.00 (0 %)

Escenario: cancelación con motivo desconocido (entrada inválida)
  Dado un pago de S/ 100.00
  Cuando se registra una cancelación 10 horas antes con el motivo "lluvia"
  Entonces la función rechaza la solicitud con ValueError y no propone ningún monto

Escenario: reembolso exactamente en el límite del agente
  Dado un pago de S/ 300.00
  Cuando el cliente cancela 80 horas antes
  Entonces el reembolso es S/ 300.00 (100 %) y NO se deriva, porque no supera politica.LIMITE_AGENTE
  Y si el pago hubiera sido S/ 300.01, el reembolso es S/ 300.01 y SÍ se deriva a un supervisor
```

### Qué borde cubre cada escenario nuevo
| N.º | Escenario | Borde cubierto | Prueba en `tests/` que lo verifica |
|-----|-----------|----------------|-----------------------------------|
| 4 | 24 h exactas → 50 %; 23.9 h → 0 % | Límite inferior del tramo de 50 % (`>=` 24, no `>`), y el salto a 0 % | `test_porcentaje_por_anticipacion_del_cliente[24-50]` y `[23.9-0]` |
| 5 | Motivo "lluvia" → `ValueError` | Entrada inválida: motivo fuera de `politica.MOTIVOS` | `test_rechaza_entradas_invalidas[100-10-lluvia]` |
| 6 | S/ 300.00 no se deriva; S/ 300.01 sí | Límite del agente: la regla es *supera* (`>`), no *alcanza* (`>=`), y sale de `politica.LIMITE_AGENTE` | `test_deriva_a_supervisor_segun_la_politica` |
