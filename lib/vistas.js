// Ids de las pestañas, sin React: los usan el servidor (app/page.js) y el cliente.
export const VISTA_INICIAL = 'inicio'
export const VISTAS = ['inicio', 'marxian', 'backtest', 'about', 'cantillon', 'reproduction']
// Su contenido llega escrito en el HTML.
export const VISTAS_LEGIBLES = ['inicio', 'marxian', 'about']
export const rutaVista = (id) => (id === VISTA_INICIAL ? '/' : `/?view=${id}`)
