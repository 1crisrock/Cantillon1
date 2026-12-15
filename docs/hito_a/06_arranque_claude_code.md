# 06 — Arranque en Claude Code

## Cómo iniciar
Desde la raíz del repo, en la rama `hito-a-cuenta-referencia`:
```bash
git status --short          # debe estar limpio
claude
```
Empezá cada sesión en **modo planificación**: que muestre el plan, lo revisás, y recién después pasa a editar.
Una sesión por bloque de trabajo; al terminar, `ESTADO.md` carga la continuidad.

Permisos recomendados (configurables dentro de Claude Code; verificá el comando exacto con `/help`):
permitir `yarn test:cuenta`, `git status`, `git diff`, `git log`, `git add <rutas>` y `git commit`; **denegar** `git push`.
No uses la aceptación automática de ediciones en C5, C6 y C10.

---

## Sesión A — Completar la línea base (C1c, T13, .gitignore, C1b)

> Leé CLAUDE.md, AGENTS.md y docs/hito_a/ESTADO.md. Después docs/hito_a/03_tests_caracterizacion.md. Trabajá en modo planificación: mostrame el plan completo de esta sesión antes de editar nada. Tareas, en este orden, **un commit por tarea**, sin tocar nada de python/, scripts/audit_2024q1.py, app/ ni components/ salvo las mutaciones temporales de verificación (que restaurás con `git checkout -- <archivo>`, confirmando que `git diff --stat python/ scripts/` queda vacío):
>
> **1. C1c.** En tests/cuenta/linea_base/test_marxian_cgi.py agregá T02b y T02c para `decompose_cgi_imo_quarterly`. T02b: un trimestre con solo RTA y VAB_pb; afirmá el comportamiento actual y reportame exactamente qué devuelve (se espera s = 0 y c = VAB − RTA). T02c: un trimestre completo (RTA, IMB, EBE, VAB_pb) con α = 0,5 que fije los valores actuales de v, s y c. Verificá por mutación: cambiá `0.0` por `1.0` en cada una de las cuatro líneas `.get(...)` del bloque trimestral (~177–180), una por vez; cada mutación debe poner al menos un test en rojo. Si alguna no lo hace, ampliá los tests hasta que sí. Commit: `C1c: T02b/T02c cubren decompose_cgi_imo_quarterly (H1)`.
>
> **2. T13 más estricto.** En test_reproduction_metrics_t11_t13.py agregá, al final de T13, un assert de que el texto de la excepción simulada no aparece en `json.dumps(out, default=str)`. Usá el mensaje que realmente lanza el monkeypatch. Si el assert falla con el código actual, **parar y avisarme**. Commit: `C1: T13 verifica que el error no deja rastro en el payload (H10)`.
>
> **3. .gitignore.** Verificá con `git ls-files | grep -E "__pycache__|\.pyc$"` que no hay cachés versionados. Si no están ignorados, agregá `__pycache__/` y `.pytest_cache/` a .gitignore (y sacalos del índice con `git rm -r --cached` si estaban versionados). Commit: `chore: ignorar cachés de Python`.
>
> **4. C1b (golden de T14).** Creá scripts/generar_golden.py (solo desarrollo) que ejecute `python -m python.serve --app c --period milei --mode nominal` y `--app b --period milei --mode nominal --source fiscal`, parcheando `indec_ingester.fetch_all_series` con un fixture fijo para que no haya red, y guarde cada salida en tests/cuenta/linea_base/golden/ sin las claves volátiles (timestamps, generated_at, rutas). Escribí test_t14_golden.py que compare la salida actual contra cada golden, y verificalo por mutación (alterá una constante del cálculo y confirmá el rojo). Reportá qué claves volátiles encontraste. Commit: `C1b: golden de T14`.
>
> Al final: actualizá docs/hito_a/ESTADO.md (qué se hizo, hashes, qué sigue) y commitealo. **No empieces C2.** Mostrame `git log --oneline -8` y el resultado de `yarn test:cuenta`.

---

## Sesión B — C2 (estabilización)

Usar el prompt de C2 de `05_prompts.md` **con estos dos ajustes**:

1. En **C2.2**, reemplazar el primer párrafo por:
> En python/marxian_metrics.py el patrón `.get(x, 0.0)` aparece en **dos funciones**: `decompose_cgi_imo` (~líneas 139–143) y `decompose_cgi_imo_quarterly` (~líneas 175–180). Corregí todas las ocurrencias, listame cada una con su número de línea, y confirmá que T02, T02b y T02c se **invierten de forma explícita** (no que se borran). Si falta una variable, lanzá un error explícito y tipado (por ejemplo `MissingDataError`, con la variable y el trimestre). **Antes de editar, mostrame quién llama a cada función y cómo maneja excepciones**; quien llama debe capturar el error y devolver el payload con valores en `None` y el motivo en `warnings`, sin romper la respuesta HTTP.

2. Agregar al final:
> Hacé los `git add` con rutas explícitas y mostrame `git diff --cached --name-only` antes de cada commit. No hagas push.

Prompt completo de la sesión: pegar `05_prompts.md` → C2 con los dos ajustes, precedido por
> Leé CLAUDE.md, AGENTS.md y docs/hito_a/ESTADO.md. Trabajá en modo planificación y mostrame el plan antes de editar.

Al cerrar: actualizar `ESTADO.md` y commitear.
