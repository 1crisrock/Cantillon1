@AGENTS.md

# Hito A — notas para Claude Code

Al empezar cualquier sesión: leé `docs/hito_a/ESTADO.md` (dónde estamos) y `docs/hito_a/README.md` (índice).
Prompts por commit: `docs/hito_a/05_prompts.md`. Prompts de arranque y ajustes: `docs/hito_a/06_arranque_claude_code.md`.

## Git (reglas de esta rama: `hito-a-cuenta-referencia`)
- Un commit por tarea. Mensaje: `Cn[.m] <resumen> (Hn, Tnn)`.
- Agregá siempre con **rutas explícitas** (`git add tests/cuenta docs/hito_a`). Nunca `git add -A` ni `git add .`.
- Antes de cada commit mostrá `git diff --cached --name-only` y verificá que solo hay archivos de la tarea.
- Nunca `git push`, `git rebase`, `git reset --hard` ni `git checkout -- <archivo>` sobre cambios que no sean una mutación tuya de prueba. Si hace falta alguno, pedilo.
- Antes de commitear: `yarn test:cuenta` en verde (salvo el `xfail` de T05, que es esperado).

## Tests de caracterización
- Un test nuevo no vale hasta que se demuestra que **puede fallar**: mutá el código (cambiá el default de un `.get`, por ejemplo), corré `yarn test:cuenta`, confirmá el rojo, restaurá con `git checkout -- <archivo>` y verificá que `git diff --stat python/ scripts/` queda vacío.
- Jamás cambies un valor esperado para que un test pase. Si el comportamiento cambia, el test se **invierte** y el commit cita el hallazgo (Hn).

## Parar y preguntar
Detenete y avisá (sin avanzar por tu cuenta) cuando: falte una respuesta de `04_preguntas_abiertas.md` que bloquee la tarea; haya que decidir algo de D1a–D6; un test falle por una razón que no entendés; o un cambio obligue a tocar archivos fuera de los permitidos por la tarea.

## Actualizar el estado
Al cerrar cada tarea actualizá `docs/hito_a/ESTADO.md` (qué se hizo, hash del commit, qué sigue) y commitealo junto con la tarea.
