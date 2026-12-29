# design-process

一个给 AI 编程助手用的技能（Agent Skill）：把一个设计项目「是怎么做出来的」整理成一页能从头滚到尾的网页。

![页面开头](docs/top.png)

每一步有一句说明、当时的原话、当时的图、还能打开的旧版本。左侧一条线标出哪一步留到了现在，哪些岔出去又停掉了。

![中间的几步](docs/steps.png)

上面是仓库里的虚构示例，一块面包店招牌的诞生过程。

## 和一般的过程总结有什么不同

- **原话是真的。** 引用要能在对话记录里逐字找到，多一个字、把对方的话算成你说的，都会报错，不生成。
- **停掉的也在。** 被否的方案和当时的理由照实留着。
- **能接着用。** 看到想要的旧方案，圈出来，一键复制给 AI 继续做。
- **能发给别人。** 导出一个 HTML 文件，双击就能看。导出时不带对话记录，发现本机路径、邮箱、密钥会停下来。

## 安装

需要 Python 3.9 以上和 Pillow：

```bash
python3 -m pip install Pillow
```

```bash
# Claude Code
git clone https://github.com/championwang00/design-process ~/.claude/skills/design-process

# Codex
git clone https://github.com/championwang00/design-process ~/.codex/skills/design-process

# Antigravity
git clone https://github.com/championwang00/design-process ~/.gemini/config/skills/design-process
```

其他工具放到它自己的技能目录即可。几个工具一起用时，克隆一份，其余的用软链接指过去。

## 使用

对助手说「把这个项目的设计过程整理成一页」，或者「把今天改的更新到过程页里」。

也可以自己跑：

```bash
# 找到是哪一次会话，取出对话（Claude Code、Codex、Antigravity 都行）
python3 scripts/extract.py --find 项目里的一个词
python3 scripts/extract.py 会话.jsonl -o dialog.json

# 放一份空的 process.json，照着填
python3 scripts/build.py --init .

# 生成页面；导出能发给别人的单文件
python3 scripts/build.py process.json
python3 scripts/build.py process.json --single 过程.html

# 用浏览器检查图、链接、手机宽度（需要 Playwright）
node scripts/check.cjs design-process/index.html 截图
```

其他工具的对话记录，按 `scripts/extract.py` 开头写的格式整理成 `dialog.json` 就能用。

想先看效果：

```bash
python3 scripts/build.py examples/bakery/process.json
```

然后打开 `examples/bakery/design-process/index.html`。

## 注意

- 生成的 `log.js` 是完整对话，页面上能搜。这份只留给自己，发给别人用 `--single`。
- 脚本只认得路径、邮箱和常见密钥的样子，认不出「不该公开的话」。发出去之前，请把页面上的原话读一遍。
- 页面文字有中文和英文（`meta.lang` 设 `en`），技能说明是中文。

## 文件

| | |
| --- | --- |
| `SKILL.md` | 给助手看的规程 |
| `references/writing.md` | 怎么挑步骤、怎么写 |
| `references/format.md` | `process.json` 的字段 |
| `scripts/` | 提取对话、生成页面、浏览器检查 |
| `viewer/` | 页面模板 |
| `examples/` | 虚构示例 |
| `tests/` | `python3 tests/run_tests.py` |

## English

An Agent Skill that turns a design project's history into one scrollable page: what happened at each step, what was actually said, the images from that moment, and a branch line showing what stayed and what was dropped. Quotes are checked word for word against the real conversation, and the build fails if they don't match. `--single` exports one HTML file you can send to anyone, without the conversation log. Set `meta.lang` to `en` for an English page.

## 许可

[MIT](LICENSE)
