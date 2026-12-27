# docs/hito_a — Paquete de trabajo del Hito A

Cuenta de referencia 2024-T1: reconstruir la cuenta convencional del INDEC con un motor único,
conciliado y reproducible, y dejar **no disponibles** (nunca en cero, nunca estimadas en silencio)
las categorías marxistas hasta que se aprueben las decisiones D1b–D6 (Hito B).

Este paquete permite que un agente de programación (OpenCode, Claude Code, Codex, etc.) retome
el trabajo sin depender de ninguna conversación previa.

## Orden de lectura

| # | Archivo | Para qué |
|---|---|---|
| 1 | `AGENTS_bloque.md` | Reglas duras. Se pega en `AGENTS.md` de la raíz |
| 2 | `00_contexto.md` | Principios, hitos, estados de indicadores, decisiones, criterios de aceptación |
| 3 | `01_auditoria.md` | Qué hace hoy el código (hallazgos H1–H24) y qué reemplaza a qué |
| 4 | `02_plan_commits.md` | Commits C0–C11, con criterio de aceptación y prompt por commit |
| 5 | `03_tests_caracterizacion.md` | Tests T01–T15 que fijan el comportamiento actual |
| 6 | `04_preguntas_abiertas.md` | Lo que hay que resolver con datos o con Pablo antes de seguir |
| 7 | `05_prompts.md` | **Un prompt por commit (C0–C11)**, listos para pegar en el agente |
| 8 | `07_plan_feedback_pablo.md` | Cobertura punto por punto de la devolución de Pablo (objeciones, propuesta, 9 pasos, stock de capital) y secuencia |
| 9 | `08_diferencias_linea_base.md` | Qué cambió desde la auditoría y por qué; lo que no se corrigió |
| 10 | `../../test_reports/hito_a.md` | **Informe de cierre**: los 9 criterios con sus pruebas y lo que se decide en la sesión 3 |
| – | `decisiones/` | Fichas de decisión (Q y D1a–D6): índice en `decisiones/README.md`, formato en `_plantilla.md` |
| – | `contrato_cuenta_referencia_2024T1.yaml` | Borrador del contrato de datos → `spec/` |
| – | `tests_linea_base/*.py` | Tests ejecutables de la línea base → `tests/cuenta/linea_base/` |

La **especificación v0.2 completa** vive en el Google Doc "Especificación de la cuenta de referencia
2024-T1". Exportala como Markdown (Archivo → Descargar → Markdown) a
`docs/hito_a/especificacion_cuenta_2024T1.md`. Ese documento es la fuente de verdad; este paquete
lo resume y lo baja a tareas de código. Si difieren, manda la especificación.

## Instalación en el repo

Desde la raíz de `Cantillon1`:

```bash
git checkout -b hito-a-cuenta-referencia
mkdir -p docs spec tests/cuenta/linea_base
cp -r <paquete>/docs/hito_a docs/
cp docs/hito_a/contrato_cuenta_referencia_2024T1.yaml spec/cuenta_referencia_2024T1.yaml
cp docs/hito_a/tests_linea_base/*.py tests/cuenta/linea_base/
# luego pegar docs/hito_a/AGENTS_bloque.md dentro de AGENTS.md
```

## Estado al empezar

- Auditoría (paso 0): completa por lectura estática. **Nada se ejecutó contra el repo.**
- Tests de línea base: escritos, **no ejecutados**. Firmas a verificar (ver `03_tests_caracterizacion.md`).
- Contrato YAML: borrador con campos `PENDIENTE`. No es ejecutable hasta cerrar la sesión 1.

## Reparto

| Quién | Qué |
|---|---|
| Pablo | Parte económica: capa convencional, decisiones D1a–D6, valores de referencia independientes |
| Cristian | Contrato de datos, motor, tests, integración |
| Agentes | Andamiaje, parsers, tests, componentes. **No** definiciones económicas |
