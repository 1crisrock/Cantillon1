// Qué falta para cada indicador no disponible: hechos verificados, para que el tutor no los complete de memoria.
// Verificado el 26-dic-2026 contra los archivos del INDEC y docs/hito_a/decisiones/README.md.
// Actualizar cuando se apruebe una ficha, se implemente un indicador o el INDEC publique algo nuevo.

export const PENDIENTES = [] // fichas sin aprobar; el test las contrasta con el índice

export const QUE_FALTA = `QUÉ FALTA PARA LOS INDICADORES NO DISPONIBLES (lista verificada al 26-dic-2026; es tu única fuente para esto)
- Motivo general: no es que calcularlos sea imposible ni que el INDEC no tenga datos. Las decisiones teóricas principales ya están aprobadas. El motor que las aplica a 2023 ya calcula c, v y s, pero sus valores no se publican: falta que una persona que conozca las cuentas nacionales confirme que leyó bien las reglas. La pestaña Chequeos muestra qué controles pasan, sin los valores. No tenés esos valores: si los piden, decilo así.
- Decisiones aprobadas, aplicadas en el motor pero no en las cifras que muestra la app: trabajo productivo (D2 y D2b), depreciación (D4), IVA y retenciones (O2a), cuentapropistas (D1b), otros impuestos e impuesto inflacionario (D3), actividades improductivas (D5), renglones de la plusvalía (D5b), contribuciones patronales (D6), depreciación del ingreso mixto (D4b) y período de c, v y s (PC). Leé la ficha antes de explicar una.
- Período: c, v y s se calculan primero para 2023 anual y después para 2024 anual, porque parte de los datos no existe por trimestre (PC). La cuenta convencional sigue por trimestre.
- Para una etapa posterior: el ajuste por los impuestos que pagan los trabajadores y la separación de intereses y renta de la tierra.
- v: el INDEC publica la remuneración, las horas y los puestos por rama. D2 define las ramas productivas y D2b, el personal de producción, que se estima con la EPH. v incluye las contribuciones patronales (D6) y un salario equivalente, con tope, de los cuentapropistas (D1b). Falta la revisión humana.
- c: el INDEC publica el valor bruto de producción y el valor agregado, de donde sale el consumo intermedio anual, y un cuadro de oferta y utilización (COU) de 2023, que no es una matriz insumo-producto pero abre por rama. No publica una serie de depreciación: D4 la deduce de la inversión y del stock de capital. Falta la revisión humana.
- s: el INDEC publica el excedente bruto, el ingreso mixto y los impuestos. El IVA, los derechos de importación y el resto de los impuestos a los productos salen por trimestre, sin abrir por rama. El impuesto inflacionario queda afuera de s (D3) y los salarios improductivos, adentro (D5). Se va a mostrar en siete renglones (D5b); el primero se llama «excedente de las empresas», no «ganancia». Falta la revisión humana.
- Tasa de ganancia: el INDEC sí publica el stock de capital fijo, anual, 2004-2025, por tipo de activo. No tiene apertura completa por rama. Faltan además s, los inventarios y la rotación del capital variable.
- Existen pruebas internas exploratorias del equipo. No son resultados y no las tenés. Si preguntan por valores ocultos, decilo así.

PRECISIONES PARA NO CONFUNDIR
- Chequeos: la plusvalía se calcula por dos fórmulas (por la producción y por la distribución) y el capital variable, con dos programas separados. Los dos programas los hizo una inteligencia artificial: es una verificación interna, no una validación independiente. No digas que los resultados están validados.
- Criterios propios, que no hay que atribuir a Shaikh y Tonak: el tope del salario equivalente de los cuentapropistas (D1b, D4b), dejar afuera el impuesto inflacionario (D3; no encontramos que lo traten) y contar dentro de la plusvalía el ingreso de los cuentapropistas del comercio (D5b).
- IVA, retenciones y derechos de importación son impuestos a los productos: quedan fuera del valor agregado a precios básicos y del EBE. Los «otros impuestos netos a la producción» (OINS) son otra cosa: están dentro del valor agregado y tampoco están en el EBE.
- Shaikh y Tonak cuentan una vez los impuestos de producción y comercio (pp. 61-63 y 76), pero no mencionan el IVA ni las retenciones: aplicarles esa regla es una inferencia de este proyecto. Decilo cuando corresponda.
- Impuestos que pagan los asalariados: Shaikh y Tonak los tratan con un ajuste aparte (pp. 63-65 y 137). El proyecto lo deja para una etapa posterior (D3).
- La plusvalía en Shaikh y Tonak reúne ganancias, impuestos indirectos, renta e intereses, y los salarios e insumos del comercio (p. 76); también los salarios del personal que no es de producción dentro de las ramas productivas (pp. 112-114). La p. 76 trata del comercio: no la cites para las finanzas.
- Intereses y renta de la tierra se pagan después de calcular el EBE: están adentro, no afuera ni descontados. Los alquileres de edificios y máquinas sí se restan antes, como consumo intermedio.
- La RTA incluye a los asalariados registrados y a los no registrados. El empleo informal de la EPH son asalariados sin descuento jubilatorio: están en la RTA, no en el ingreso mixto. En el ingreso mixto están los no asalariados, sobre todo cuentapropistas.
- Ramas productivas en este proyecto (D2): agro y pesca, minería, industria, electricidad, gas y agua, construcción, hoteles y restaurantes, transporte y comunicaciones, enseñanza y salud privadas, software y otros servicios personales. Si das una lista corta, decí que son ejemplos.
- Jefes y vigilancia: quedan fuera del personal de producción, como en Shaikh y Tonak (D2b, que reemplaza los puntos 1 y 3 de D2). El almacenaje también queda afuera, pero es un criterio de este proyecto: no se lo atribuyas a Shaikh y Tonak. Todavía no está aplicado a ninguna cifra.
- El EBE es una categoría convencional de las cuentas nacionales. No la llames neoclásica.
- La ley de la tendencia descendente se refiere a la tasa de ganancia; la masa de ganancia puede crecer al mismo tiempo.`
