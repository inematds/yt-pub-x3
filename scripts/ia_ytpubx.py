#!/usr/bin/env python3
"""Ponte para as funções de texto do yt-pubx. Só lê o yt-pubx; recebe JSON no stdin."""
import importlib.machinery
import importlib.util
import json
import os
import re
import subprocess
import sys
from types import SimpleNamespace

ARQ = os.path.expanduser('~/projetos/yt-pubx/yt-pubx')
sys.path.insert(0, os.path.dirname(ARQ))
sys.dont_write_bytecode = True
carregador = importlib.machinery.SourceFileLoader('ytpubx_x3', ARQ)
spec = importlib.util.spec_from_loader('ytpubx_x3', carregador)
yp = importlib.util.module_from_spec(spec)
carregador.exec_module(yp)

p = json.load(sys.stdin)
cfg = yp.load_config()
nome, c = yp.canal(cfg, {'lives25': 'espanhol', 'lives26': 'aventuras'}.get(p['canal'], p['canal']))
modelo = cfg.get('codex_modelo', '')
pasta = p.get('pasta') or os.getcwd()


def capa():
    """Capa por agnes ou inemaimg: o motor de textos escolhe o gancho e a cena, o gerador desenha sem texto, o yt-pubx compõe a manchete."""
    txt = yp.codex(f'''Você cria a capa (thumbnail 16:9) de um vídeo do YouTube em português do Brasil.
Vídeo: "{p['titulo']}"
Do que trata: {p.get('descricao') or '(só o título)'}

Responda SOMENTE um JSON com:
- "gancho": 2 a 4 palavras em português do Brasil, ortografia exata com acentos, sem ponto final: curiosidade, choque, número ou promessa que o vídeo cumpre. Não invente número nem fato.
- "cena": prompt em INGLÊS (até 70 palavras) de UMA cena forte e simples, um assunto só, fotográfica, cores naturais: sujeito principal grande no lado DIREITO, lado esquerdo e base escuros e vazios. Sem pessoas. Sem telas, papéis, placas ou objetos que tragam escrita, e não mencione texto nem letras. Se houver robô: humanoide industrial realista estilo Tesla Optimus, com visor preto na cabeça.''', pasta, modelo)
    d = json.loads(re.search(r'\{.*\}', txt, re.S).group(0))
    gancho, cena = d['gancho'].strip(), d['cena'].strip()
    if not cena or not 1 <= len(gancho.split()) <= 6:
        raise SystemExit(f'gancho ou cena fora do pedido: {gancho!r}')
    arte = os.path.join(pasta, f"arte-{p['motor']}.png")
    cmd = os.environ.get('INEMA_IMAGEM_CMD') or os.path.expanduser('~/projetos/wifi/scripts/inema-imagem')
    # Só este gerador: quem decide a reserva é o gerar_capa.
    env = {**os.environ, 'INEMA_IMAGEM_MOTOR': p['motor'], 'INEMA_IMAGEM_MODELO': p.get('modelo', ''), 'INEMA_IMAGEM_RESERVA': ''}
    r = subprocess.run([cmd, '--criar', '--motor', p['motor'], '--pronto', '--tamanho', '1280x720', '-o', arte],
                       input=cena, env=env, capture_output=True, text=True, timeout=1700)
    if r.returncode:
        raise SystemExit((r.stderr or r.stdout).strip()[-300:])
    yp.compor_thumb(arte, gancho, c.get('thumb', {}), p['saida'])
    return {'capa': p['saida'], 'gancho': gancho, 'cena': cena}


# A capa do Codex é a thumb viral em lib/ia.py, com o texto desenhado na arte; aqui só a de agnes e inemaimg.
if p.get('acao') == 'capa':
    print(json.dumps(capa(), ensure_ascii=False))
elif p.get('acao') == 'enriquecer':
    txt = yp.codex(p['contexto'], pasta, modelo)
    print(json.dumps(json.loads(re.search(r'\{.*\}', txt, re.S).group(0)), ensure_ascii=False))
elif p['tipo'] in ('foto', 'carrossel'):
    txt = yp.codex('Escreva o post de rede social em português do Brasil. Responda SOMENTE JSON com "titulo" (até 90 '
                   'caracteres) e "texto_rs" (até 900 caracteres, sem links, termina com 3 a 5 hashtags).\n\nContexto:\n'
                   + p['contexto'], pasta, modelo)
    print(json.dumps(json.loads(re.search(r'\{.*\}', txt, re.S).group(0)), ensure_ascii=False))
else:
    a = SimpleNamespace(contexto=p['contexto'], contexto_arquivo=None, legenda=None, title=p.get('titulo') or None,
                        description=p.get('descricao') or None, idioma='pt')
    d = yp.gerar_metadados(a, c, p['video'], yp.duracao(p['video']), pasta, modelo)
    print(json.dumps({'titulo': d['titulo'], 'descricao': d['descricao'], 'tags': d.get('tags', [])}, ensure_ascii=False))
