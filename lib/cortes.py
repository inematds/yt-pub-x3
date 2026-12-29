"""Cortes: encontra lives novas, corta com o yt-clip e põe os clipes na fila do canal."""
import json
import os
import re
import shutil
import sqlite3
import subprocess
from datetime import datetime

from . import canais, config, db, entrada, midia, youtube

TEMPO = 4 * 3600
ORFAOS_DESDE = '2026-11-17'   # o agendador antigo publicou o último clipe em 17/11/2026 18:15


def importar_historico(con, canal):
    """Traz do agendador antigo o que já foi processado, para nunca cortar de novo."""
    p = os.path.join(config.legado_dir(), f"yt-pub-{canal['nome']}", 'data', 'lives.db')
    if not os.path.exists(p):
        return 0
    v = sqlite3.connect(f'file:{p}?mode=ro', uri=True)
    v.row_factory = sqlite3.Row
    mapa = {'concluido': 'cortada', 'sem_topicos': 'sem_topicos', 'erro': 'erro'}
    n = 0
    for r in v.execute("SELECT video_id,titulo,data_live,status_cortes,qtd_clips FROM lives WHERE video_id NOT LIKE 'import_%'"):
        n += con.execute("""INSERT INTO lives(canal,video_id,titulo,data_live,status,qtd_clips,atualizado_em) VALUES(?,?,?,?,?,?,?)
                         ON CONFLICT(canal,video_id) DO UPDATE SET status=excluded.status, qtd_clips=excluded.qtd_clips
                         WHERE lives.status='pendente' AND excluded.status!='pendente'""",
                         (canal['nome'], r['video_id'], r['titulo'], r['data_live'], mapa.get(r['status_cortes'], 'pendente'),
                          int(r['qtd_clips'] or 0), '')).rowcount  # sem data: não conta no limite do dia
    v.close()
    return n


def status_antigo(canal, video_id):
    """Situação da live no agendador antigo, ou ''. Enquanto ele existir, é ele quem sabe se já cortou."""
    p = os.path.join(config.legado_dir(), f"yt-pub-{canal['nome']}", 'data', 'lives.db')
    if not os.path.exists(p):
        return ''
    v = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=10)
    try:
        r = v.execute('SELECT status_cortes FROM lives WHERE video_id=?', (video_id,)).fetchone()
        return (r[0] or '') if r else ''
    finally:
        v.close()


def sincronizar(con, canal, listar=None):
    listar = listar or youtube.listar_lives
    n = 0
    for l in listar(canal['origem_id'], canal['config_dir']):
        n += con.execute("INSERT OR IGNORE INTO lives(canal,video_id,titulo,data_live,status,atualizado_em) VALUES(?,?,?,?,'pendente',?)",
                         (canal['nome'], l['video_id'], l['titulo'], l['data_live'], db.agora())).rowcount
    return n


def executar_yt_clip(canal, video_id, log=print):
    s = os.path.join(config.ROOT, 'scripts')
    cmd = [os.path.join(s, 'yt-clip'), '--ai', canal['cortes']['ai_modo'], '--', video_id]
    vaga = os.path.join(config.PROJETOS, 'wifi', 'scripts', 'fila-vaga')
    if os.path.exists(vaga):  # na máquina INEMA, respeita as vagas de trabalho pesado
        cmd = [vaga, 'render', f"x3-corte-{canal['nome']}", '--', *cmd]
    env = {**os.environ, 'LIVES_DIR': canal['lives_dir'], 'GWS_CONFIG_DIR': canal['config_dir']}
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=TEMPO)
    if r.returncode:
        raise RuntimeError((r.stdout + r.stderr).strip()[-300:] or f'yt-clip saiu com {r.returncode}')


def _enfileirar_clipes(con, canal, video_id, manifesto):
    n = 0
    for c in manifesto:
        arq = c.get('file', '')
        if not os.path.isfile(arq):
            continue
        sha = midia.sha256([arq])
        if db.ja_existe(con, canal['nome'], sha):
            continue
        l, a, d = midia.probe(arq)
        pasta = os.path.join(config.acervo_dir(), canal['nome'], f"clip-{video_id}-{c.get('index', n)}")
        tags = c.get('tags') or []
        item_id = db.add_item(con, canal=canal['nome'], tipo='clip', pasta=pasta, arquivos=json.dumps([arq]),
                              titulo=c.get('title', ''), descricao=c.get('description', ''), texto_rs=c.get('description', ''),
                              tags=','.join(tags) if isinstance(tags, list) else str(tags), privacy=canal['youtube']['privacy'],
                              capa_status=entrada.capa_inicial('clip', '', l, a, d), sha256=sha, origem=f'live:{video_id}',
                              largura=l, altura=a, duracao=d or float(c.get('duration') or 0))
        entrada.criar_entregas(con, item_id, canal, ['youtube', 'rs'])
        n += 1
    return n


