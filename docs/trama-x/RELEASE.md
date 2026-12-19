# Publicación de Trama X

El paquete revisado está en docs/trama-x/Proyecto.zip. La compilación Astro preserva rutas anteriores, imágenes sociales, el mapa del sitio y la página de error. El script aplica las 14 páginas de Trama X sobre las mismas rutas, con enlaces absolutos al dominio de producción para los metadatos.

Usar Node 24.21.0, Python 3 y Chrome. Desde la raíz de esta rama se reproduce el directorio dist con estos comandos.

```sh
npm ci
npm run build
python3 scripts/trama.py
python3 -m http.server 48731 --bind 127.0.0.1 --directory dist
```

En otra terminal se valida con `node scripts/verify-trama.cjs http://127.0.0.1:48731`. Repetir con el origen público tras publicar. La versión publicada se identifica en la issue #147.

La publicación directa en Cloudflare Pages es independiente del build automático de main. Para futuros despliegues desde Git hay que incorporar este paso a la compilación de la rama productiva. El despliegue de referencia anterior es dc733c11 de eb51d20.
