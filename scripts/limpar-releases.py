#!/usr/bin/env python3
"""Apaga do GitHub as cópias de mídia que o Metricool já baixou (Nei, 14/12/2026).

Só mexe em inematds/yt-pubx e só nas releases semanais "social-AAAA-sNN" cuja semana terminou há
mais de SEMANAS semanas. Os originais ficam em data/acervo. Nunca rodar em outro repo: o portal
toca vídeos das releases "social" de explicavideos, refazvideo, rtex etc.

uso: limpar-releases.py            só mostra o que apagaria
     limpar-releases.py --apagar   apaga a release e a tag
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

REPO = 'inematds/yt-pubx'
SEMANAS = 4
PADRAO = re.compile(r'social-(\d{4})-s(\d{2})')


def vencidas(tags, hoje):
    """Tags semanais que terminaram há mais de SEMANAS semanas. O resto é ignorado."""
    fora = []
    for t in tags:
        m = PADRAO.fullmatch(t)
        if not m:
            continue
        try:
            domingo = dt.date.fromisocalendar(int(m[1]), int(m[2]), 7)
        except ValueError:
            continue
        if (hoje - domingo).days > SEMANAS * 7:
            fora.append(t)
    return sorted(fora)


def gh(*args):
    r = subprocess.run(['gh', *args], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:])
    return r.stdout


def main():
    apagar = '--apagar' in sys.argv[1:]
    try:
        tags = [r['tagName'] for r in json.loads(gh('release', 'list', '-R', REPO, '--limit', '200', '--json', 'tagName'))]
        alvo = vencidas(tags, dt.date.today())
        print(f'{REPO}: {len(tags)} release(s), {len(alvo)} vencida(s)')
        for t in alvo:
            if apagar:
                gh('release', 'delete', t, '-R', REPO, '--cleanup-tag', '--yes')
            print(('apagada: ' if apagar else 'apagaria: ') + t)
    except Exception as e:
        print(f'falhou: {e}')
        if apagar:
            from lib import runner
            runner.avisar(f'a limpeza das cópias no GitHub ({REPO}) falhou: {e}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
