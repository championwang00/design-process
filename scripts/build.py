#!/usr/bin/env python3
"""把 process.json 变成一个能从头滚到尾的设计过程页。

  build.py --init 目录                     放一份可以照着改的 process.json
  build.py process.json                    生成 <base>/design-process/，原图和旧版本用相对路径链接
  build.py process.json --single 文件.html  导出单个文件，发给别人双击就能看（不含对话记录）

引用逐句回查 dialog.json，对不上、文件不在、上游不存在都会报错并停下，不生成半成品。
只需要 Pillow。"""
import argparse, base64, io, json, os, re, shutil, sys
from datetime import datetime
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = os.path.join(HERE, '..', 'viewer')
sys.path.insert(0, HERE)
from _shared import TEXT, STATUS, VIDEO, find_private, plain

def fail(errs):
    for e in errs: print('✗', e)
    sys.exit(f'\n{len(errs)} 处要改，没有生成。')

def load(path):
    d = json.load(open(path, encoding='utf-8'))
    here = os.path.dirname(os.path.abspath(path)); m = d.setdefault('meta', {})
    base = os.path.normpath(os.path.join(here, m.get('base', '.')))
    dlg = os.path.join(here, m.get('dialog', 'dialog.json'))
    log = json.load(open(dlg, encoding='utf-8')) if os.path.exists(dlg) else None
    return d, base, log

def check(d, base, log, allow):
    errs, warn, ids, last = [], [], {}, ''
    fixes = d['meta'].get('fixes', {})
    fix = lambda s: [s := s.replace(a, b) for a, b in fixes.items()][-1] if fixes else s
    said = {w: plain(fix('\n'.join(x['text'] for x in log if x['who'] == w))) for w in ('me', 'partner')} if log else None
    n = 0
    for c in d['chapters']:
        for s in c['steps']:
            n += 1; w = f"{s.get('id', '?')}「{s.get('title', '')}」"
            for k in ('id', 'title', 'status', 'summary', 'at'):
                if not s.get(k): errs.append(f'{w} 缺 {k}')
            if s.get('id') in ids: errs.append(f'{w} id 重复')
            if s.get('status') not in STATUS: errs.append(f"{w} status 只能是 {'/'.join(STATUS)}")
            if not re.fullmatch(r'\d\d-\d\d \d\d:\d\d', s.get('at', '')): errs.append(f'{w} at 要写成 MM-DD HH:MM')
            for f in s.get('from', []):
                if f not in ids: errs.append(f'{w} 的上游 {f} 不存在，或排在它后面')
            ids[s.get('id')] = s
            for who in ('me', 'partner'):
                for q in s.get(who, []):
                    if said is None: warn.append(f'{w} 的引用没法核对（没有 dialog.json）：{q[:24]}')
                    elif plain(fix(q)) not in said[who]: errs.append(f'{w} 引用和原话对不上（{who}）：{q}')
            for p in [i['src'] for i in s.get('images', [])] + [o['href'] for o in s.get('open', [])]:
                if not re.match(r'https?:', p) and not os.path.exists(os.path.join(base, unquote(re.split(r'[?#]', p)[0]))): errs.append(f'{w} 文件不在：{p}')
            if len(s.get('summary', '')) > 110: warn.append(f'{w} 一句话说明偏长（{len(s["summary"])} 字）')
            if not s.get('images') and not s.get('me'): warn.append(f'{w} 没有图也没有原话，画面会空')
    if said is None and any(s.get('me') or s.get('partner') for s in ids.values()) and not allow:
        errs.append('有引用，但没有 dialog.json 可以核对。先跑 extract.py；确实没有记录时加 --allow-unverified')
    for x in warn: print('！', x)
    if errs: fail(errs)
    return n