def absorver_antigo(con, canal):
    """Clipes que o agendador antigo cortou e não publicou entram na fila deste canal (Nei 20/11/2026: "quero os cortes
    do lives1 acontecendo"; o antigo segue cortando, mas desde 17/11 não publica). Repetir não duplica."""
    from . import migrar
    try:
        clipes, _ = migrar.selecionar(canal['nome'], canal['lives_dir'], clipes_pendentes=True, orfaos_desde=ORFAOS_DESDE)
    except sqlite3.Error:
        return 0
    return migrar.enfileirar(con, canal, clipes)[0] if clipes else 0


def cortar_proxima(con, canal, cortar=None, log=print):
    """Corta a live pendente mais antiga, respeitando o limite do dia."""
    cortar = cortar or executar_yt_clip
    nome = canal['nome']
    hoje = datetime.now().strftime('%Y-%m-%d')
    feitas = con.execute("SELECT COUNT(*) FROM lives WHERE canal=? AND status IN ('cortada','cortando') AND atualizado_em LIKE ?",
                         (nome, hoje + '%')).fetchone()[0]
    if feitas >= int(canal['cortes']['max_por_dia']):
        return 'limite do dia'
    l = None
    # 'retentar' = live que deu erro e foi mandada cortar de novo (ex.: sem legenda, agora com Whisper); o antigo não manda nela
    for c in con.execute("SELECT * FROM lives WHERE canal=? AND status IN ('pendente','retentar') "
                         "ORDER BY status='pendente', data_live, video_id", (nome,)).fetchall():
        if c['status'] == 'retentar':
            l = c
            break
        antigo = status_antigo(canal, c['video_id'])
        if antigo in ('', 'pendente'):
            l = c
            break
        novo = {'concluido': 'cortada', 'sem_topicos': 'sem_topicos', 'erro': 'erro'}.get(antigo)
        if novo:  # sem atualizado_em: não conta no limite do dia
            con.execute('UPDATE lives SET status=? WHERE canal=? AND video_id=?', (novo, nome, c['video_id']))
    if not l:
        return 'nenhuma live pendente'
    vid = l['video_id']
    con.execute("UPDATE lives SET status='cortando', atualizado_em=? WHERE canal=? AND video_id=?", (db.agora(), nome, vid))
    # Confere a ficha depois de marcar: ou a troca vê esta live 'cortando' e recusa, ou o corte vê a troca e desiste.
    if canal['cortes']['ligado'] and not ((canais.carregar().get(nome) or canal)['cortes']['ligado']):
        con.execute('UPDATE lives SET status=?, atualizado_em=? WHERE canal=? AND video_id=?', (l['status'], l['atualizado_em'], nome, vid))
        return 'outro sistema assumiu os cortes deste canal'
    pasta = os.path.join(canal['lives_dir'], vid)
    try:
        cortar(canal, vid, log)
        try:
            with open(os.path.join(pasta, 'clips_manifest.json'), encoding='utf-8') as f:
                manifesto = json.load(f)
        except OSError:
            manifesto = []
        qtd = _enfileirar_clipes(con, canal, vid, manifesto)
        status = 'cortada' if manifesto else ('sem_topicos' if os.path.exists(os.path.join(pasta, 'topics.json')) else 'erro')
        erro = '' if status != 'erro' else 'yt-clip não gerou clipes'
    except Exception as e:
        status, qtd, erro = 'erro', 0, str(e)
    con.execute('UPDATE lives SET status=?, qtd_clips=?, erro=?, atualizado_em=? WHERE canal=? AND video_id=?',
                (status, qtd, erro[:300], db.agora(), nome, vid))
    return f'{vid}: {status} ({qtd} clipes)'


def passar(con, canal):
    """A máquina de cortes assume este canal: o x3 para de cortar e diz o que já fez e o que faltava. Repetir não muda nada."""
    nome, ligado = canal['nome'], canal['cortes']['ligado']
    canais.ligar_cortes(nome, False)        # primeiro desliga; quem já marcou 'cortando' aparece na conferência abaixo
    try:
        lives = con.execute('SELECT video_id,status FROM lives WHERE canal=? ORDER BY data_live, video_id', (nome,)).fetchall()    # uma leitura só
        if any(st == 'cortando' for _, st in lives):
            raise RuntimeError(f'o x3 está cortando uma live do {nome} agora')
        r = {'pendentes': [], 'feitas': []}
        for v, st in lives:
            r['pendentes' if st in ('pendente', 'retentar') else 'feitas'].append(v)
        return r
    except Exception:
        canais.ligar_cortes(nome, ligado)
        raise


