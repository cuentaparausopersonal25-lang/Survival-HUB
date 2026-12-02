# SURVIVAL HUB — MEGA EXTREMA

Planificador web instalable para organizar mundos de Minecraft por días reales.

## Funciones incluidas
- Guía de progresión desde el primer día hasta el End y el endgame.
- Herramientas: conversor de coordenadas Nether, calculadora de stacks, distancia entre puntos y tiempo de días Minecraft.
- Panel de estadísticas y logros desbloqueables por objetivos completados.
- Navegación ampliada y diseño responsive para las nuevas secciones.
- Crear mundos en modo Survival, Técnico o Hardcore.
- Planificación extendida de 2007 días por mundo (2000 días adicionales), con misiones por modo y etapas de progreso.
- Navegación por bloques de 14 días, salto directo a cualquier día y objetivos personalizados hasta el día 2007.
- Los mundos anteriores reciben automáticamente los días que les faltan al abrirlos.
- Fecha real de inicio: calcula automáticamente qué día del plan corresponde hoy.
- Objetivos iniciales por modo, con casillas de progreso.
- Crear objetivos personalizados en el día que quieras.
- Consejos de supervivencia.
- Interfaz responsive para PC y celulares.
- PWA: instalable como aplicación desde navegadores compatibles y con caché básica para abrir la interfaz sin conexión.
- Enlace a la web oficial de Minecraft.

## Ejecutar en Windows
1. Instalá Python 3.11+.
2. Abrí CMD en esta carpeta.
3. Ejecutá:
   `py -m venv venv`
   `venv\Scripts\activate`
   `pip install -r requirements.txt`
   `python app.py`
4. Entrá a http://127.0.0.1:5000

## Publicar en Render
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app`
- Environment variable: `SECRET_KEY` (Render puede generarla con render.yaml).

La aplicación funciona sin disco persistente usando `survival_hub.db` en el filesystem local. Si queda configurada una ruta de disco inexistente, intenta volver automáticamente al archivo local. **En Render sin disco persistente los datos pueden perderse al reiniciar o desplegar.** Para conservarlos, necesitás un disco persistente o una base PostgreSQL.

## Instalar como app
- Publicá la web con HTTPS.
- Android: abrí la URL en Chrome → menú ⋮ → “Instalar aplicación” o “Agregar a pantalla principal”.
- Windows: abrí la URL en Chrome o Edge → icono de instalar en la barra de direcciones o menú → “Instalar”.
- La PWA es una app instalable desde el navegador; no es todavía una APK de Play Store ni una app nativa de Microsoft Store.

## Minecraft
El botón “Abrir Minecraft” lleva a la web oficial. Una web externa no puede garantizar abrir el juego instalado en todos los equipos; el comportamiento depende del sistema y de los enlaces admitidos por cada dispositivo.
