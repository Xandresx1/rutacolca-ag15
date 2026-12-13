# RutaColca · AG-15 · Revisar un Pull Request de la IA (HU-RC-21)

Construcción de Software (1703243) · 2026-B · EPIS-UNSA

## Estructura
```
specs/hu-rc-21/spec.md        E1 · especificación con los 6 escenarios Gherkin
docs/ia/ag15/revision-pr.md   E2 · hoja de revisión del PR, decisión y comparación con la IA
rutacolca/reembolso.py        E3 · implementación con TDD (15/15 pruebas, 7/7 compuertas)
docs/ia/ag15/salidas/         E3 · salidas reales de pytest y calidad/verificar.py
AGENTS.md                     E4 · reglas para el asistente de IA
docs/ia/ag15/bitacora-ia.md   E5 · bitácora de prompts, correcciones y tiempo
borrador_ia/, tests_ia/       el PR de la IA, tal como llegó (NO usar en producción)
tests/                        las 15 pruebas escritas desde la especificación
calidad/verificar.py          las 7 compuertas de calidad (también en CI)
```

## Cómo ejecutar
```bash
pip install pytest pytest-cov ruff bandit radon
MODULO=borrador_ia.reembolso_v0 python -m pytest -q tests   # borrador: 8 failed, 7 passed
python -m pytest -q tests_ia                                  # pruebas del PR: 3 passed
python calidad/verificar.py borrador_ia.reembolso_v0          # 2/7
python -m pytest -q tests                                     # nuestra versión: 15 passed
python calidad/verificar.py rutacolca.reembolso               # 7/7
```


