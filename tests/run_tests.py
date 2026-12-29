#!/usr/bin/env python3
"""python3 tests/run_tests.py —— 只需要 Pillow，几秒钟。"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); EX = os.path.join(R, 'examples', 'bakery')
def run(name, *a): return subprocess.run([sys.executable, os.path.join(R, 'scripts', name), *a], capture_output=True, text=True)

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); shutil.copytree(EX, os.path.join(self.d, 'p'), ignore=shutil.ignore_patterns('design-process'))
        self.p = os.path.join(self.d, 'p', 'process.json'); self.j = json.load(open(self.p, encoding='utf-8'))
    def tearDown(self): shutil.rmtree(self.d)
    def build(self, *a):
        json.dump(self.j, open(self.p, 'w', encoding='utf-8'), ensure_ascii=False); return run('build.py', self.p, *a)
    def step(self, i): return next(s for c in self.j['chapters'] for s in c['steps'] if s['id'] == i)
    def refuse(self, word):
        r = self.build(); self.assertNotEqual(r.returncode, 0); self.assertIn(word, r.stdout); self.assertFalse(os.path.exists(os.path.join(self.d, 'p', 'design-process')))

    def test_示例能生成(self):
        r = self.build(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); o = os.path.join(self.d, 'p', 'design-process')
        self.assertEqual(sorted(os.listdir(o)), ['app.js', 'data.js', 'index.html', 'log.js', 'style.css', 'thumbs']); self.assertEqual(len(os.listdir(o + '/thumbs')), 7)
        lane = {n['id']: n['lane'] for c in json.loads(open(o + '/data.js', encoding='utf-8').read()[len('window.FLOW='):-1])['chapters'] for n in c['nodes']}
        self.assertEqual([k for k, v in lane.items() if v == 0], ['start', 'loaf', 'slices', 'six', 'door'])
    def test_改过一个字的引用不放行(self): self.step('door')['me'] = ['可以，就这一版。']; self.refuse('对不上')
    def test_把对方的话算成我说的不放行(self): self.step('door')['me'] = ['退到 10 米外还能数清。']; self.refuse('对不上')
    def test_图不在(self): self.step('six')['images'][0]['src'] = 'img/没有.png'; self.refuse('文件不在')
    def test_上游排在后面(self): self.step('loaf')['from'] = ['door']; self.refuse('上游')
    def test_id重复(self): self.step('green')['id'] = 'six'; self.refuse('重复')
    def test_状态写错(self): self.step('six')['status'] = 'done'; self.refuse('status')
    def test_有引用没有记录(self): os.remove(os.path.join(self.d, 'p', 'dialog.json')); self.refuse('没有 dialog.json')
    def test_错字改正(self):
        q = '可以，就这版。'; f = os.path.join(self.d, 'p', 'dialog.json'); s = open(f, encoding='utf-8').read().replace(q, '可以，就这班。'); open(f, 'w', encoding='utf-8').write(s)
        self.assertNotEqual(self.build().returncode, 0); self.j['meta']['fixes'] = {'这班': '这版'}; self.assertEqual(self.build().returncode, 0)
    def test_英文(self): self.j['meta']['lang'] = 'en'; self.assertEqual(self.build().returncode, 0); self.assertIn('Improved later', open(os.path.join(self.d, 'p/design-process/data.js'), encoding='utf-8').read())
    def test_单文件不带对话和外部文件(self):
        o = os.path.join(self.d, 'one.html'); self.step('six')['open'] = [{'label': '本机', 'href': 'img/06-六片.png'}, {'label': '网页', 'href': 'https://example.com/v1'}]
        r = self.build('--single', o); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); s = open(o, encoding='utf-8').read()
        self.assertNotIn('黑板最省事，图标最整齐', s); self.assertNotIn('"本机"', s); self.assertIn('https://example.com/v1', s); self.assertFalse(re.search(r'(src|href)="(?!data:|#)[^"\']+\.(js|css|png|jpg)"', s))
    def test_单文件有本机路径就停(self):
        o = os.path.join(self.d, 'one.html'); self.step('six')['summary'] = '稿子在 /Users' + '/someone/a.png'; r = self.build('--single', o)
        self.assertNotEqual(r.returncode, 0); self.assertIn('本机路径', r.stdout); self.assertFalse(os.path.exists(o))
    def test_init不覆盖(self):
        d = os.path.join(self.d, 'n'); self.assertEqual(run('build.py', '--init', d).returncode, 0); self.assertNotEqual(run('build.py', '--init', d).returncode, 0)
    def test_提取(self):
        U = lambda t, x, **k: dict(type='user', timestamp=t, message=dict(content=x), **k); A = lambda t, c: dict(type='assistant', timestamp=t, message=dict(content=c))
        rows = [U('2026-01-02T03:00:00Z', '第一句<system-reminder>不要</system-reminder>'), dict(type='queue-operation', operation='enqueue', timestamp='2026-01-02T03:01:00Z', content='排队的话'), U('2026-01-02T03:01:20Z', '排队的话'),
                U('2026-01-02T04:00:00Z', '第一句'), U('2026-01-02T04:01:00Z', '子任务', isSidechain=True), U('2026-01-02T04:02:00Z', '<task-notification>x</task-notification>'),
                A('2026-01-02T04:03:00Z', [dict(type='text', text='看 [图](/Users' + '/someone/a.png)，写信到 a@' + 'b.com，在 /Users' + '/someone/k/稿.png')]), A('2026-01-02T04:04:00Z', [dict(type='tool_use', name='mcp__x__post_message', input=dict(text='发出去的话'))])]
        f = os.path.join(self.d, 's.jsonl'); open(f, 'w', encoding='utf-8').write('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n坏的一行\n'); o = os.path.join(self.d, 'o.json')
        r = run('extract.py', f, '-o', o, '--tool', 'post_message'); self.assertEqual(r.returncode, 0, r.stderr); x = json.load(open(o, encoding='utf-8'))
        self.assertEqual([i['text'] for i in x if i['who'] == 'me'], ['第一句', '排队的话', '第一句']); p = ' '.join(i['text'] for i in x if i['who'] == 'partner')
        self.assertIn('发出去的话', p); self.assertNotIn('b.com', p); self.assertNotIn('/k/', p); self.assertIn('稿.png', p)
        self.assertEqual(run('extract.py', f, '-o', o).returncode, 0); self.assertNotIn('发出去的话', open(o, encoding='utf-8').read())
    def test_提取另外两种会话(self):
        C = lambda t, role, *x: dict(timestamp=t, type='response_item', payload=dict(type='message', role=role, content=[dict(type='input_text' if role != 'assistant' else 'output_text', text=i) for i in x]))
        G = lambda t, k, x: dict(created_at=t, type=k, source='', content=x)
        for rows in ([C('2026-01-02T03:00:00Z', 'user', '# AGENTS.md instructions for x', '<environment_context>x</environment_context>'), C('2026-01-02T03:01:00Z', 'user', '做一块牌子'), C('2026-01-02T03:01:30Z', 'developer', '规则'), C('2026-01-02T03:02:00Z', 'assistant', '做好了')],
                     [G('2026-01-02T03:01:00Z', 'USER_INPUT', '<USER_REQUEST>\n做一块牌子\n</USER_REQUEST>\n<ADDITIONAL_METADATA>x</ADDITIONAL_METADATA>'), G('2026-01-02T03:01:30Z', 'GENERIC', 'OK'), G('2026-01-02T03:01:40Z', 'SYSTEM_MESSAGE', 'x'), G('2026-01-02T03:02:00Z', 'PLANNER_RESPONSE', '做好了')]):
            f = os.path.join(self.d, 's.jsonl'); o = os.path.join(self.d, 'o.json')
            with open(f, 'w', encoding='utf-8') as h: h.write('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows))
            r = run('extract.py', f, '-o', o); self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual([(i['who'], i['text']) for i in json.load(open(o, encoding='utf-8'))], [('me', '做一块牌子'), ('partner', '做好了')])
if __name__ == '__main__': unittest.main(warnings="ignore")
