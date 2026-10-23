# Bloque para AGENTS.md

Pegar al final de `AGENTS.md`. Además, **reemplazar** en la sección de testing la frase que dice que
no hay scripts de test ni lint: a partir del Hito A existe `yarn test:cuenta` (pytest).

---

## Hito A — cuenta de referencia 2024-T1 (reglas obligatorias)

Antes de tocar código, leé `docs/hito_a/README.md` y los archivos que enumera.

### Reglas económicas (no negociables)
1. Ninguna fórmula económica fuera de `spec/cuenta_referencia_2024T1.yaml` y del motor `python/cuenta/`.
2. Un indicador no disponible devuelve `None` con estado `no_disponible`. **Nunca 0**, nunca un valor estimado.
3. Prohibido en datos económicos: `.get(x, 0)`, `except Exception: pass`, fallbacks silenciosos,
   proporciones fijas (p. ej. 60/40) y defaults que clasifiquen en silencio (p. ej. «todo lo desconocido va al Dept III»).
4. `c` jamás se calcula como `VAB − v − s` ni a partir de la distribución del VAB.
5. No mezclar magnitudes anualizadas con trimestrales, unidades, versiones o ramas superpuestas.
6. Las decisiones D1a–D6 las toman Pablo y Cristian. **No se implementan ni se "completan" por iniciativa del agente.**
7. Si falta una regla, un dato o una versión de fuente: **parar y avisar**. No inventar.

### Reglas de proceso
8. Un commit por tarea (C0–C11 en `docs/hito_a/02_plan_commits.md`). No mezclar tareas.
9. Correr `yarn test:cuenta` antes de cada commit. No hacer commit con tests en rojo.
10. No modificar `tests/cuenta/referencia/` (valores de referencia independientes). No ajustar un valor esperado
    para que un test pase: si un test falla, se corrige el código o se documenta la decisión que lo invierte.
11. Cada test de `tests/cuenta/linea_base/` que se invierta debe citar en el mensaje de commit el hallazgo (Hn) y la decisión que lo justifica.
12. Calcular solo en Python. No duplicar lógica en `lib/` ni en `route.js`.
13. Todo `data-testid` nuevo se registra en `lib/constants/testIds/`.
14. Las fuentes de la cuenta viven en `data/congelado/` con SHA-256; el motor no descarga nada.

### Qué puede delegarse y qué no
- Delegable (con revisión): parsers de fuentes, esquema/validador del contrato, estructura de tests, CI, componentes de UI.
- Revisión manual obligatoria: `python/cuenta/operaciones.py`, el contrato YAML, tests de nivel 3 y negativos,
  cualquier diff en `marxian_metrics.py` y `reproduction_metrics.py`.
- No delegable: qué variable alimenta a cuál, valores de referencia, tolerancias.
