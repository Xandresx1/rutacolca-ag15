# AGENTS.md · RutaColca

## Proyecto
Plataforma de reservas de tours al valle del Colca. Python 3.12. Paquete `rutacolca/`.
Las reglas de negocio compartidas (límite del agente de soporte, motivos de cancelación válidos)
viven en `rutacolca/politica.py`: **impórtalas, nunca las copies ni las reescribas**.
La especificación de cada historia está en `specs/<historia>/spec.md` y sus pruebas en `tests/`.

## Cómo trabajar
1. Antes de escribir código, lee en este orden: este archivo, `specs/<historia>/spec.md`,
   `rutacolca/politica.py` y las pruebas ya existentes en `tests/`.
2. Trabaja con TDD: las pruebas en `tests/` se escriben (o actualizan) primero, a partir de la
   especificación, **nunca a partir del código**. Luego escribe el código mínimo que las haga pasar.
3. Avanza por tareas pequeñas: una regla de la spec por ciclo rojo → verde → refactor. Muestra el
   resultado de `pytest` después de cada ciclo y espera la revisión de una persona antes de seguir.
4. Implementa solo lo que pide la historia. Si crees que falta algo (una notificación, un log,
   un parámetro nuevo), **pregunta**; no lo agregues por tu cuenta.
5. Un commit por tarea, con el identificador de la historia en el mensaje (`HU-RC-21: ...`).
6. Si algo de la especificación es ambiguo, pide aclaración en lugar de asumir. Todo dato de
   ejemplo debe ser ficticio.

## Compuertas obligatorias
Antes de proponer un cambio o abrir un Pull Request, deben pasar las siete compuertas:
```
python -m pytest -q tests                      # 15/15 pruebas de la especificación
python calidad/verificar.py rutacolca.reembolso  # debe terminar en "Resultado: 7/7 compuertas"
```
Si una compuerta falla, corrige el código (no la prueba ni la compuerta) y vuelve a ejecutar.
El mismo comando se ejecuta en CI (`.github/workflows/calidad.yml`) en cada Pull Request.

## Prohibido
- **Dependencias fuera de `calidad/dependencias_aprobadas.txt`.** No sugieras ni importes paquetes
  que no estén en esa lista (evita paquetes inventados como `reembolsos_peru`). Si crees que hace
  falta uno, propónlo en el PR con su enlace a PyPI y espera la aprobación.
- **`shell=True`, `eval`, `exec` o `subprocess` con datos de entrada.** Ninguna función de cálculo
  ejecuta comandos del sistema.
- **Efectos secundarios no pedidos** en funciones de cálculo: enviar correos, llamar a la red,
  escribir archivos o imprimir. `calcular_reembolso` es una función pura: recibe datos y devuelve datos.
- **Escribir a mano límites, porcentajes o listas que ya existen en `politica.py`** (por ejemplo
  `300`, `500` o `("cliente", "clima", "operador")`). Usa `LIMITE_AGENTE` y `MOTIVOS`.
- **`float` para dinero.** Los montos se representan con `decimal.Decimal` y se redondean a dos
  decimales con `ROUND_HALF_UP`; nunca con `round()`.
- **Aceptar entradas sin validar.** Monto ≤ 0 o > 10 000, horas negativas o motivo desconocido
  deben lanzar `ValueError` con un mensaje claro.
- **Escribir pruebas que confirmen lo que el código ya hace.** Cada prueba debe citar la regla de la
  spec que verifica y cubrir los bordes exactos (`>=` frente a `>`).
- **Datos personales reales, claves, tokens o correos** en el código, las pruebas, los commits o los prompts.
- **Marcar un PR como listo** sin adjuntar la salida de `calidad/verificar.py` con 7/7.
