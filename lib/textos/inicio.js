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
      teoria: 'Lo que pregunta la teoría: no disponible por trimestre',
      categorias: [
        ['Capital constante, c', 'Insumos y desgaste de las máquinas. Los insumos quedan fuera del valor agregado; el desgaste está dentro del excedente bruto.'],
        ['Capital variable, v', 'Salarios del trabajo productivo. No son todos los salarios.'],
        ['Plusvalía, s', 'Trabajo no pagado. No es lo mismo que el excedente que publica el INDEC.'],
      ],
      aviso: ['Los porcentajes de arriba no se pueden leer como v y s. Pasar de una fila a la otra exige decisiones teóricas, que se ', 'documentan una por una', ' antes de calcular.'],
    },
    recorrido: 'Empezá de a poco',
    alcance: {
      titulo: 'Hasta dónde llega hoy',
      si: 'Podés estudiar',
      siLista: [
        'El reparto del ingreso por trimestre, desde 2016.',
        'Desempleo, informalidad y ejército de reserva, desde 2024.',
        'Una primera estimación experimental de c, v, s y la tasa de plusvalía, para 2023. Elegimos ese año porque es el más reciente con todos los datos que usamos: algunos, como lo que cada rama les compra a las demás, el INDEC los publica por año y más tarde.',
        'La misma cuenta con otros métodos: la tasa de plusvalía de 2023 calculada según Shaikh y Tonak, Maito e Iñigo Carrera (este último, solo para la industria). Los datos son los mismos, pero cada método cuenta distinto los salarios en el capital variable y responde otra pregunta. Sirve para ver cuánto depende el resultado de la teoría. Son cálculos nuestros, no cifras de esos autores.',
        'Los criterios que propone la teoría para pasar de un dato a una categoría.',
      ],
      no: 'Todavía no',
      noLista: [
        'La tasa de ganancia de la Argentina, ni la plusvalía por trimestre.',
        'La tasa de ganancia por industria, ni resultados por empresa.',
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
    empezar: 'Start here',
    irCuentas: 'Go to the accounts',
    comparacion: {
      titulo: 'The same quarter, seen in two ways',
      cuando: 'Argentina, first quarter of 2024',
      publicado: 'What INDEC publishes: how value added is distributed',
      partes: { asalariados: 'Employees', ingreso_mixto: 'Mixed income, mostly of own-account workers', excedente_bruto: 'Gross operating surplus' },
      resto: 'Other taxes on production, net of subsidies, subtract {x}. Source: INDEC, generation of income account.',
      teoria: 'What the theory asks: not available by quarter',
      categorias: [
        ['Constant capital, c', 'Inputs and the wear of machinery. Inputs are outside value added; wear is inside the gross operating surplus.'],
        ['Variable capital, v', 'Wages of productive labor. Not all wages.'],
        ['Surplus value, s', 'Unpaid labor. It is not the same as the operating surplus that INDEC publishes.'],
      ],
      aviso: ['The percentages above cannot be read as v and s. Moving from one row to the other takes theoretical decisions, which are ', 'documented one by one (in Spanish)', ' before anything is calculated.'],
    },
    recorrido: 'Start small',
    alcance: {
      titulo: 'How far it goes today',
      si: 'You can study',
      siLista: [
        'The distribution of income by quarter, since 2016.',
        'Unemployment, informal employment and the reserve army, since 2024.',
        'A first, experimental estimate of c, v, s and the rate of surplus value, for 2023. We chose that year because it is the most recent one with all the data we use: INDEC publishes some of them, such as what each industry buys from the others, by year and with a delay.',
        'The same account with other methods: the 2023 rate of surplus value following Shaikh and Tonak, Maito and Iñigo Carrera (the last one, only for manufacturing). The data are the same, but each method counts wages in variable capital differently and answers another question. It shows how much the result depends on the theory. These are our calculations, not figures by those authors.',
        'The criteria the theory proposes to move from a figure to a category.',
      ],
      no: 'Not yet',
      noLista: [
        'The rate of profit in Argentina, or surplus value by quarter.',
        'The rate of profit by industry, or results by company.',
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