def lanes(steps):
    """第一道是一路走到现在的主线，其余是岔出去的，互不重叠地排到右边。"""
    by = {s['id']: s for s in steps}; order = {s['id']: i for i, s in enumerate(steps)}
    cur = next((s for s in reversed(steps) if s['status'] == 'use'), steps[-1]); main = set()
    while cur:
        main.add(cur['id']); up = cur.get('from') or []; cur = by[up[0]] if up else None
    out, busy, cont = {}, {}, {}
    ends = {}
    for s in reversed(steps):
        up = (s.get('from') or [None])[0]; ends.setdefault(s['id'], order[s['id']])
        if up and up not in main and s['id'] not in main: ends[up] = max(ends.get(up, 0), ends[s['id']])
    for s in steps:
        i, up = s['id'], (s.get('from') or [None])[0]
        if 'lane' in s: out[i] = s['lane']
        elif i in main or not up: out[i] = 0
        elif out[up] > 0 and up not in cont: out[i] = out[up]; cont[up] = i
        else:
            k = next((k for k in (1, 2, 3) if busy.get(k, -1) < order[i]), 3); out[i] = k; busy[k] = ends[i]
    return out

def pictures(d, base, put):
    from PIL import Image
    for c in d['chapters']:
        for s in c['steps']:
            s['tiles'] = []
            for k, m in enumerate(s.get('images', [])):
                if m['src'].lower().endswith(VIDEO): s['tiles'].append(None); continue
                im = Image.open(os.path.join(base, m['src']))
                if im.mode != 'RGB': im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('RGB')
                r = im.width / im.height; fit = m.get('fit') or ('phone' if .42 < r < .52 else 'cover')
                if fit == 'phone': im = im.resize((480, round(480 / r)), Image.LANCZOS)
                elif fit == 'contain': im.thumbnail((1120, 1120), Image.LANCZOS)
                else:
                    h = min(im.height, im.width * .75); y = min(m.get('top', 0) * im.height, im.height - h)
                    im = im.crop((0, int(y), im.width, int(y + h))); w = min(1120, im.width); im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
                s['tiles'].append([put(f"{s['id']}-{k}", im), im.width, im.height, fit])

def pack(d, base, log, root, lane):
    m = dict(d['meta']); lang = m.get('lang', 'zh'); t = json.loads(json.dumps(TEXT['en' if lang.startswith('en') else 'zh']))
    for k, v in m.get('text', {}).items(): t[k] = {**t[k], **v} if isinstance(v, dict) else v
    ch, n = [], 0
    for c in d['chapters']:
        ns = []
        for s in c['steps']:
            n += 1
            ns.append(dict(id=s['id'], n=n, t=s['title'], s=s['status'], sum=s['summary'], at=s['at'], y=s.get('me', []), c=s.get('partner', []), img=[[i['src'], i.get('caption', '')] for i in s.get('images', [])],
                           tiles=s['tiles'], open=[[o['label'], o['href']] for o in s.get('open', [])], fr=s.get('from', []), lane=lane[s['id']], score=s.get('score')))
        ch.append(dict(t=c['title'], when=c.get('when') or ns[0]['at'].split()[0].replace('-', '.'), sum=c.get('summary', ''), nodes=ns))
    day = lambda a: a.split()[0].replace('-', '.')
    meta = dict(title=m.get('title', '设计过程'), me=m.get('me') or t['me'], partner=m.get('partner', 'Claude'), colors=m.get('colors', ['#517cd9', '#db71cb']), mark=m.get('mark', ''), foot=m.get('foot', ''),
                lang='en' if lang.startswith('en') else 'zh-CN', root=root, text=t, **{'from': m.get('from') or day(ch[0]['nodes'][0]['at']), 'to': m.get('to') or day(ch[-1]['nodes'][-1]['at'])})
    fixes = m.get('fixes', {})
    def tidy(x):
        for a, b in fixes.items(): x = x.replace(a, b)
        # 指向本机文件的链接：在 base 里且还在的改成相对路径，其余只留文字
        def link(k):
            u = unquote(k[2])
            if re.match(r'https?:', u): return k[0]
            p = os.path.normpath(os.path.join(base, re.sub(r'^file://', '', re.split(r'[?#]|:\d+$', u)[0])))
            return f'[{k[1]}]({root}{os.path.relpath(p, base)})' if p.startswith(base + os.sep) and os.path.exists(p) else k[1]
        return re.sub(r'(?<!!)\[([^\]\n]+)\]\(([^)\n]*)\)', link, x)
    L = [[x['at'], 'u' if x['who'] == 'me' else 'c', tidy(x['text'])] for x in (log or [])]
    return dict(meta=meta, chapters=ch), L

