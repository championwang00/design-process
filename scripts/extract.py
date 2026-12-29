#!/usr/bin/env python3
"""从对话记录里取出「谁在什么时候说了什么」，写成 dialog.json。

  extract.py 会话.jsonl [更多.jsonl] -o dialog.json     Claude Code 的会话文件（在 ~/.claude/projects/<项目>/ 下）
  extract.py --find 关键词                               列出含有这个词的会话文件，帮你找到是哪一个

其他工具的对话：自己整理成 dialog.json 即可，格式是
  [{"at": "03-02 14:05:11", "who": "me", "text": "……"}, {"at": "…", "who": "partner", "text": "……"}]
只读会话文件，不改动。输出里的家目录路径只留文件名，邮箱和密钥样式的文字会抹掉。"""
import argparse, glob, json, os, re, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shared import PRIVATE

def clean(t):
    if re.match(r'\s*(This session is being continued|Base directory for this skill|\[SYSTEM NOTIFICATION|\[Image:|Caveat:|Tool loaded)', t): return ''
    if re.search(r'<(task-notification|local-command|agent-message|cross-session-message|side-sessions-event|ci-monitor-event|bash-)', t): return ''
    m = re.search(r'The user sent a new message while you were working:\s*(.*?)\s*(?:This is how Claude Code surfaces|$)', t, re.S)
    if m: t = m[1]
    t = re.sub(r'<system-reminder>.*?</system-reminder>', '', t, flags=re.S)
    c = re.search(r'<command-name>(.*?)</command-name>.*?<command-args>(.*?)</command-args>', t, re.S)
    if c: t = f'{c[1]} {c[2]}'.strip()
    t = re.sub(r'</?pasted_content[^>]*>|\[Image[^\]]*\]', '', t)
    return t.strip()

def redact(t):
    t = re.sub(r'(?<!\]\()(?:file://)?(?:/Users|/home|/private/tmp)/[^\s`"\'）)，。<>]*', lambda m: os.path.basename(m[0].rstrip('/')) or '（本机文件）', t)
    for p, name in PRIVATE[1:]: t = re.sub(p, f'（{name}已隐去）', t)
    return t

def read(path, tools=()):
    for l in open(path, encoding='utf-8', errors='replace'):
        try: d = json.loads(l)
        except ValueError: continue
        if d.get('isSidechain') or d.get('isMeta') or d.get('isCompactSummary'): continue
        ts, k = d.get('timestamp'), d.get('type'); raw = None; who = 'me'
        if k == 'queue-operation' and d.get('operation') == 'enqueue': raw = d.get('content')
        elif k == 'attachment' and d.get('attachment', {}).get('type') == 'queued_command': raw = d['attachment'].get('prompt')
        elif k in ('user', 'assistant'):
            raw = d.get('message', {}).get('content'); who = 'me' if k == 'user' else 'partner'
        if tools and k == 'assistant' and isinstance(raw, list):
            for b in raw:
                if isinstance(b, dict) and b.get('type') == 'tool_use' and any(b.get('name', '').endswith(t) for t in tools):
                    v = b.get('input') or {}; t = v.get('text') or v.get('message') or v.get('content')
                    if ts and isinstance(t, str): yield ts, who, t
        if isinstance(raw, list): raw = '\n'.join(b.get('text', '') for b in raw if isinstance(b, dict) and b.get('type') == 'text')
        if ts and isinstance(raw, str) and raw.strip(): yield ts, who, raw

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('files', nargs='*'); a.add_argument('-o', default='dialog.json'); a.add_argument('--find'); a.add_argument('--short', type=int, default=0, help='对方少于这么多字的过场话不要')
    a.add_argument('--tool', action='append', default=[], help='对方是用工具把话发给你的（例如聊天机器人），写工具名的结尾，如 post_message，可写多次')
    o = a.parse_args()
    if o.find:
        for f in sorted(glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl')), key=os.path.getmtime, reverse=True):
            n = sum(o.find in l for l in open(f, encoding='utf-8', errors='replace'))
            if n: print(f'{datetime.fromtimestamp(os.path.getmtime(f)):%m-%d %H:%M}  {n:5d} 处  {f}')
        return
    if not o.files: a.error('要给会话文件')
    rows = []
    for f in o.files:
        for ts, who, raw in read(f, o.tool):
            t = redact(clean(raw))
            if t and (who == 'me' or len(t) >= o.short): rows.append((datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone(), who, t))
    rows.sort(key=lambda r: r[0]); seen, out = set(), []
    for at, who, t in rows:
        k = (who, re.sub(r'\s', '', t)[:120])
        # 同一句话会以排队和正式两种形式各记一次；隔十分钟以上再说同一句算新的一句
        if any(x[0] == k and abs((at - x[1]).total_seconds()) < 600 for x in seen): continue
        seen.add((k, at)); out.append(dict(at=f'{at:%m-%d %H:%M:%S}', who=who, text=t))
    json.dump(out, open(o.o, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"{o.o}  我 {sum(x['who'] == 'me' for x in out)} 句，对方 {sum(x['who'] == 'partner' for x in out)} 条，{out[0]['at'] if out else ''} 到 {out[-1]['at'] if out else ''}")

if __name__ == '__main__': main()
