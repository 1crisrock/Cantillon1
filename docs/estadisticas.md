# Estadísticas de uso, sin IPs

Decisión de Cristian (26-dic-2026): se cuenta el uso de la app **sin guardar la IP** ni nada que identifique a quien entra.
El público incluye militancia y sindicatos: una lista de IPs con lo que leyó cada una puede sugerir ideas políticas.

## Qué se cuenta
| Dato | Valores posibles |
|---|---|
| Pestaña | las de `lib/vistas.js` |
| Idioma | es, en |
| Dispositivo | celular, tableta, computadora |
| Entrada | si es la primera pestaña de la visita |
| Origen | tipo de sitio, de una lista fija (google, x, whatsapp, asistentes…), `otro` o `directo` |
| Tutor | que hubo una pregunta y en qué idioma, nunca el texto |

Una visita es una carga de la app: recargar cuenta de nuevo. No se puede saber cuántas **personas** distintas entraron.
No se cuentan los robots que se identifican ni las pestañas abiertas menos de un segundo.

## Cómo funciona
`components/Medicion.jsx` avisa → `app/api/medicion` valida contra listas cerradas (`lib/medicion.js`) → Cloud Run escribe una línea →
Google Cloud la cuenta y la muestra en un panel. Los eventos vencen con el registro (30 días); los conteos duran más.

## Activarlo en Google Cloud (una sola vez)
Después de mergear, en https://shell.cloud.google.com con la cuenta de Socialfauna:

```
git clone https://github.com/1crisrock/Cantillon1.git && PROJECT=cantillon-tracker-sf bash Cantillon1/scripts/estadisticas_gcp.sh
```

También desactiva el registro de pedidos de Cloud Run, que trae la IP. Los errores de la app se siguen registrando.
**No vincular Firebase Hosting con Cloud Logging:** ese registro trae la IP real de cada visita.

El panel abre con el período que diga la consola (a veces, la última hora): elegir **7 días** arriba a la derecha. Los mismos números, sin panel:
`python3 Cantillon1/scripts/ver_estadisticas.py 7`. Correr el script de nuevo actualiza el panel, no lo duplica.

Para volver a guardar pedidos: `gcloud logging sinks update _Default --remove-exclusions=sin-ip`. Antes hay que cambiar el aviso de «Acerca de».
