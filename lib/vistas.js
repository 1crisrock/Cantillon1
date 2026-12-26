// Ids de las pestañas e idiomas, sin React: los usan el servidor y el cliente.
export const VISTA_INICIAL = 'inicio'
export const VISTAS = ['inicio', 'marxian', 'backtest', 'about', 'cantillon', 'reproduction']
// Su contenido llega escrito en el HTML.
export const VISTAS_LEGIBLES = ['inicio', 'marxian', 'about']
// Pestañas ya traducidas. Las demás siguen en inglés y lo avisan en la versión en español.
export const VISTAS_TRADUCIDAS = ['inicio', 'marxian', 'backtest', 'about']

export const IDIOMAS = ['es', 'en'] // el primero es el de la dirección sin prefijo
const raiz = (idioma) => (idioma === IDIOMAS[0] ? '/' : `/${idioma}`)
export const rutaVista = (id, idioma = IDIOMAS[0]) => (id === VISTA_INICIAL ? raiz(idioma) : `${raiz(idioma)}?view=${id}`)
