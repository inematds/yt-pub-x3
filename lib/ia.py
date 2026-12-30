"""Textos (motor do ia.yaml do yt-pubx) e capas, usando o yt-pubx em processo separado.

Quem faz a capa é o que está no exb, bloco Recursos, linha Imagem (Nei, 30/12/2026: "o x3 e x4 têm de seguir o que o exb tem configurado"):
INEMA_IMAGEM_MOTOR e, se ele falhar, INEMA_IMAGEM_RESERVA, lidos do ~/.config/inema/modelos.env a cada capa. Não há escolha só do x3.
Agnes e inemaimg erram letra: a arte sai sem texto e a manchete entra por código."""
import json
import os
import subprocess
import sys

from . import config


def _chamar(pedido, tempo=1200):
    script = os.path.join(config.ROOT, 'scripts', 'ia_ytpubx.py')
    r = subprocess.run([sys.executable, '-I', script], input=json.dumps(pedido), text=True,
                       capture_output=True, timeout=tempo)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:] or 'IA falhou')
    return json.loads(r.stdout.strip().splitlines()[-1])


def escrever_textos(canal, tipo, contexto, arquivo='', titulo='', descricao=''):
    return _chamar({'acao': 'texto', 'canal': canal, 'tipo': tipo, 'contexto': contexto, 'video': arquivo,
                    'titulo': titulo, 'descricao': descricao})


def enriquecer_live(canal, pedido):
    """{'title','description'} pelo Codex; o pedido (prompt + transcrição) vai pelo stdin, nunca como argumento."""
    return _chamar({'acao': 'enriquecer', 'canal': canal, 'tipo': 'live', 'contexto': pedido})


def _central(nome):
    """Só o arquivo que o exb grava: variável solta no ambiente não pode vencer o painel."""
    try:
        with open(os.path.expanduser(os.environ.get('INEMA_MODELOS_ENV') or '~/.config/inema/modelos.env'), encoding='utf-8') as f:
            return next((l.split('=', 1)[1].strip().strip('"\'') for l in reversed(f.readlines()) if l.startswith(nome + '=')), '')
    except OSError:
        return ''


MOTORES_CAPA = ('codex', 'agnes', 'inemaimg')


def gerar_capa(canal, titulo, descricao, pasta):
    motor = _central('INEMA_IMAGEM_MOTOR') or 'codex'
    reserva, _, modelo_reserva = _central('INEMA_IMAGEM_RESERVA').partition(':')
    if motor not in MOTORES_CAPA:
        raise RuntimeError(f"INEMA_IMAGEM_MOTOR inválido: {motor} ({' | '.join(MOTORES_CAPA)})")
    try:
        return _capa(motor, _central('INEMA_IMAGEM_MODELO'), canal, titulo, descricao, pasta)
    except Exception as e:
        if reserva == motor or reserva not in MOTORES_CAPA:
            raise
        try:
            return _capa(reserva, modelo_reserva, canal, titulo, descricao, pasta)
        except Exception as r:
            raise RuntimeError(f'{str(e)[-140:]} | reserva {reserva}: {str(r)[-140:]}') from r


def _capa(motor, modelo, *a):
    return capa_codex(*a) if motor == 'codex' else capa_arte(motor, modelo, *a)


def capa_arte(motor, modelo, canal, titulo, descricao, pasta):
    """Arte sem texto (agnes: API externa, US$ 0; inemaimg: local) + manchete por código. O gancho e a cena vêm do motor de textos."""
    saida = os.path.join(pasta, 'capa-x3')
    os.makedirs(saida, exist_ok=True)
    jpg = os.path.join(saida, 'capa.jpg')
    if os.path.exists(jpg):
        os.remove(jpg)  # sobra de tentativa anterior não pode passar por capa nova
    _chamar({'acao': 'capa', 'motor': motor, 'modelo': modelo, 'canal': canal, 'tipo': 'video', 'titulo': titulo, 'descricao': (descricao or '')[:600],
             'pasta': saida, 'saida': jpg}, 2400)
    if not os.path.isfile(jpg):
        raise RuntimeError(f'{motor} não gerou a capa')
    return jpg


THUMBVIRAL ='~/projetos/output/thumbviral/thumbviral.py'


def capa_codex(canal, titulo, descricao, pasta):
    """Thumb viral 1280x720 pelo Codex image_gen (gerador oficial da linha thumb do kit de design INEMA):
    o Codex escolhe o gancho e o desenha dentro da arte, com estilo sorteado. Sem texto por cima."""
    script = os.path.expanduser(os.environ.get('X3_THUMBVIRAL') or THUMBVIRAL)
    if not os.path.isfile(script):
        raise RuntimeError(f'gerador de thumb ausente: {script}')
    saida = os.path.join(pasta, 'capa-x3')
    os.makedirs(saida, exist_ok=True)
    for sobra in ('capa.jpg', os.path.join('capa', 'arte.png')):   # de tentativa anterior: não pode passar por capa nova
        if os.path.exists(os.path.join(saida, sobra)):
            os.remove(os.path.join(saida, sobra))
    pedido = os.path.join(saida, 'pedido.json')
    with open(pedido, 'w', encoding='utf-8') as f:
        json.dump([{'id': 'capa', 'titulo': titulo, 'resumo': (descricao or '')[:400]}], f, ensure_ascii=False)
    # No systemd o /usr/bin/codex antigo vem antes do atual no PATH.
    env = {**os.environ, 'PATH': os.path.expanduser('~/.npm-global/bin') + os.pathsep + os.environ.get('PATH', '')}
    r = subprocess.run([sys.executable, script, saida, pedido], capture_output=True, text=True, timeout=1200, env=env)
    jpg = os.path.join(saida, 'capa.jpg')
    if not os.path.isfile(jpg):
        raise RuntimeError(f"Codex não gerou a capa: {(r.stdout + r.stderr).strip()[-300:] or 'sem saída'}")
    return jpg
