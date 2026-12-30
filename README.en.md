# yt-pub-x3

[![yt-pub-x3](guia/assets/banner-en.jpg)](https://inematds.github.io/yt-pub-x3/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

yt-pub-x3 is a single publishing queue for people with multiple channels. Your automation delivers a video, photo, or carousel, and it publishes to YouTube and schedules posts on social networks through Metricool, at each channel’s scheduled times. It also cuts livestreams into YouTube clips. A dashboard shows, video by video, what has been published, what is waiting, and what needs your attention. If one destination fails, the other keeps going. It runs on a computer that stays on and requires a technical person or a coding AI.

## 📖 User guide

Complete guide: **https://inematds.github.io/yt-pub-x3/guia/en/**

## Ask your AI to analyze it

```text
Read the yt-pub-x3 project at https://github.com/inematds/yt-pub-x3 (the README explains everything, including installation).
Then look at how I publish content today and answer in plain English:
1. Which channels and social networks do I have, and where would a failure today take down more than one destination?
2. What would yt-pub-x3 solve for me, and what would it not solve?
3. What do I need to have ready (accounts, logins, Metricool), and which channel would be the best test?
Do not install, change, or publish anything. Show me the plan, start with a simulation, and wait for me to say yes.
```

**Status:** v0.1.0, in testing. It passes tests with fake publishers, but has not published to a real channel yet. Channels start disabled, and without `X3_PUBLICAR=1`, everything is simulated.

**Who it’s for:** people who already operate channels with automations and have a technical person or coding AI. It was built for INEMA’s operations and needs adapting for another computer. If you schedule posts manually in Metricool, you probably don’t need it.

## How much it costs

The guide and the kit are free. You need a Linux computer that's always on and, for the automatic text, thumbnails, and clips, an AI subscription. For social media, you need a Metricool account. Check pricing on the official sites. By default, the AI doesn't charge per use.

- **🧠 AI:** Writes titles and descriptions, designs thumbnails, and picks the livestream segments. By default it uses your Codex subscription and counts against your plan's limit.
- **⚙️ Software, no AI:** The queue, scheduled times, dashboard, notifications, video cutting, and transcription run on your computer, without using up your AI limit.
- **🔌 External service:** YouTube: has a daily usage quota. Metricool: check the plan on the official site. GitHub: hosts the media for social media posts. The paid AI API is turned off by default.

## What’s in the kit

This kit helps you publish to multiple channels from a single queue, with each destination kept separate: if YouTube fails, social media keeps going, and the dashboard shows you what needs attention. Here’s what you get:

**The main pieces**

- **[Publishing queue](hub.py)**: publishes one item per scheduled time to each of the channel's destinations; starts in simulation mode, without posting anything.
- **[Content intake](lib/entrada.py)**: checks the video, photo, or carousel, rejects duplicate or invalid files, and puts what passed into the channel's queue.
- **[Browser dashboard](dashboard/server.py)**: shows what went out, what's waiting, and what failed; also changes scheduled times and turns each destination on or off.
- **[Livestream clipping](lib/cortes.py)**: splits the livestream by topic with help from AI, cuts the clips, and adds them to the channel's queue.
- **[AI-generated text and thumbnails](lib/ia.py)**: asks Codex, OpenAI's AI, for the missing text and the thumbnail for horizontal videos; uses separate programs.
- **[Low view alert](lib/vigia.py)**: checks the views on each post and notifies you when they're low; comes turned off for all channels.
- **[YouTube login](lib/login.py)**: tests each active channel's access every 6 hours, notifies you if it has expired, and lets you reauthorize from the dashboard.

**What's included**

- **[Channel profile](canais/_exemplo.yaml)**: serves as a template for each channel: scheduled times, social media, clips, and thumbnails; the channel starts out turned off.
- **[Terminal commands](yt-pub-x3)**: adds content to the queue, shows the status of the channels, and imports channels and clips from a compatible older system.
- **[Telegram notifications](avisos.py)**: sends the link to each published video to everyone registered for the channel; requires a bot of your own.
- **[Service templates](systemd/)**: shows how to keep the queue, the dashboard, and the notifications running on their own on Linux; the paths need adjusting.
- **[Automated tests](tests/test_x3.py)**: checks the rules for the queue, the failures, and the dashboard using fake publishers, without posting anything.

---

## Technical installation

Requires Linux, Python 3 with `PyYAML` and `cryptography`, `ffmpeg`/`ffprobe`, and `gh` to host Metricool media.

```bash
git clone https://github.com/inematds/yt-pub-x3 && cd yt-pub-x3
pip install -r requirements.txt
python3 -m unittest tests/test_x3.py
cp canais/_exemplo.yaml canais/meucanal.yaml   # adjust the channel details
python3 hub.py --once                          # simulation
python3 dashboard/server.py 8090               # http://127.0.0.1:8090
```

`config_dir` stores the YouTube login: `.env` with `CLIENT_ID`, `CLIENT_SECRET` and `API_KEY`, `credentials.enc` and `.encryption_key`. To create it: `GWS_CONFIG_DIR=<config_dir> scripts/yt-auth`. `importar-canais` is only for people who already have `yt-pub-livesN` instances.

**Metricool connector.** The publisher is an external program specified by `X3_METRICOOL_VIDEO` (default: `~/projetos/metricool-inematds/publicar.sh`). It receives `<video> <legenda.txt> <repo-público>` and the `MARCA` and `REDES` variables. Outputs: `0` scheduled (print `Metricool: <url>`), `2` format rejected, anything else = retry. It must be idempotent. Media is stored publicly in the `X3_METRICOOL_REPO` repo so Metricool can download it: use your own repo and keep this in mind for unreleased content. Photos and carousels use `scripts/metricool-imagens.sh`, which expects the same structure in `X3_METRICOOL_DIR`.

**Clips.** `scripts/yt-clip` uses `yt-dlp`, `ffmpeg`, the engine in `scripts/ia.yaml`, and `prompt_cortes.txt` in `config_dir`. It uses `fila-vaga` only if it exists. To guarantee a spot for clips, reserve a time slot in the channel record (`clipes.so_cortes`): only 16:9 livestream clips are published in it; with no clip in the queue, nothing is published.

**AI-generated cover images and text** use the local `yt-pubx` (`scripts/ia_ytpubx.py`). Without it, provide the text in `post.json` and put `capa.jpg` in the folder. Notifications use `avisa-v3.sh` on the INEMA computer; on another computer, they appear in the log and dashboard.

**Example services** are in `systemd/`. They do not enable real publishing. To move clips from old instances to another channel: `./yt-pub-x3 migrar-clipes lives3 --para lives23 --clipes-pendentes --clipes-erro --imports-erro` shows a preview, and `--aplicar` adds them to the queue.

## Where to configure

Each channel has a record file: `canais/<canal>.yaml`. The commented template is `canais/_exemplo.yaml`. The file is read again on every cycle: there is no need to restart anything.

| What | Field | Can be changed in the panel? |
|---|---|---|
| Turn the channel on | `ativo` | no |
| Schedules for YouTube, clips and social networks | `youtube.horarios`, `clipes.horarios`, `rs.horarios` | yes |
| Turn YouTube or social networks on or off | stored in the database | yes |
| Social networks that receive posts and the account for each one | `rs.redes`, `rs.marca`, `rs.blog_id` | no |
| Time slot reserved for live stream cuts | `clipes.so_cortes` | no |
| Cut the live streams on this channel, how many per day | `cortes.ligado`, `cortes.max_por_dia` | only the schedules |
| Channel the live streams come from | `origem_id` | no |
| Folder for downloaded live streams | `lives_dir` | no |
| Title, description and thumbnail of live streams | `enriquecer` | no |
| Replacement of clip thumbnails | `capas_clipes` | no |
| YouTube login | `config_dir` | yes, under Autenticar |

**Where everything is.** The paths can be changed through environment variables:

| What | Default path | Variable |
|---|---|---|
| Queue, status and history | `data/x3.db` | `X3_DB` |
| Videos that entered the queue | `data/acervo/` | `X3_ACERVO` |
| Input folder | `entrada/<canal>/` | `X3_ENTRADA` |
| Rejected files, with the reason | `data/recusados/` | `X3_RECUSADOS` |
| Channel record files | `canais/` | `X3_CANAIS` |
| YouTube login for each channel | `~/.config/yt-pub-x3/youtube/<canal>/` | `X3_LOGIN_DIR` |

The queue is a database: view and change it through the panel or the commands, not directly in the file. An already published video can be moved to another disk, with a shortcut (symbolic link) left in its place.

**Cuts made elsewhere.** [Máquina de Cortes](https://github.com/inematds/x4v-maquina-de-cortes/blob/main/README.en.md) cuts the live stream, shows the cuts in a panel and delivers them to this queue. Commands it uses: `enviar-arquivo --corte`, `passar-cortes <canal>` (`--voltar` undoes it), `registrar-live` and `situacao-cortes <canal>` (read-only: what has gone out and what is in the queue).

## The process, from start to finish

| # | Step | Command | Who does it |
|---|---|---|---|
| 1 | Generate channels from the current systems, all disabled | `./yt-pub-x3 importar-canais` | ⚙️ script |
| 2 | Import the livestream history for channels that make clips | `./yt-pub-x3 importar-lives lives1` | ⚙️ script |
| 3 | Choose the pilot channel and set `ativo: true` in the YAML | edit `canais/livesN.yaml` | 🧠 session with Nei |
| 4 | Start the hub and dashboard | `python3 hub.py` · `python3 dashboard/server.py 8090 --rede` · `python3 avisos.py` | ⚙️ service |
| 5 | Deliver content | folder in `entrada/<canal>/` or `./yt-pub-x3 enviar <pasta> --canal livesN` | ⚙️ producer |
| 6 | Validate: format, duplicates, and text | automatic; `contexto` uses Codex | ⚙️ hub · 🤖 Codex |
| 7 | Cut livestreams into clips for channels with clips enabled | automatic | ⚙️ hub · 🤖 AI in `scripts/ia.yaml` |
| 8 | Publish 1 item per scheduled time, separately for each destination | automatic | ⚙️ hub |
| 9 | Add a cover image when allowed (generator and fallback set by `INEMA_IMAGEM_MOTOR` and `INEMA_IMAGEM_RESERVA`) | automatic | ⚙️ hub · 🤖 chosen generator |
| 10 | Monitor, pause, skip, or resend | `http://127.0.0.1:8090` (rede: `http://<ip>:8090`, com senha) | 🧠 Nei |

## What to put in the folder

```
entrada/lives4/2026-11-18-enxame/
  video.mp4      or foto.jpg, or 01.jpg, 02.jpg...
  post.json
  capa.jpg       optional, regular video
  legenda.srt    optional, video
  pronto         empty file, created last
```

```json
{
  "tipo": "video",
  "titulo": "Title on YouTube",
  "descricao": "Description on YouTube",
  "texto_rs": "Social media text",
  "tags": ["ia"],
  "quando": "fila"
}
```

`tipo`: `video`, `foto`, or `carrossel`. `quando`: `fila` (default) or `AAAA-MM-DD HH:MM`; `agora` is disabled and becomes `fila` (goes out at the channel's next time slot). If the text is missing, provide `contexto` and Codex will write it. Photos and carousels go only to social networks and do not use a YouTube time slot.

## What happens when something fails

| Situation | Result |
|---|---|
| YouTube login expires | The channel’s YouTube publishing pauses for 1 h; the video stays in the queue; social networks continue |
| YouTube limit or quota | Same, with a 6 h pause |
| Temporary social network failure | Up to 3 attempts, then an error |
| Failure during upload | Goes to **Review**; never resends automatically |
| 16:9 video (unless released with `--redes-16x9` or `liberar-16x9`, under 3 min), or vertical video over 3 min | Social networks are marked **Skipped** |
| Duplicate file or invalid folder | **Rejected**, with the reason, in `data/recusados/` |
| The cover image was not created | Video goes out without a cover image, and the dashboard marks it as pending; with `capas_clipes` enabled for the channel, x3 tries again every night |

## Tests

```bash
python3 -m unittest tests/test_x3.py
```

## Security

A single process on port 8090 (also the Google login return): on the server itself (`localhost`) it opens without a password; it has no default password or route that executes commands, and actions require a dedicated header. Local network access: `dashboard/server.py 8090 --rede` (service `yt-pub-x3-painel-rede`) requires user `x3`, an `X3_PAINEL_SENHA` of at least 16 characters, and `X3_PAINEL_REDES` listing private networks only. The connection is unencrypted HTTP: use it only on a trusted network. Logins, `canais/*.yaml`, `data/` and `entrada/` stay out of git.

Connectors: Metricool for video and images. Blotato and Upload-Post do not have active connectors yet.
