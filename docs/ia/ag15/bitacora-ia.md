# Bitácora de uso de IA · AG-15 · HU-RC-21

Grupo: Ore Soto, Andres Raul · Suarez Huamani, Marco Antonio · Yunque Quispe, Gustavo Alonso · Palma Apaza, Santiago Enrique.
Asistente usado en la Parte B: asistente de IA en **modo agente** (edita archivos y ejecuta `pytest` en el
repositorio), guiado por `AGENTS.md`, `specs/hu-rc-21/spec.md` y las 15 pruebas de `tests/`.
Datos: solo ficticios; ningún dato personal, clave ni token en prompts ni código.

## Parte A · En clase (25 min, sin IA)

| Momento | Tiempo | Qué hicimos | Resultado |
|---------|-------:|-------------|-----------|
| Especificar | 7 min | Tres escenarios Gherkin nuevos: 24 h exactas, motivo desconocido, límite del agente (S/ 300.00 vs S/ 300.01). | `specs/hu-rc-21/spec.md` (E1) |
| Revisar | 9 min | Lectura del diff con el Anexo A, sin ejecutar nada. 6 defectos en el código + 1 en las pruebas, con línea. | Tabla 5 en `revision-pr.md` (E2) |
| Decidir | 5 min | «Solicitar cambios», defectos ordenados por gravedad; cada defecto asociado a su compuerta. | Sección 2 y 5 de `revision-pr.md` |
| Socializar | 4 min | Defecto más grave: inyección de comandos con `shell=True` en un correo que nadie pidió. Regla: «Ninguna función de cálculo ejecuta comandos ni tiene efectos secundarios». | `AGENTS.md` (E4) |

## Parte B · Extensión

### Paso 5 · Ejecutar las pruebas de la spec sobre el borrador (sin IA)
```
MODULO=borrador_ia.reembolso_v0 python -m pytest -q tests   -> 8 failed, 7 passed
python -m pytest -q tests_ia                                  -> 3 passed
python calidad/verificar.py borrador_ia.reembolso_v0          -> Resultado: 2/7 compuertas
```
Salidas completas en `docs/ia/ag15/salidas/01…03`.

### Paso 6 · AGENTS.md e implementación con TDD (con asistente en modo agente)

| # | Prompt (resumen) | Propuesta del asistente | Revisión humana / corrección | pytest |
|---|------------------|--------------------------|------------------------------|--------|
| 0 | *(sin código)* `python -m pytest -q tests` | — | Confirmamos el **rojo** inicial: `ERROR tests/test_reembolso.py` (ModuleNotFoundError). | 1 error |
| 1 | «Lee AGENTS.md, specs/hu-rc-21/spec.md y tests/. Implementa en `rutacolca/reembolso.py` **solo la tarea 1**: el porcentaje según motivo y horas, con los bordes `>= 72` y `>= 24`. No toques dinero ni validaciones todavía.» | Función `porcentaje_reembolso` + `calcular_reembolso` mínimo (monto en float, `requiere_supervisor=False`). | Aceptado como paso intermedio de TDD (código mínimo). Verificamos que los dos bordes exactos pasan. | 8 passed, 7 failed |
| 2 | «Tarea 2: representa el dinero con `Decimal(str(...))`, redondea a 2 decimales con `ROUND_HALF_UP` y calcula `requiere_supervisor` con `politica.LIMITE_AGENTE`. Prohibido escribir 300 a mano.» | Importó `LIMITE_AGENTE` y `MOTIVOS` de `politica.py`, `quantize(Decimal("0.01"), ROUND_HALF_UP)`, comparación `reembolso > LIMITE_AGENTE`. | Aceptado. Comprobamos a mano `120.25 × 50 % = 60.125 → 60.13` y `300.00 → no deriva`. | 10 passed, 5 failed |
| 3 | «Tarea 3: valida entradas y lanza `ValueError` para monto ≤ 0 o > 10 000, horas negativas y motivo fuera de `politica.MOTIVOS`. Mensajes claros, sin datos personales.» | Función privada `_validar(...)` con tres comprobaciones y constantes nombradas (`MONTO_MAXIMO`, `HORAS_REEMBOLSO_TOTAL`, …). Además agregó un `try/except InvalidOperation` para montos no numéricos. | **Corrección 1:** el `try/except` no está en la spec (YAGNI) y dejó una rama sin probar (cobertura 94 %). Le pedimos quitarlo: «Haz solo lo que pide la historia». Cobertura → 100 %. | 15 passed |
| 4 | «Ejecuta `python calidad/verificar.py rutacolca.reembolso` y pega la salida.» | 7/7 compuertas, cobertura 100 %, complejidad máxima 4. | Aceptado. Leímos el archivo final línea por línea: todos podemos explicar cada una. | 15 passed · 7/7 |

**Correcciones al asistente:** 1 (alcance no pedido en el ciclo 3). **Propuestas rechazadas:** 0 completas.
**Qué habría pasado sin AGENTS.md:** el mismo asistente, con el prompt vago «haz la función de reembolso»,
produce el borrador del PR (6 defectos). Con AGENTS.md + spec + pruebas antes, llegó a 15/15 en tres ciclos.

### Paso 7 · Compuertas
```
python calidad/verificar.py rutacolca.reembolso
PASA  1. Pruebas de la spec    15 passed in 0.04s
PASA  2. Cobertura >= 90 %     100 %
PASA  3. Estilo y errores      sin avisos
PASA  4. Seguridad (bandit)    sin hallazgos medios o altos
PASA  5. Complejidad <= 10     máxima 4
PASA  6. Dependencias aprobadas solo stdlib, aprobadas o internas
PASA  7. Regla de la política  usa politica.LIMITE_AGENTE

Resultado: 7/7 compuertas
```

### Paso 8 · Prompt P1 (la IA como segunda revisora)
Prompt: «Actúa como revisor senior de Python en un equipo que usa TDD. Contexto: [spec.md, diff del PR,
AGENTS.md]. Tarea: lista los defectos del PR con su línea y gravedad. No reescribas el código.»
Resultado y comparación: sección 4 de `revision-pr.md`. Hizo falta un segundo prompt («revisa también
`tests_ia/`») para que encontrara la prueba complaciente.

## Tiempo invertido (aproximado)

| Actividad | Tiempo |
|-----------|-------:|
| Parte A en clase | 25 min |
| Paso 5 (ejecutar borrador, explicar la prueba complaciente) | 10 min |
| Paso 6 (AGENTS.md: 15 min · TDD con asistente, 3 ciclos + 1 corrección: 20 min) | 35 min |
| Paso 7 (compuertas) | 5 min |
| Paso 8 (P1, comparación, PR y bitácora) | 30 min |
| **Total** | **≈ 1 h 45 min** |

## Lecciones
1. La IA con un prompt vago produjo 6 defectos; con spec, pruebas y AGENTS.md produjo código correcto en 3 ciclos. **La IA amplifica lo que el equipo ya hace.**
2. La prueba complaciente (72 h → 50 %) es el defecto más peligroso porque convierte un error en «evidencia».
3. La cobertura (94 %) y la complejidad (6) del borrador eran «buenas»: ninguna compuerta basta sola.
4. Para saber si la IA nos acelera habría que **medir** tiempo por tarea con y sin IA, compuertas al primer intento y cambios pedidos en revisión, no preguntarnos cómo nos sentimos (METR 2025).
