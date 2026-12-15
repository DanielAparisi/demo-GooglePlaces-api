# Próximos objetivos

Estado a 15-dic-2026. Es un proyecto personal: no hay una meta comercial con fecha, así que el
orden es por lo que desbloquea más cosas. Para el contexto de cada punto, ver el
[`Readme.md`](../Readme.md) y [`mejoras-scraping.md`](mejoras-scraping.md).

## Ya hecho (resumen)

- Envío semanal de WhatsApp: 10 negocios nuevos por semana, pausas aleatorias, reintento diario y
  avisos de escritorio (`send_whatsapp.js --semanal`, temporizador en `scheduler/`).
- Seguimiento (un segundo mensaje, hasta 5 por semana) y detección de respuestas y bajas.
- IA local y gratuita con Ollama en lugar de Groq (guiones, maquetas y mensajes).
- Alta manual de leads, columna `Fuente` y descarte de duplicados por teléfono.
- Pestaña **Semana** en el panel.

## 1 · Puesta en marcha (bloquea todo lo demás)

Nada de esto es código: son pasos que solo se pueden hacer en tu máquina o con tus cuentas.

- [ ] **Instalar Ollama** y bajar el modelo: `curl -fsSL https://ollama.com/install.sh | sh` y
      `ollama pull qwen2.5:7b` (con poca RAM, `qwen2.5:3b` y `OLLAMA_MODEL` en `.env`).
- [ ] **Activar «Places API (New)»** en Google Cloud Console (y añadirla a las restricciones de la
      clave). Sin esto `script.py` falla con `PERMISSION_DENIED` y no entran leads nuevos.
- [ ] **Vincular WhatsApp** una vez desde el panel (QR).
- [ ] **Probar en seco**: `node app/whatsApp_node/send_whatsapp.js --semanal --dry-run` y leer los
      mensajes que saldrían.
- [ ] **Instalar el temporizador**: `./scheduler/instalar.sh` (y `loginctl enable-linger $USER` si
      debe correr sin sesión abierta).
- [ ] **Definir `LANDING_URL`** en `.env` y desplegar la landing, para tener enlace público de las
      maquetas.
- [ ] Revisar las maquetas y guiones ya generados con textos de plantilla (se hicieron sin IA):
      regenerarlas cuando Ollama funcione.

## 2 · Comprobar lo que no se ha podido probar

Lo siguiente está programado y con tests, pero nunca se ha visto funcionar de verdad:

- [ ] El formulario «Añadir lead» y la pestaña Semana, abiertos en el navegador (móvil incluido).
- [ ] Un envío real contra WhatsApp: que `msg.getContact()` devuelva el número real al recibir una
      respuesta (WhatsApp usa ids `@lid`) y que las bajas se registren.
- [ ] Calidad real del español de `qwen2.5` en mensajes, guiones y maquetas; si no convence,
      probar otro modelo o ajustar los prompts.
- [ ] Que las notificaciones de escritorio lleguen desde el servicio de systemd.

## 3 · Captación de leads (para llegar a 10 nuevos por semana)

- [ ] Lanzar la tanda de búsquedas de `script.py` en cuanto funcione la API (10 al día como máximo)
      y mirar `python script.py --metricas` a las 2-3 semanas para ajustar los pesos por sector.
- [ ] **Páginas Amarillas** como segunda fuente (`buscar_paginas_amarillas.py`, con `Fuente`).
- [ ] 20 minutos al día de **Milanuncios** a mano con el botón «Añadir lead».
- [ ] **BORME** (empresas nuevas) para paquetes con más presupuesto: sin teléfono, hay que cruzarlo
      con Google Places.

## 4 · Mejoras del sistema

- [ ] Mostrar las respuestas en la tabla de leads (hoy solo están en el log y en la pestaña
      Semana) y marcar el lead como «Respondió».
- [ ] Escuchar respuestas más tiempo: ahora solo se ven las que llegan mientras el envío está
      conectado (unos 3 minutos al día).
- [ ] Seguimiento por email e Instagram, además de WhatsApp.
- [ ] Tests del frontend (hoy solo se comprueba con `astro check` y `astro build`).
- [ ] Pasar de CSV a **SQLite** si hay varios miles de leads o varias personas usándolo.
- [ ] Revisar el pie de baja y las comunicaciones comerciales (LSSI/RGPD) antes de subir el volumen.

## 5 · Ideas a más largo plazo

- Producto de **listas para agencias** por suscripción (ya hay base: planes, entregas y muestra).
- Ajuste automático de los pesos del modelo de oportunidad con los resultados que se marquen.
- Más sectores con maqueta propia (hoy: reformas, taller y fisioterapia; el resto usa el tema genérico).

## Cosas a tener en cuenta

- Marcar el resultado de cada contacto en el panel (columna *Llamada*) es lo que alimenta la
  calibración. Hoy no hay ninguno marcado.
- `usage.json`, `search_state.json` y los logs de envío no van a git: se pierden si cambias de
  máquina.
