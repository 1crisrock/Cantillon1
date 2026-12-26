# D2 — Trabajo productivo e improductivo

- **Estado:** aprobada; puntos 1 y 3 reemplazados por [D2b](D2b_jefes_vigilancia_almacenaje.md) (2026-12-26)
- **Fecha:** 2026-12-23
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Pablo (2026-12-23, medio sin registrar) · Cristian (2026-12-23)

## Pregunta
¿Qué remuneraciones forman el capital variable? Origen: `00_contexto.md` (D2); IMD-14 en Linear.
Ficha completa (documento interno): https://claude.ai/artifact/5Jod6TYVFbnV6f6Hm5NtrU

## Opciones consideradas
Base: Shaikh y Tonak (ficha ST). Las alternativas se discutieron punto por punto: separar o no al personal de producción, enseñanza y salud
públicas, jefes, software, otros servicios empresariales y restaurantes.

## Decisión
Un trabajo es productivo si **lo emplea el capital** y **es trabajo de producción** (S&T, p. 30). Primero se clasifica la rama; después se
separa, dentro de cada rama productiva, al personal de producción del resto (pp. 108-109).

1. **Personal de producción:** se estima con la EPH. Es quien **no** tiene los códigos 00 a 07, 10, 11, 20 ni 30 a 33 del clasificador CNO-2001
   (dirección; gestión administrativa, jurídica o contable; comercialización).
2. **Enseñanza y salud públicas:** afuera, con sensibilidad a la vista.
3. **Jefes:** cuentan como personal de producción. **Se aparta de S&T.**
4. **Software:** incluido. **Se aparta de S&T.**
5. **Otros servicios empresariales:** afuera mientras no se puedan separar.
6. **Restaurantes:** productivos.

### Tabla por rama

| Letra | Rama | Criterio | Apoyo (S&T) o motivo |
|---|---|---|---|
| A, B | Agro y pesca | Productiva | Pp. 72 y 108 |
| C | Minas y canteras | Productiva | Pp. 72 y 108 |
| D | Industria manufacturera | Productiva | Pp. 72 y 108 |
| E | Electricidad, gas y agua | Productiva, también si es estatal | P. 40 |
| F | Construcción | Productiva | Pp. 72 y 108 |
| G | Comercio y reparaciones | Improductiva; la reparación de efectos personales es productiva | P. 72. En el COU, vehículos (502) mezcla venta y reparación: queda en comercio |
| H | Hoteles y restaurantes | Productiva | P. 40 |
| I | Transporte y comunicaciones | Productiva | P. 51 |
| J | Intermediación financiera | Improductiva | Pp. 27 y 72 |
| K | Alquileres de inmuebles y equipos | Improductiva (comercio) | Pp. 40 y 72 |
| K | Software | Productiva | Crear un programa es producción. Se aparta de S&T |
| K | Otros servicios empresariales | Improductiva mientras no se pueda separar | Pp. 109 y 146 |
| L | Administración pública | Improductiva | Pp. 27 y 60 |
| M, N | Enseñanza y salud privadas | Productiva | P. 72 y tabla E.1 (p. 284) |
| M, N | Enseñanza y salud públicas | Improductiva para el capital, con sensibilidad | No las emplea el capital (p. 30) |
| O | Otros servicios comunitarios y personales | Productiva | P. 72 y tabla E.1 (p. 284) |
| P | Servicio doméstico | Improductiva para el capital | P. 71 |

## Fundamento / evidencia
- Improductivo no significa inútil ni no explotado (S&T, p. 31).
- S&T usan un dato de trabajadores de producción sin personal a cargo (p. 108, nota 6); la EPH permite aproximarlo porque clasifica la tarea.
- Límites de la EPH: es urbana (no representa el trabajo rural), pesca tiene muy pocos casos y los ingresos son declarados y netos. Se aplica
  la proporción, no el monto.
- La medición exploratoria de 2023 y la sensibilidad a cada criterio están en el documento interno. **No se copian acá: no son un resultado
  publicable y este repositorio es público.**

## Consecuencias
- Contrato: `decisiones.D2` sigue `pendiente` hasta que se cargue la tabla; requiere revisión manual (AGENTS.md).
- Código / commits: Hito B. **No entra en C6** ni bloquea el Hito A.
- Tests: a definir al implementar.
- UI / rotulado: sin cambios. v y s/v siguen `no_disponible` hasta que el motor aplique la ficha y se contraste con la planilla de referencia.

## Qué NO decide
- El ingreso de los cuentapropistas en la cuenta marxista (D1b).
- Qué parte de la remuneración integra v: salarios y contribuciones (D6).
- El tratamiento de las actividades improductivas (D5).

## Implementado en
—
