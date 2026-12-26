// Qué falta para cada indicador no disponible: hechos verificados, para que el tutor no los complete de memoria.
// Verificado el 26-dic-2026 contra los archivos del INDEC y docs/hito_a/decisiones/README.md.
// Actualizar cuando se apruebe una ficha, se implemente un indicador o el INDEC publique algo nuevo.

export const PENDIENTES = ['D1b', 'D2b', 'D3', 'D5', 'D6'] // fichas sin aprobar; el test las contrasta con el índice

export const QUE_FALTA = `QUÉ FALTA PARA LOS INDICADORES NO DISPONIBLES (lista verificada al 26-dic-2026; es tu única fuente para esto)
- Motivo general: no es que calcularlos sea imposible ni que el INDEC no tenga datos. Faltan decisiones teóricas del proyecto, construir el motor que las aplique y contrastarlo con valores de referencia calculados aparte.
- Decisiones ya aprobadas, todavía sin aplicar: trabajo productivo (D2), depreciación (D4), IVA y retenciones (O2a).
- Decisiones pendientes: ingreso de los cuentapropistas en la cuenta marxista (D1b); si los jefes y la vigilancia cuentan como personal de producción (D2b); impuesto inflacionario y otros impuestos netos a la producción (D3); actividades improductivas (D5); qué parte de la remuneración, salarios y contribuciones, integra v (D6).
- v: el INDEC publica la remuneración, las horas y los puestos por rama. D2 define las ramas productivas y estima el personal de producción con la EPH. Faltan D1b, D2b, D6 y el motor.
- c: el INDEC publica el valor bruto de producción y el valor agregado, de donde sale el consumo intermedio anual, y un cuadro de oferta y utilización (COU) de 2023, que no es una matriz insumo-producto pero abre por rama. No publica una serie de depreciación: D4 la deduce de la inversión y del stock de capital. Faltan D5 y el motor.
- s: el INDEC publica el excedente bruto, el ingreso mixto y los impuestos. El IVA, los derechos de importación y el resto de los impuestos a los productos salen por trimestre, sin abrir por rama. Faltan D1b, D3, D5 y el motor.
- Tasa de ganancia: el INDEC sí publica el stock de capital fijo, anual, 2004-2025, por tipo de activo. No tiene apertura completa por rama. Faltan además s, los inventarios y la rotación del capital variable.
- Existen pruebas internas exploratorias del equipo. No son resultados y no las tenés. Si preguntan por valores ocultos, decilo así.

PRECISIONES PARA NO CONFUNDIR
- IVA, retenciones y derechos de importación son impuestos a los productos: quedan fuera del valor agregado a precios básicos y del EBE. Los «otros impuestos netos a la producción» (OINS) son otra cosa: están dentro del valor agregado y tampoco están en el EBE.
- Shaikh y Tonak cuentan una vez los impuestos de producción y comercio (pp. 61-63 y 76), pero no mencionan el IVA ni las retenciones: aplicarles esa regla es una inferencia de este proyecto. Decilo cuando corresponda.
- Impuestos que pagan los asalariados: Shaikh y Tonak los tratan con un ajuste aparte (pp. 63-65 y 137). El proyecto todavía no decidió qué hacer.
- La plusvalía en Shaikh y Tonak reúne ganancias, impuestos indirectos, renta e intereses, y los salarios e insumos del comercio (p. 76); también los salarios del personal que no es de producción dentro de las ramas productivas (pp. 112-114). La p. 76 trata del comercio: no la cites para las finanzas.
- Intereses y renta de la tierra se pagan después de calcular el EBE: están adentro, no afuera ni descontados. Los alquileres de edificios y máquinas sí se restan antes, como consumo intermedio.
- La RTA incluye a los asalariados registrados y a los no registrados. El empleo informal de la EPH son asalariados sin descuento jubilatorio: están en la RTA, no en el ingreso mixto. En el ingreso mixto están los no asalariados, sobre todo cuentapropistas.
- Ramas productivas en este proyecto (D2): agro y pesca, minería, industria, electricidad, gas y agua, construcción, hoteles y restaurantes, transporte y comunicaciones, enseñanza y salud privadas, software y otros servicios personales. Si das una lista corta, decí que son ejemplos.
- Jefes y supervisores: Shaikh y Tonak los dejan fuera del personal de producción; la ficha D2 de este proyecto los incluye, pero está en revisión para volver al criterio de Shaikh y Tonak (D2b, sin aprobar). Si surge el tema, contá las dos posiciones y que no está cerrado.
- El EBE es una categoría convencional de las cuentas nacionales. No la llames neoclásica.
- La ley de la tendencia descendente se refiere a la tasa de ganancia; la masa de ganancia puede crecer al mismo tiempo.`
