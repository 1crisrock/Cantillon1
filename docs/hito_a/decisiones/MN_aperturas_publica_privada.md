# MN — Aperturas M/N pública-privada

- **Estado:** pendiente
- **Fecha:** —
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** —

## Pregunta
El contrato declara aperturas `M: [M_publica, M_privada]` y `N: [N_publica, N_privada]`, y la regla de D1a usa la apertura privada
en enseñanza y salud. El CSV 323.1 no las trae. ¿De dónde salen, o se quitan del contrato?
Origen: `sesion1_borrador.md` (Q7); `00_contexto.md` (regla de D1a).

## Opciones consideradas
- (a) Buscar otra fuente con la apertura pública/privada de M y N (a identificar).
- (b) Quitar las aperturas del contrato y usar M y N enteras, rotulando el efecto en D1a.
- (c) Mantenerlas en el contrato como `no_disponible` y dejar `IMB_trabajo` de M y N «pendiente de regla o cobertura».

## Decisión
<sin decidir>

## Fundamento / evidencia
- CSV 323.1: `m` (enseñanza) y `n` (salud) vienen enteras; solo existen los subtotales `total_sector_publico` y `total_excluido_sector_publico`.
- Contrato: las aperturas «se cargan aparte; NO se suman al total».
- Regla de D1a (`00_contexto.md`): «En enseñanza y salud se usa la apertura privada».

## Consecuencias
- Contrato: `ramas.aperturas`, `ramas.correspondencia`.
- Código / commits: C4, C5, C6 (D1a por rama).
- Tests: control `agregacion` (las aperturas no se suman).
- UI / rotulado: cobertura de la participación laboral ajustada.

## Qué NO decide
D1a en sí (sigue «propuesta») ni la disponibilidad de horas y puestos (Q4).

## Implementado en
—
