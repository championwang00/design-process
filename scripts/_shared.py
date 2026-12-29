"""几个脚本共用的：状态、固定文字、隐私检查。"""
import re
STATUS = ('use', 'base', 'keep', 'stop', 'ref')
VIDEO = ('.mp4', '.mov', '.webm')
plain = lambda s: re.sub(r'\s|\*\*|`', '', s)

PRIVATE = [(r'(?:/Users|/home)/[^/\s"\'<>]+|[A-Z]:\\\\?Users\\\\?[^\\\s"]+', '本机路径'), (r'[\w.+-]+@[\w-]+\.[\w.]{2,}', '邮箱'),
           (r'\b(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{16,}|\bsk-[A-Za-z0-9_-]{16,}|\bAKIA[A-Z0-9]{12,}|\bxox[abp]-[\w-]{10,}|\bBearer [\w.-]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY', '密钥')]
def find_private(t):
    out = []
    for p, name in PRIVATE:
        for m in list(re.finditer(p, t))[:4]: out.append(f'{name} {m[0][:6]}…（前文：{t[max(0, m.start()-16):m.start()]!r}）')
    return out

TEXT = {
 'zh': dict(page='设计过程', tagline='是怎么做出来的', me='我', flow='过程', log='全部对话', only='只看留下来的', onlyShort='留下来的', pick='挑选', top='回到开头', views='看法', chapters='章节',
   status=dict(use='在用', base='后来改进了', keep='留着备用', stop='停掉', ref='参考'), score='评审', openLog='看当时的完整对话', sep='、', comma='，', quote=['「', '」'], enlarge='看大图', enlarged='看大图', close='关闭',
   pickImage='选这张', pickStep='选这一步', picked='选了 {n} 个', pickHint='点圆圈来选', copyHead='用这几个：', copied='已复制', copy='复制给 AI', copyManual='复制下面这段', clear='清空', more='展开', less='收起', count='{n} 条', search='搜一句当时说过的话',
   lead='从 {from} 到 {to}', leadSaid='，说了 {n} 句话', leadSteps='，走过 {n} 步，停掉 {s} 步。', leadTail='往下滚就是全过程。', foot='引用都摘自当时的对话。', **{'from': '来自'}),
 'en': dict(page='Design process', tagline=': how it was made', me='Me', flow='Process', log='Conversation', only='Only what stayed', onlyShort='Stayed', pick='Pick', top='Back to top', views='Views', chapters='Chapters',
   status=dict(use='In use', base='Improved later', keep='Kept in reserve', stop='Stopped', ref='Reference'), score='Review', openLog='Read the conversation at that point', sep=', ', comma=', ', quote=['“', '”'], enlarge='Enlarge', enlarged='Enlarged image', close='Close',
   pickImage='Pick this image', pickStep='Pick this step', picked='{n} picked', pickHint='Tap a circle to pick', copyHead='Use these:', copied='Copied', copy='Copy for AI', copyManual='Copy the text below', clear='Clear', more='More', less='Less', count='{n} messages', search='Search what was said',
   lead='From {from} to {to}', leadSaid=': {n} messages', leadSteps=', {n} steps, {s} of them stopped.', leadTail='Scroll down for the whole story.', foot='Quotes are taken from the conversation at the time.', **{'from': 'From'}),
}
