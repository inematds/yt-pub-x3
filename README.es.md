# yt-pub-x3

[![yt-pub-x3](guia/assets/banner-es.jpg)](https://inematds.github.io/yt-pub-x3/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

yt-pub-x3 es una única cola de publicación para quienes tienen varios canales. Su automatización entrega un video, una foto o un carrusel, y lo publica en YouTube y programa su publicación en las redes mediante Metricool, en los horarios de cada canal. También recorta transmisiones en vivo para crear clips para YouTube. Un panel muestra, video por video, qué se publicó, qué está en espera y qué requiere tu atención. Si falla un destino, el otro continúa. Funciona en una computadora siempre encendida y requiere a una persona técnica o una IA de programación.

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/yt-pub-x3/guia/es/**

## Pídele a tu IA que lo analice

```text
Lee el proyecto yt-pub-x3 en https://github.com/inematds/yt-pub-x3 (el README explica todo, incluida la instalación).
Después, revisa cómo publico actualmente y respóndeme en portugués sencillo:
1. ¿Qué canales y redes tengo, y dónde una falla hace que hoy se caiga más de un destino?
2. ¿Qué resolvería yt-pub-x3 para mí y qué no resolvería?
3. ¿Qué necesito tener listo (cuentas, inicios de sesión, Metricool) y cuál canal sería la mejor prueba?
No instales, no cambies ni publiques nada. Muéstrame el plan, empieza con una simulación y espera a que te diga que sí.
```

**Estado:** v0.1.0, en pruebas. Supera las pruebas con publicadores simulados, pero todavía no ha publicado en un canal real. Los canales se crean desactivados y, sin `X3_PUBLICAR=1`, todo es una simulación.

**Para quién es:** para quienes ya operan canales con automatizaciones y cuentan con alguien técnico o una IA de código. Se creó para la operación de INEMA y requiere adaptación para otra computadora. Si programas publicaciones manualmente en Metricool, probablemente no lo necesitas.

## Cuánto cuesta

La guía y el kit son gratuitos. Necesitas una computadora Linux siempre encendida y, para los textos, las portadas y los clips automáticos, una suscripción de IA. Para las redes, necesitas una cuenta en Metricool. Consulta los precios en los sitios oficiales. De forma predeterminada, la IA no cobra por uso.

- **🧠 IA:** Escribe títulos y descripciones, diseña portadas y elige los fragmentos de las transmisiones en vivo. De forma predeterminada usa la suscripción de Codex y consume el límite de tu plan.
- **⚙️ Programa, sin IA:** La cola, los horarios, el panel, los avisos, el recorte del video y la transcripción funcionan en tu computadora, sin consumir el límite de la IA.
- **🔌 Servicio externo:** YouTube: tiene una cuota diaria de uso. Metricool: consulta el plan en el sitio oficial. GitHub: aloja los archivos multimedia de las redes. La API de IA de pago viene desactivada.

## Qué incluye el kit

Este kit te ayuda a publicar en varios canales desde una sola cola, con cada destino separado: si YouTube falla, las redes siguen, y ves en el panel lo que necesita atención. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Cola de publicación](hub.py)**: publica un elemento por horario en cada destino del canal; empieza en simulación, sin publicar nada.
- **[Entrada de contenido](lib/entrada.py)**: revisa el video, la foto o el carrusel, rechaza archivos repetidos o inválidos y pone lo que pasó en la cola del canal.
- **[Panel en el navegador](dashboard/server.py)**: muestra lo que salió, lo que espera y lo que dio error; también cambia horarios y activa o desactiva cada destino.
- **[Recorte de transmisiones en vivo](lib/cortes.py)**: separa la transmisión en vivo por tema con ayuda de IA, recorta los clips y los pone en la cola del canal.
- **[Textos y portadas con IA](lib/ia.py)**: le pide a Codex, la IA de OpenAI, los textos que faltan y la portada del video horizontal; usa programas aparte.
- **[Alerta de pocas visualizaciones](lib/vigia.py)**: revisa las visualizaciones de cada publicación y avisa cuando quedan bajas; viene desactivada en todos los canales.
- **[Inicio de sesión de YouTube](lib/login.py)**: prueba el acceso de cada canal activo cada 6 horas, avisa si venció y permite autorizar de nuevo desde el panel.

**Lo que viene incluido**

- **[Ficha de canal](canais/_exemplo.yaml)**: sirve de plantilla para cada canal: horarios, redes, recortes y portadas; el canal nace desactivado.
- **[Comandos de terminal](yt-pub-x3)**: ponen contenido en la cola, muestran el estado de los canales y traen canales y clips de un sistema antiguo compatible.
- **[Avisos en Telegram](avisos.py)**: envía el enlace de cada video publicado a quienes están registrados en el canal; necesita un bot tuyo.
- **[Plantillas de servicio](systemd/)**: muestran cómo dejar la cola, el panel y los avisos funcionando solos en Linux; las rutas requieren ajuste.
- **[Pruebas automáticas](tests/test_x3.py)**: revisan las reglas de la cola, de las fallas y del panel con publicadores falsos, sin publicar nada.

---

## Instalación técnica

Requiere Linux, Python 3 con `PyYAML` y `cryptography`, `ffmpeg`/`ffprobe` y `gh` para alojar medios de Metricool.

```bash
git clone https://github.com/inematds/yt-pub-x3 && cd yt-pub-x3
pip install -r requirements.txt
python3 -m unittest tests/test_x3.py
cp canais/_exemplo.yaml canais/meucanal.yaml   # ajuste os dados do canal
python3 hub.py --once                          # simulação
python3 dashboard/server.py 8090               # http://127.0.0.1:8090
```

`config_dir` guarda el inicio de sesión de YouTube: `.env` con `CLIENT_ID`, `CLIENT_SECRET` y `API_KEY`, `credentials.enc` y `.encryption_key`. Para crearlo: `GWS_CONFIG_DIR=<config_dir> scripts/yt-auth`. `importar-canais` solo sirve para quienes ya tienen instancias `yt-pub-livesN`.

**Conector de Metricool.** El publicador es un programa externo, indicado por `X3_METRICOOL_VIDEO` (valor predeterminado: `~/projetos/metricool-inematds/publicar.sh`). Recibe `<video> <legenda.txt> <repo-público>` y las variables `MARCA` y `REDES`. Resultados: `0` programado (imprime `Metricool: <url>`), `2` formato rechazado, otro valor = volver a intentar. Debe ser idempotente. El medio queda público en el repo de `X3_METRICOOL_REPO`, para que Metricool pueda descargarlo: usa un repo propio y tenlo en cuenta para contenido inédito. Las fotos y los carruseles usan `scripts/metricool-imagens.sh`, que espera la misma estructura en `X3_METRICOOL_DIR`.

**Recortes.** `scripts/yt-clip` usa `yt-dlp`, `ffmpeg`, el motor de `scripts/ia.yaml` y `prompt_cortes.txt` en `config_dir`. Usa `fila-vaga` solo si existe. Para asegurar un espacio para los cortes, reserva un horario en la ficha del canal (`clipes.so_cortes`): en él solo se publican cortes de directos en 16:9; si no hay ningún corte en la cola, no se publica nada.

**Las portadas y los textos con IA** usan el `yt-pubx` local (`scripts/ia_ytpubx.py`). Si no está disponible, indica los textos en `post.json` y coloca `capa.jpg` en la carpeta. Las notificaciones usan `avisa-v3.sh` en la computadora de INEMA; en otra, aparecen en el registro y el panel.

**Servicios** de ejemplo en `systemd/`. No activan la publicación real. Para llevar clips de instancias antiguas a otro canal: `./yt-pub-x3 migrar-clipes lives3 --para lives23 --clipes-pendentes --clipes-erro --imports-erro` muestra la vista previa, y `--aplicar` los pone en la cola.

## Dónde configurar

Cada canal tiene una ficha: `canais/<canal>.yaml`. El modelo comentado es `canais/_exemplo.yaml`. La ficha se vuelve a leer en cada ciclo: no hace falta reiniciar nada.

| Qué | Campo | ¿Se cambia en el panel? |
|---|---|---|
| Activar el canal | `ativo` | no |
| Horarios de YouTube, de los clips y de las redes | `youtube.horarios`, `clipes.horarios`, `rs.horarios` | sí |
| Activar o desactivar YouTube o las redes | guardado en la base de datos | sí |
| Redes que reciben y la cuenta de cada una | `rs.redes`, `rs.marca`, `rs.blog_id` | no |
| Horario reservado para corte de directo | `clipes.so_cortes` | no |
| Cortar los directos en este canal, cuántos por día | `cortes.ligado`, `cortes.max_por_dia` | solo los horarios |
| Canal de donde vienen los directos | `origem_id` | no |
| Carpeta de los directos descargados | `lives_dir` | no |
| Título, descripción y miniatura de los directos | `enriquecer` | no |
| Cambio de las miniaturas de los clips | `capas_clipes` | no |
| Inicio de sesión de YouTube | `config_dir` | sí, en Autenticar |

**Dónde está cada cosa.** Las rutas se pueden cambiar mediante variables de entorno:

| Qué | Ruta predeterminada | Variable |
|---|---|---|
| Cola, estado e historial | `data/x3.db` | `X3_DB` |
| Videos que entraron en la cola | `data/acervo/` | `X3_ACERVO` |
| Carpeta de entrada | `entrada/<canal>/` | `X3_ENTRADA` |
| Archivos rechazados, con el motivo | `data/recusados/` | `X3_RECUSADOS` |
| Fichas de los canales | `canais/` | `X3_CANAIS` |
| Inicio de sesión de YouTube de cada canal | `~/.config/yt-pub-x3/youtube/<canal>/` | `X3_LOGIN_DIR` |

La cola es una base de datos: consúltela y modifíquela desde el panel o con los comandos, no directamente en el archivo. Un video ya publicado puede pasar a otro disco, con un acceso directo (enlace simbólico) en su lugar.

**Cortes hechos fuera.** La [Máquina de Cortes](https://github.com/inematds/x4v-maquina-de-cortes/blob/main/README.es.md) corta el directo, muestra los cortes en un panel y los entrega a esta cola. Comandos que usa: `enviar-arquivo --corte`, `passar-cortes <canal>` (`--voltar` deshace), `registrar-live` y `situacao-cortes <canal>` (solo lectura: lo que salió y lo que está en la cola).

## El proceso, de principio a fin

| # | Paso | Comando | Quién lo hace |
|---|---|---|---|
| 1 | Generar los canales a partir de los sistemas actuales, todos desactivados | `./yt-pub-x3 importar-canais` | ⚙️ script |
| 2 | Importar el historial de transmisiones en vivo de quienes hacen recortes | `./yt-pub-x3 importar-lives lives1` | ⚙️ script |
| 3 | Elegir el canal piloto y poner `ativo: true` en el YAML | editar `canais/livesN.yaml` | 🧠 sesión con Nei |
| 4 | Iniciar el hub y el panel | `python3 hub.py` · `python3 dashboard/server.py 8090 --rede` · `python3 avisos.py` | ⚙️ servicio |
| 5 | Entregar contenido | carpeta en `entrada/<canal>/` o `./yt-pub-x3 enviar <pasta> --canal livesN` | ⚙️ productor |
| 6 | Validar: formato, repetición y textos | automático; `contexto` usa Codex | ⚙️ hub · 🤖 Codex |
| 7 | Recortar transmisiones en vivo para crear clips, en los canales con recortes activados | automático | ⚙️ hub · 🤖 IA de `scripts/ia.yaml` |
| 8 | Publicar 1 elemento por horario, por separado para cada destino | automático | ⚙️ hub |
| 9 | Aplicar la portada cuando esté permitido (generador y reserva definidos en `INEMA_IMAGEM_MOTOR` e `INEMA_IMAGEM_RESERVA`) | automático | ⚙️ hub · 🤖 generador elegido |
| 10 | Revisar, pausar, omitir o volver a enviar | `http://127.0.0.1:8090` (rede: `http://<ip>:8090`, com senha) | 🧠 Nei |

## Qué colocar en la carpeta

```
entrada/lives4/2026-11-18-enxame/
  video.mp4      ou foto.jpg, ou 01.jpg, 02.jpg...
  post.json
  capa.jpg       opcional, vídeo normal
  legenda.srt    opcional, vídeo
  pronto         arquivo vazio, criado por último
```

```json
{
  "tipo": "video",
  "titulo": "Título no YouTube",
  "descricao": "Descrição no YouTube",
  "texto_rs": "Texto das redes",
  "tags": ["ia"],
  "quando": "fila"
}
```

`tipo`: `video`, `foto` o `carrossel`. `quando`: `fila` (predeterminado) o `AAAA-MM-DD HH:MM`; `agora` está desactivado y pasa a `fila` (sale en el próximo horario del canal). Si faltan los textos, indica `contexto` y Codex los redactará. Las fotos y los carruseles van solo a las redes y no consumen un horario de YouTube.

## Qué ocurre cuando algo falla

| Situación | Resultado |
|---|---|
| Se pierde el inicio de sesión de YouTube | YouTube del canal se pausa durante 1 h; el video permanece en la cola; las redes continúan |
| Límite o cuota de YouTube | Igual, con una pausa de 6 h |
| Falla temporal de una red | Hasta 3 intentos; después, error |
| Interrupción durante la carga | Pasa a **Revisar**; nunca se vuelve a enviar automáticamente |
| Video 16:9 (salvo si se libera con `--redes-16x9` o `liberar-16x9`, con menos de 3 min), o vertical de más de 3 min | Las redes quedan como **Omitido** |
| Archivo repetido o carpeta no válida | **Rechazado**, con el motivo, en `data/recusados/` |
| No se creó la portada | El video se publica sin portada y el panel la marca como pendiente; con `capas_clipes` activado en el canal, x3 lo intenta de nuevo cada madrugada |

## Pruebas

```bash
python3 -m unittest tests/test_x3.py
```

## Seguridad

Un solo proceso en el puerto 8090 (también el retorno del login de Google): en el propio servidor (`localhost`) entra sin contraseña; no tiene una contraseña predeterminada ni una ruta para ejecutar comandos, y las acciones requieren un encabezado propio. El acceso por la red local: `dashboard/server.py 8090 --rede` (servicio `yt-pub-x3-painel-rede`) exige el usuario `x3`, una `X3_PAINEL_SENHA` de al menos 16 caracteres y `X3_PAINEL_REDES` solo con redes privadas. La conexión es HTTP sin cifrar: úsala solo en una red de confianza. Los inicios de sesión, `canais/*.yaml`, `data/` y `entrada/` quedan fuera de git.

Conectores: Metricool para video e imágenes. Blotato y Upload-Post todavía no tienen un conector activo.
