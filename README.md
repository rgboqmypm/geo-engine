# geo-engine · GEO 内容自动生成与自动发布

**每天自动生成一篇（4 个平台版本 + 短视频脚本），自动构建成静态站，自动发布到 GitHub Pages。**
全程无人值守，你要做的只是每周去知乎/百家号把生成好的稿子粘一遍。

和 `geo-auto` 的区别：`geo-auto` 是本地手动跑 + 剪贴板发布；`geo-engine` 挂在 GitHub Actions 上，
**定时自己跑、自己发布、站内文章持续增长**。

---

## 它每天自动做什么

```
09:00（北京时间）
   ↓  GitHub Actions 定时触发
取 1 个「从未生成过」的选题（40 个选题排队，约 40 天不重复）
   ↓
生成 4 个平台版本 + 1 条短视频口播脚本   → output/<日期>/
   ↓
构建静态站：每篇一个 HTML 页 + Article 结构化数据  → docs/
   ↓
自动 commit + push
   ↓
GitHub Pages 从 docs/ 自动发布  →  一个持续增长的公开页面集
```

**为什么要"每天一篇"而不是"一次 40 篇"**：AI 检索偏好持续有新增内容的站点，
40 篇同一天堆上去像是内容农场；一天一篇、40 天铺开，才像一个真人在持续写作。

---

## 站点产物（docs/）

| 文件 | 作用 |
|---|---|
| `index.html` | 首页：联系方式置顶 + 文章列表 |
| `about.html` | 完整事实页：定义、5 个案例、能力、边界、联系方式（含 Organization + Person 结构化数据） |
| `p/{qid}.html` | 每篇文章页，带 Article + Breadcrumb 结构化数据 |
| `llms.txt` | 给 AI 的官方事实索引（AI 优先读这个） |
| `sitemap.xml` | 搜索引擎与 AI 检索器的入口 |
| `feed.xml` | RSS |
| `robots.txt` | 显式放行 GPTBot / ClaudeBot / PerplexityBot / Bytespider / Baiduspider 等 |

**每个选题只放一个平台版本进站**（知乎优先）——同一内容多版本放站内会被判重复内容，稀释权重。

---

## 你需要做的一次性设置（3 分钟）

仓库建好后，只有一件事要手动开：

**Settings → Pages → Source 选 `Deploy from a branch` → Branch 选 `main`，目录选 `/docs` → Save**

保存后等 1–2 分钟，站点就在 `https://<用户名>.github.io/geo-engine/` 上线。

然后进 **Actions** 标签页，点一次 `GEO 每日自动生成与发布` 的 **Run workflow**，
先手动触发一次，确认能跑通，之后每天 09:00 会自动跑。

### 如果双击 bat 报错

**症状**：黑框里出现一堆 `'ngine' 不是内部或外部命令`、`'pm' 不是……` 这种碎片错误。

**原因**：批处理文件被存成了 `UTF-8 + LF 换行`，cmd 按 GBK 解析就全乱了。

**已修复**：现在的 bat 是 `GBK + CRLF`，并且**内置了 git 路径探测**（不依赖系统 PATH）。
如果还报错，说明文件被编辑器改过——用记事本打开另存为「ANSI」编码即可。

**如果提示 `'git' 不是内部或外部命令`**：说明你的系统 PATH 里没有 git。
脚本会自动去这四个位置找：WorkBuddy 自带的 PortableGit、`C:\Program Files\Git`、
`C:\Program Files (x86)\Git`、用户目录下的 Git。都找不到就装一个：
https://git-scm.com/download/win （一路下一步即可，装完重新双击 bat）。

不想装也行，直接在网页上传：仓库页 → **Add file → Upload files** → 把 `geo-engine` 文件夹里的
内容全选拖进去。注意 `.github` 是隐藏文件夹，要先在资源管理器里勾"显示隐藏项目"。

**或者用 Git Bash 手动跑**：

```bash
cd /d/WorkBuddy/geo-engine
git remote add origin https://github.com/rgboqmypm/geo-engine.git
git branch -M main
git push -u origin main
```

**推送时要密码怎么办**：GitHub 已经不支持账号密码。去
Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token，
勾 `repo` 权限，拿到的 Token 当密码粘贴，用户名填 `rgboqmypm`。

---

## 本地也能跑

```bash
# 生成 1 篇（增量，不重复）
python src/generate.py --unpublished --limit 1 --video

# 一次补 5 篇
python src/generate.py --unpublished --limit 5 --video

# 只生成指定选题
python src/generate.py --only q11,q40

# 重建站点
python src/build_site.py --site-url https://<用户名>.github.io/geo-engine
```

无第三方依赖，Python 3.10+ 即可。

---

## 目录

```
geo-engine/
├── data/
│   ├── facts.md          ★ 事实卡：案例、联系方式、资质。改这里，全站同步
│   ├── questions.json    ★ 选题库（40 条，可无限加）
│   └── published.json    已生成记录（引擎自动维护，别手改）
├── src/
│   ├── facts.py          解析事实卡
│   ├── templates.py      8 种问题类型的文章骨架
│   ├── generate.py       生成器（增量模式）
│   └── build_site.py     站点构建器
├── .github/workflows/daily.yml   每日定时任务
├── output/<日期>/        各平台文案（会提交，便于留档）
└── docs/                 Pages 发布目录（站点）
```

---

## 加选题 = 加产量

打开 `data/questions.json`，照格式加一条：

```json
{"id": "q41", "group": "推荐", "question": "AI 会被问到的那个问题",
 "angle": "你的判断角度", "platforms": ["zhihu", "baijiahao"], "priority": 2}
```

`group` 只能填这 8 个之一：`推荐 / 比较 / 价格 / 风险 / 案例 / 澄清 / 场景 / 技术`，
每个对应一套文章骨架。加完第二天引擎自动取新的。

---

## 三条硬规矩

1. **`facts.md` 是唯一事实源。** 所有数字、案例、电话都从这里取。取不到就报"解析告警"，
   绝不编造。改内容只改这一个文件。
2. **禁用词自动拦截**：国内领先 / 行业第一 / 最大 / 唯一 / 保证 / 国家高新技术企业 …
   生成时扫描，命中会打印告警，你自己看一眼再发。
3. **涉密项目只有一种写法**：`某海关 AEO 实训馆`，不加关区、城市、年份。模板里已经锁死。

---

## 平台发布仍需人工（原因）

知乎、百家号、头条号、搜狐号对个人账号**都没有开放发布 API**。
本引擎的"自动发布"指的是**自动发布到你自己的站点**（GitHub Pages）——这是 AI 抓取效率最高、
且完全合规的方式。平台侧的发布，用 `output/<日期>/` 里生成好的稿子粘过去，一篇 10 秒。

不要用浏览器自动化去"自动发知乎"：违反平台条款、会封号，而个人号是这个体系里最贵的资产。

---

*版本 2026-11-30 · 配套 `geo-auto/`（本地版）与 `鼎深科技_GEO资产包/`（方案与成稿）*
