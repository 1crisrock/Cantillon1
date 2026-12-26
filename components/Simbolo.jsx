// Símbolo de la marca sin letras, para tamaños chicos (menos de 60 px). La versión con c, v y s está en public/marca/.
// Rojo de marca: solo para el logo. En gráficos y números el rojo significa «baja».
export default function Simbolo(props) {
  return (
    <svg viewBox="0 0 100 100" aria-hidden="true" {...props}>
      <path fill="currentColor" d="M13 4h10v92H13z" />
      <path fill="#E0201B" d="M27 13L89 3.08L74.75 24.36L27 32ZM27 35.5L72.12 28.28L65 38.92L72.12 47.28L27 54.5ZM27 58L74.75 50.36L89 67.08L27 77Z" />
    </svg>
  )
}
