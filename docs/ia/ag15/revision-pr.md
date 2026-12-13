# AG-15 · Revisión del Pull Request de la IA (HU-RC-21)

Archivo revisado: `borrador_ia/reembolso_v0.py` y `tests_ia/test_reembolso_ia.py`.
Revisión hecha **leyendo el diff**, con la lista de verificación del Anexo A, sin ejecutar nada (Paso 2).
Las salidas de las compuertas que confirman cada defecto están en `docs/ia/ag15/salidas/`.

## 1. Hoja de revisión del PR (Tabla 5)

| N.º | Línea(s) | Defecto | Riesgo | Compuerta que lo detectaría |
|----:|----------|---------|--------|-----------------------------|
| 1 | 5–8 | Importa `reembolsos_peru`, un paquete que **no existe** en PyPI (dependencia alucinada), y si falla cae en silencio a `round`. | Cadena de suministro: alguien puede registrar ese nombre con código malicioso (*slopsquatting*, Spracklen et al., 2025). Además el comportamiento cambia según el entorno. | **6. Dependencias aprobadas** (`reembolsos_peru` no está en `dependencias_aprobadas.txt`). |
| 2 | 14 | `horas_antes > 72` en lugar de `>= 72`: con 72 h exactas devuelve 50 % y no 100 %. | Contradice la spec («72 h o más → 100 %»); el cliente pierde la mitad de su dinero justo en el borde. | **1. Pruebas de la spec** (`test_porcentaje_por_anticipacion_del_cliente[72-100]`). |
| 3 | 20 | Dinero en `float` y redondeo con `round()` (mitad al par, *banker's rounding*): `round(60.125, 2)` → `60.12`. | Centavos mal calculados; la spec exige mitad hacia arriba (S/ 60.13). Errores acumulados en miles de reembolsos. | **1. Pruebas de la spec** (`test_redondeo_mitad_hacia_arriba`). |
| 4 | 21 | Límite de derivación escrito a mano: `monto > 500`, cuando `politica.LIMITE_AGENTE` es S/ 300 (AG-13). | Reembolsos entre S/ 300.01 y S/ 500 saldrían sin supervisor; regla duplicada y contradictoria con la fuente única. | **7. Regla de la política** («límite escrito a mano») y **1. Pruebas de la spec** (`test_deriva_a_supervisor_segun_la_politica`). |
| 5 | 3, 11, 22–23 | Efecto secundario **no pedido** (envío de correo) hecho con `subprocess.run(..., shell=True)` e interpolando `correo_cliente` sin sanear. | **Inyección de comandos**: un «correo» como `a@b.pe; rm -rf /` se ejecuta en el servidor. Además la función deja de ser pura y testeable, y envía datos personales por `mail`. | **3. Estilo y errores** (ruff `S602`) y **4. Seguridad** (bandit `B602`, severidad alta). Que el correo *no fue pedido* solo lo ve la revisión humana. |
| 6 | 11–19 | No valida entradas: acepta monto ≤ 0 o > 10 000, horas negativas y motivos desconocidos (p. ej. `"lluvia"` se trata como cliente con 0 %). No usa `politica.MOTIVOS`. | Reembolsos negativos o de montos imposibles; un motivo mal escrito niega silenciosamente el reembolso en vez de fallar. | **1. Pruebas de la spec** (los 5 casos de `test_rechaza_entradas_invalidas`). |
| 7 | tests_ia 9–10 | `test_reembolso_medio` afirma que **72 h → 50 %**: la prueba se escribió desde el código, no desde la spec, y **confirma el defecto 2**. Las 3 pruebas usan enteros, no prueban redondeo, límite del agente ni entradas inválidas. | Falsa confianza («3/3 pasan ✅»): las pruebas protegen el error en vez de detectarlo. | **Ninguna compuerta automática** la detecta por sí sola: solo el contraste humano con la spec (Anexo A: «¿las pruebas vienen de la spec o del código?»). Indirectamente, la compuerta 1 muestra la contradicción. |

**Resumen frente a la lista de verificación (Anexo A):** no cumple los criterios de la spec (defectos 2, 3, 4, 6); las pruebas vienen del código (7); la dependencia no existe ni está aprobada (1); hay código inseguro (5); no reutiliza las reglas del proyecto (4 y 6); el dinero se maneja mal (3); hace más de lo que pide la historia (5); y el equipo no puede explicar qué hace `redondear` cuando el paquete falta (1).

## 2. Decisión (Paso 3): comentario de revisión en GitHub

> **🔴 Solicitar cambios** — *Review: Request changes*
>
> Gracias por el borrador, pero **no se puede fusionar** en su estado actual. Las 3 pruebas incluidas
> pasan, pero las 15 pruebas de la especificación (`tests/test_reembolso.py`) fallan 8 y las
> compuertas dan **2/7**. Ordeno los hallazgos por gravedad y lo que pido corregir:
>
> 1. **[Crítico · seguridad] L22–23** `subprocess.run(f"... | mail {correo_cliente}", shell=True)`
>    permite inyección de comandos y además la historia **no pide** enviar correos. Eliminar el
>    parámetro `correo_cliente` y todo el envío; `calcular_reembolso` debe ser una función pura.
> 2. **[Crítico · cadena de suministro] L5–8** `reembolsos_peru` no existe en PyPI ni en
>    `calidad/dependencias_aprobadas.txt`. Quitar el import y el `try/except`; usar `decimal` de la stdlib.
> 3. **[Alto · regla de negocio] L21** El límite es `politica.LIMITE_AGENTE` (S/ 300), no `500`.
>    Importar la constante; no escribir números a mano.
> 4. **[Alto · regla de negocio] L14** Debe ser `horas_antes >= 72` (72 h o más → 100 %).
> 5. **[Alto · dinero] L20** Usar `Decimal(str(monto_pagado))` y `quantize(Decimal("0.01"), ROUND_HALF_UP)`;
>    `float` + `round` da S/ 60.12 donde la spec exige S/ 60.13.
> 6. **[Alto · robustez] L11–19** Validar entradas y lanzar `ValueError` para monto ≤ 0 o > 10 000,
>    horas negativas y motivos fuera de `politica.MOTIVOS`.
> 7. **[Medio · pruebas] tests_ia L9–10** `test_reembolso_medio` asume que 72 h → 50 %, que es
>    exactamente el error de L14. Eliminar `tests_ia/` y usar las pruebas de la spec en `tests/`.
>
> Para reabrir: `python calidad/verificar.py rutacolca.reembolso` debe dar **7/7** y adjuntar la salida.

**¿Bastan las 3 pruebas que pasan y la descripción «todas las pruebas pasan»?** No. Las pruebas del PR
las escribió el mismo asistente **a partir de su código**, así que solo demuestran que el código hace lo
que el código hace. `test_reembolso_medio` incluso fija el comportamiento erróneo (72 h → 50 %). No prueban
redondeo, límite del agente ni entradas inválidas, y «3/3» sin una spec detrás no dice nada sobre la
historia. La evidencia válida son las pruebas derivadas de la especificación (15) y las compuertas (7).

## 3. Paso 5 · Por qué una prueba de la IA confirma su propio error

Salida real (`docs/ia/ag15/salidas/01_pytest_borrador.txt` y `02_pytest_tests_ia.txt`):
`MODULO=borrador_ia.reembolso_v0 pytest tests` → **8 failed, 7 passed**; `pytest tests_ia` → **3 passed**.

`tests_ia/test_reembolso_ia.py::test_reembolso_medio` afirma `calcular_reembolso(100, 72, "cliente")["porcentaje"] == 50`.
La especificación dice «72 h **o más** → 100 %» y la prueba de la spec `[72-100]` lo exige. El asistente
escribió primero `horas_antes > 72` y luego generó una prueba que *describe* ese código. La prueba pasa
precisamente porque el código está mal: es una **prueba complaciente**, que protege el defecto en lugar de
detectarlo. Por eso el orden importa: las pruebas se escriben **desde la spec, antes** del código.

## 4. Comparación con la IA como segunda revisora (Prompt P1, Paso 8)

Se le pidió a un asistente (modo revisor senior, con `spec.md`, el diff del PR y nuestro `AGENTS.md`
como contexto) que listara los defectos con línea y gravedad, sin reescribir el código.

| Aspecto | Revisión del grupo (Paso 2) | Revisión de la IA (P1) |
|---------|-----------------------------|-------------------------|
| Defectos del código encontrados | 6 de 6 | 6 de 6 (mismas líneas) |
| Defecto en las pruebas del PR | Sí (n.º 7, `test_reembolso_medio`) | **No** en la primera pasada: solo revisó `reembolso_v0.py`. Lo encontró al pedirle explícitamente «revisa también `tests_ia/`». |
| Hallazgos adicionales de la IA | — | (a) `import subprocess` queda sin uso al quitar el correo; (b) `motivo == "clima" or motivo == "operador"` podría ser `motivo in (...)`; (c) sugirió validar que `monto_pagado` sea numérico (no está en la spec). |
| Falsos positivos / ruido | — | Marcó como «medio» el aviso B404 de bandit (`import subprocess`), que es de severidad baja y desaparece con el defecto 5. La sugerencia (c) agrega alcance no pedido. |
| Omisiones | Ninguna respecto a la pista «6 + 1». | No señaló que el envío de correo era un efecto **no pedido por la historia**; lo trató solo como problema de seguridad. Tampoco relacionó el `500` con el AG-13. |
| Gravedad asignada | Inyección de comandos y paquete inexistente como críticos. | Coincide; puso el redondeo como «bajo» (nosotros «alto», porque es dinero). |

**Conclusión:** la IA es útil como segunda lectura rápida (encontró lo mismo en segundos y sugirió
limpiezas menores), pero **no reemplaza la revisión humana**: no sabe lo que la historia *no* pide, no
conoce los acuerdos previos del equipo (AG-13) y, sin que se lo indiquen, no revisa las pruebas que vienen
en el mismo PR. La decisión y la responsabilidad siguen siendo del equipo.

## 5. Asociación defecto → compuerta y por qué ninguna basta sola

| Compuerta | Defectos que detecta | Defectos que se le escapan |
|-----------|----------------------|----------------------------|
| 1. Pruebas de la spec | 2, 3, 4, 6 (y evidencia indirecta del 7) | 1, 5: el borrador pasa 7 pruebas aun con el paquete inexistente y el `shell=True`. |
| 2. Cobertura ≥ 90 % | ninguno (el borrador da **94 %**) | todos: la cobertura mide qué líneas se ejecutan, no si hacen lo correcto. |
| 3. Estilo y errores (ruff) | 5 (`S602`) | 1, 2, 3, 4, 6, 7 |
| 4. Seguridad (bandit) | 5 (`B602`) | 1, 2, 3, 4, 6, 7 |
| 5. Complejidad ≤ 10 | ninguno (máxima 6) | todos: el código defectuoso es simple. |
| 6. Dependencias aprobadas | 1 | el resto |
| 7. Regla de la política | 4 | el resto |
| Revisión humana | 5 (efecto no pedido), 7 (prueba complaciente), «¿podemos explicar cada línea?» | — |

El borrador pasa 2 de 7 compuertas (cobertura y complejidad) y aun así tiene 7 defectos. Cada compuerta ve
una clase distinta de problema; solo juntas, y con una persona que contraste contra la spec, cubren el PR.
