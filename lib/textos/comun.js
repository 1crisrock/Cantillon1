// Textos del menú, los controles y los avisos. Las dos versiones tienen las mismas claves (tests/chat/idiomas.test.mjs).
// Términos: docs/glosario_es_en.md.
import { BAJADA, INDEPENDENCIA, NOMBRE } from '../constants/marca.js'

export const COMUN = {
  es: {
    lang: 'es-AR',
    nombre: NOMBRE,
    independencia: INDEPENDENCIA,
    descripcion: `${BAJADA}. Tablero abierto para aprender qué separa las cuentas publicadas del capital constante, el capital variable y la plusvalía. ${INDEPENDENCIA}`,
    secciones: 'Secciones',
    idioma: 'Idioma',
    vistas: {
      inicio: 'Inicio',
      marxian: 'Cuentas marxistas',
      backtest: 'Controles',
      about: 'Acerca de',
      cantillon: 'Cantillon y fiscal',
      reproduction: 'Redistribución fiscal',
    },
    experimental: 'Experimental: fuera de la cuenta de referencia validada',
    sesion: 'Sesión',
    periodo: 'Período de gobierno',
    periodos: { milei: 'Milei', fernandez: 'Massa/Fernández', macri: 'Macri', kirchner: 'Kirchner', all: 'Todo' },
    desde: { milei: 'dic. 2023', fernandez: 'dic. 2019', macri: 'dic. 2015', kirchner: 'mayo 2003', all: '2003-2026' },
    moneda: 'Moneda',
    real: 'Ajuste a valores reales',
    sinTraducir: 'Esta pestaña todavía está en inglés. La estamos traduciendo.',
  },
  en: {
    lang: 'en',
    nombre: 'Marxist Institute of Statistics and Censuses',
    independencia: 'Independent project, with no relation to INDEC or to any government agency.',
    descripcion: 'Quantitative Marxism with data from Argentina. An open dashboard for learning what separates the published accounts from constant capital, variable capital and surplus value. Independent project, with no relation to INDEC or to any government agency.',
    secciones: 'Sections',
    idioma: 'Language',
    vistas: {
      inicio: 'Home',
      marxian: 'Marxian Accounts',
      backtest: 'Checks',
      about: 'About',
      cantillon: 'Cantillon & Fiscal',
      reproduction: 'Fiscal Redistribution',
    },
    experimental: 'Experimental: outside the validated reference account',
    sesion: 'Session',
    periodo: 'Administration',
    periodos: { milei: 'Milei', fernandez: 'Massa/Fernández', macri: 'Macri', kirchner: 'Kirchner', all: 'All' },
    desde: { milei: 'Dec 2023', fernandez: 'Dec 2019', macri: 'Dec 2015', kirchner: 'May 2003', all: '2003-2026' },
    moneda: 'Currency',
    real: 'Real-terms adjustment',
    sinTraducir: 'Some labels in this tab are still in Spanish. Translation is in progress.',
  },
}