js = lambda name, v: f'window.{name}=' + json.dumps(v, ensure_ascii=False).replace('</', '<\\/') + ';'
read = lambda f: open(os.path.join(VIEW, f), encoding='utf-8').read()

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('file', nargs='?'); a.add_argument('--init', metavar='目录'); a.add_argument('--out'); a.add_argument('--single', metavar='文件.html')
    a.add_argument('--allow-unverified', action='store_true'); a.add_argument('--allow-private', action='store_true', help='单文件里有路径、邮箱、密钥样式的文字也照样导出')
    o = a.parse_args()
    if o.init:
        os.makedirs(o.init, exist_ok=True); p = os.path.join(o.init, 'process.json')
        if os.path.exists(p): sys.exit(f'{p} 已经有了，没有覆盖')
        shutil.copy(os.path.join(HERE, '..', 'references', 'process.template.json'), p); print('已放好', p); return
    if not o.file: a.error('要给 process.json')
    d, base, log = load(o.file); n = check(d, base, log, o.allow_unverified)
    steps = [s for c in d['chapters'] for s in c['steps']]; lane = lanes(steps)
    if o.single:
        def uri(im, q):
            b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
        pictures(d, base, lambda name, im: uri(im, 74)); drop = 0
        from PIL import Image
        for s in steps:
            keep = []
            for m, t in zip(s.get('images', []), s['tiles']):
                if t is None: print('！ 单文件不带视频：', m['src']); drop += 1; continue
                im = Image.open(os.path.join(base, m['src']))
                if im.mode != 'RGB': im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('RGB')
                im.thumbnail((1800, 5000), Image.LANCZOS); keep.append((dict(m, src=uri(im, 78)), t))
            s['images'] = [k for k, _ in keep]; s['tiles'] = [t for _, t in keep]
            links = [x for x in s.get('open', []) if re.match(r'https?:', x['href'])]; drop += len(s.get('open', [])) - len(links); s['open'] = links
        mark = d['meta'].get('mark')
        if mark:
            mt = 'image/svg+xml' if mark.endswith('.svg') else 'image/png' if mark.endswith('.png') else 'image/jpeg'
            d['meta']['mark'] = f'data:{mt};base64,' + base64.b64encode(open(os.path.join(base, mark), 'rb').read()).decode()
        flow, _ = pack(d, base, None, '', lane)
        h = read('index.html').replace('<link rel="stylesheet" href="style.css">', '<style>' + read('style.css') + '</style>')
        h = h.replace('<script src="data.js"></script><script src="log.js"></script><script src="app.js"></script>', '<script>' + js('FLOW', flow) + '</script><script>' + read('app.js') + '</script>')
        bad = find_private(re.sub(r'base64,[A-Za-z0-9+/=]+', '', h))
        if bad and not o.allow_private: fail([f'单文件里有不该发出去的内容：{x}' for x in bad])
        open(o.single, 'w', encoding='utf-8').write(h); print(f'{o.single}  {n} 步，{os.path.getsize(o.single)/1e6:.1f} MB，去掉了 {drop} 个本机链接或视频'); return
    out = o.out or os.path.join(base, 'design-process'); th = os.path.join(out, 'thumbs'); os.makedirs(th, exist_ok=True)
    def save(name, im): im.save(os.path.join(th, name + '.jpg'), quality=82); return f'thumbs/{name}.jpg'
    pictures(d, base, save); root = os.path.relpath(base, out).replace(os.sep, '/') + '/'
    flow, L = pack(d, base, log, root, lane)
    for f in ('index.html', 'style.css', 'app.js'): shutil.copy(os.path.join(VIEW, f), out)
    open(os.path.join(out, 'data.js'), 'w', encoding='utf-8').write(js('FLOW', flow)); open(os.path.join(out, 'log.js'), 'w', encoding='utf-8').write(js('LOG', L))
    used = {t[0].split('/')[-1] for s in steps for t in s['tiles'] if t}
    for f in os.listdir(th):
        if f.endswith('.jpg') and f not in used: os.remove(os.path.join(th, f))
    print(f"{os.path.join(out, 'index.html')}  {n} 步，停掉 {sum(s['status'] == 'stop' for s in steps)} 步，对话 {len(L)} 条")
    if L: print('log.js 是完整对话，只留在自己手里；发给别人用 --single')

if __name__ == '__main__': main()
