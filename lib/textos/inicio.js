// Textos de Inicio. Los porcentajes no van acá: salen de lib/constants/inicio.json. «{x}» se reemplaza en la vista.
export const TEXTOS_INICIO = {
  es: {
    titulo: 'Estudiar marxismo cuantitativo con datos de la Argentina',
    bajada: 'El INDEC publica salarios, excedente y valor agregado. La teoría pregunta por el capital constante, el capital variable y la plusvalía. Esta app sirve para aprender qué separa una cosa de la otra.',
    empezar: 'Empezar el recorrido',
    irCuentas: 'Ir a las cuentas',
    comparacion: {
      titulo: 'El mismo trimestre, visto de dos maneras',
      cuando: 'Argentina, primer trimestre de 2024',
      publicado: 'Lo que publica el INDEC: cómo se reparte el valor agregado',
      partes: { asalariados: 'Asalariados', ingreso_mixto: 'Ingreso mixto, sobre todo de cuentapropistas', excedente_bruto: 'Excedente bruto' },
      resto: 'Los otros impuestos a la producción, netos de subsidios, restan {x}. Fuente: INDEC, cuenta de generación del ingreso.',
      teoria: 'Lo que pregunta la teoría: todavía no disponible',
      categorias: [
        ['Capital constante, c', 'Insumos y desgaste de las máquinas. Los insumos quedan fuera del valor agregado; el desgaste está dentro del excedente bruto.'],
        ['Capital variable, v', 'Salarios del trabajo productivo. No son todos los salarios.'],
        ['Plusvalía, s', 'Trabajo no pagado. No es lo mismo que el excedente que publica el INDEC.'],
      ],
      aviso: ['Los porcentajes de arriba no se pueden leer como v y s. Pasar de una fila a la otra exige decisiones teóricas, que se ', 'documentan una por una', ' antes de calcular.'],
    },
    recorrido: { titulo: 'Empezá de a poco', soloEspanol: '', abrir: '' },
    alcance: {
      titulo: 'Hasta dónde llega hoy',
      si: 'Podés estudiar',
      siLista: [
        'El reparto del ingreso por trimestre, desde 2016.',
        'Desempleo, informalidad y ejército de reserva, desde 2024.',
        'Los criterios que propone la teoría para pasar de un dato a una categoría.',
      ],
      no: 'Todavía no',
      noLista: [
        'La tasa de plusvalía y la tasa de ganancia de la Argentina.',
        'Resultados por industria o por empresa.',
        'Comparaciones con otros países.',
      ],
    },
    experimental: {
      titulo: 'Pestañas experimentales',
      texto: '{a} y {b} son exploratorias. La primera mezcla series observadas con otras modeladas; la segunda reagrupa flujos fiscales, que no son categorías de valor. No las uses para citar resultados.',
    },
    pie: 'Investigación con datos públicos del INDEC. No es estadística oficial ni asesoramiento. Los cálculos y los errores son de este proyecto.',
  },
  en: {
    titulo: 'Study quantitative Marxism with data from Argentina',
    bajada: 'INDEC, Argentina’s official statistics institute, publishes wages, operating surplus and value added. The theory asks about constant capital, variable capital and surplus value. This app helps you learn what separates one from the other.',
    empezar: 'Start here', // se muestra cuando el recorrido esté traducido
    irCuentas: 'Go to the accounts',
    comparacion: {
      titulo: 'The same quarter, seen in two ways',
      cuando: 'Argentina, first quarter of 2024',
      publicado: 'What INDEC publishes: how value added is distributed',
      partes: { asalariados: 'Employees', ingreso_mixto: 'Mixed income, mostly of own-account workers', excedente_bruto: 'Gross operating surplus' },
      resto: 'Other taxes on production, net of subsidies, subtract {x}. Source: INDEC, generation of income account.',
      teoria: 'What the theory asks: not available yet',
      categorias: [
        ['Constant capital, c', 'Inputs and the wear of machinery. Inputs are outside value added; wear is inside the gross operating surplus.'],
        ['Variable capital, v', 'Wages of productive labor. Not all wages.'],
        ['Surplus value, s', 'Unpaid labor. It is not the same as the operating surplus that INDEC publishes.'],
      ],
      aviso: ['The percentages above cannot be read as v and s. Moving from one row to the other takes theoretical decisions, which are ', 'documented one by one (in Spanish)', ' before anything is calculated.'],
    },
    recorrido: {
      titulo: 'A step-by-step introduction',
      soloEspanol: 'It starts from a question, a figure and an exercise, with no previous knowledge of economics needed. For now it is only in Spanish; the English version is in preparation.',
      abrir: 'Open it in Spanish',
    },
    alcance: {
      titulo: 'How far it goes today',
      si: 'You can study',
      siLista: [
        'The distribution of income by quarter, since 2016.',
        'Unemployment, informal employment and the reserve army, since 2024.',
        'The criteria the theory proposes to move from a figure to a category.',
      ],
      no: 'Not yet',
      noLista: [
        'The rate of surplus value and the rate of profit in Argentina.',
        'Results by industry or by company.',
        'Comparisons with other countries.',
      ],
    },
    experimental: {
      titulo: 'Experimental tabs',
      texto: '{a} and {b} are exploratory. The first mixes observed series with modeled ones; the second regroups fiscal flows, which are not value categories. Do not cite their results.',
    },
    pie: 'Research with public INDEC data. It is not official statistics or advice. The calculations and any errors are this project’s own.',
  },
}
