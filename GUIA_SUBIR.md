# Cómo subir VentaProductosUPC a internet

La idea: **GitHub** guarda el código, **Render** lo ejecuta y **Gemini** es la IA que responde
(en la nube no hay Ollama).

## Paso 1: API key de Gemini (gratis, sin tarjeta)

1. Entra a https://aistudio.google.com con tu cuenta de Google.
2. Pulsa **Get API key** y luego **Create API key**. Copia el texto (empieza con `AIza`).
3. La clave es privada: no la pegues en un chat ni la subas a GitHub.

### Probarla en tu PC (opcional, recomendado)

1. En la carpeta `agente`, copia `.env.example` y renombra la copia como `.env`.
2. Dentro de `.env` cambia `PROVEEDOR=ollama` por `PROVEEDOR=gemini`,
   quita el `#` de la línea `GOOGLE_API_KEY=` y pega tu clave después del `=`.
3. Ejecuta `.\.venv\Scripts\python.exe server.py` y abre http://127.0.0.1:8000.
   Ya no hace falta abrir Ollama.

`.gitignore` impide que `agente/.env` se suba a GitHub.

## Paso 2: GitHub

1. Crea una cuenta en https://github.com.
2. Pulsa **New repository**, ponle de nombre `VentaProductosUPC` y déjalo **vacío**
   (sin README ni .gitignore). Puede ser público o privado.
3. Sube el código desde esta carpeta (cambia `TU_USUARIO`):

```powershell
git remote add origin https://github.com/TU_USUARIO/VentaProductosUPC.git
git push -u origin main
```

La primera vez se abre una ventana para iniciar sesión en GitHub.

## Paso 3: Render

1. Crea una cuenta en https://render.com usando **Sign in with GitHub**.
2. Pulsa **New** y luego **Blueprint**, y elige el repositorio `VentaProductosUPC`.
   Render lee `render.yaml` y lo configura solo.
3. Cuando pida `GOOGLE_API_KEY`, pega tu clave y pulsa **Deploy**.
4. Cuando termine (unos 5 minutos), te da un enlace como
   `https://ventaproductosupc.onrender.com`. Ese enlace funciona en cualquier PC o celular.

## Cosas que hay que saber (plan gratis)

- Si nadie entra por 15 minutos, la página "se duerme". La siguiente visita tarda
  unos 50 segundos en abrir.
- Las compras y publicaciones nuevas se borran cuando Render reinicia: vuelven los datos
  originales de los CSV.
- Para actualizar la página después de cambiar el código:

```powershell
git add -A
git commit -m "Describe el cambio"
git push
```

  Render vuelve a publicar la página solo.