def registrar_externa(con, canal, video_id, titulo='', data_live='', qtd=None, transcricao=''):
    """Live cortada fora do x3: guarda a transcrição onde o enriquecer lê e a linha que o catálogo lê.
    Sem `qtd` o corte ainda não acabou: a live fica pendente e o x3 a cortaria se voltasse a cortar o canal."""
    if canal['cortes']['ligado']:
        raise RuntimeError(f"o x3 ainda corta as lives do {canal['nome']}")
    if transcricao and canal['lives_dir']:
        pasta = os.path.join(canal['lives_dir'], video_id)
        destino = os.path.join(pasta, 'condensed.txt')
        os.makedirs(pasta, exist_ok=True)
        if not os.path.exists(destino):
            shutil.copy(transcricao, destino + '.tmp')
            os.replace(destino + '.tmp', destino)
    con.execute("INSERT OR IGNORE INTO lives(canal,video_id,titulo,data_live,status,atualizado_em) VALUES(?,?,?,?,'pendente',?)",
                (canal['nome'], video_id, titulo, data_live, db.agora()))
    if qtd is not None:
        con.execute('UPDATE lives SET status=?, qtd_clips=MAX(qtd_clips,?), atualizado_em=? WHERE canal=? AND video_id=?',
                    ('cortada' if qtd else 'sem_topicos', qtd, db.agora(), canal['nome'], video_id))


def listar(con, nome):
    """Só leitura, para a máquina de cortes: cada corte de live deste canal, de que live veio, como está e o link."""
    out, lives = [], {}
    for r in con.execute("""SELECT i.id,i.origem,i.titulo,i.arquivos,i.largura,i.altura,i.duracao,e.status,e.url,e.motivo,e.concluido_em
                            FROM itens i JOIN entregas e ON e.item_id=i.id AND e.destino='youtube' WHERE e.canal=? AND i.tipo='clip' ORDER BY i.id""", (nome,)):
        m = re.fullmatch(r'(?:live|migrado:[^:]*):([\w-]{11})(?:_\d+)?', r[1] or '')
        arquivos = json.loads(r[3] or '[]')
        out.append({'item': r[0], 'live': m[1] if m else '', 'titulo': r[2], 'arquivo': arquivos[0] if arquivos else '', 'vertical': (r[5] or 0) > (r[4] or 0),
                    'duracao': r[6] or 0, 'status': r[7], 'url': r[8] or '', 'motivo': r[9] or '', 'quando': r[10] or ''})
    usadas = {c['live'] for c in out}
    for vid, titulo, data, novo in con.execute("""SELECT l.video_id,l.titulo,l.data_live,COALESCE(q.titulo,'') FROM lives l
                            LEFT JOIN enriquecidas q ON q.canal=l.canal AND q.video_id=l.video_id WHERE l.canal=?""", (nome,)):
        if vid in usadas:
            lives[vid] = {'titulo': novo or titulo, 'data': data}
    return {'cortes': out, 'lives': lives}


def situacao(con, nome, itens=()):
    """Só leitura, para a máquina de cortes: como estão os itens que ela entregou e os cortes de live deste canal."""
    out = {'itens': {}, 'canal': {'lives_cortadas': 0, 'publicados': 0, 'na_fila': 0}}
    marcas = ','.join('?' * len(itens))
    for i, d, st, url, motivo in con.execute(f'SELECT item_id,destino,status,url,motivo FROM entregas WHERE item_id IN ({marcas})', tuple(itens)):
        out['itens'].setdefault(str(i), {})[d] = {'status': st, 'url': url or '', 'motivo': motivo or ''}
    out['canal']['lives_cortadas'] = con.execute("SELECT COUNT(*) FROM lives WHERE canal=? AND status='cortada'", (nome,)).fetchone()[0]
    for st, n in con.execute("""SELECT e.status,COUNT(*) FROM entregas e JOIN itens i ON i.id=e.item_id
                                WHERE e.canal=? AND e.destino='youtube' AND i.tipo='clip' GROUP BY 1""", (nome,)):
        if st in ('feito', 'aguardando', 'enviando', 'pausado'):
            out['canal']['publicados' if st == 'feito' else 'na_fila'] += n
    return out
