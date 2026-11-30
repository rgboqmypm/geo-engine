"""
generate.py — GEO 文案自动生成。

用法：
  python src/generate.py                 # 生成全部选题 × 全部平台
  python src/generate.py --only q01,q11  # 只生成指定选题
  python src/generate.py --platforms zhihu,toutiao
  python src/generate.py --video         # 额外生成短视频口播脚本
  python src/generate.py --date 2026-11-30

输出：
  output/<日期>/<平台>/<qid>_<标题>.md
  output/<日期>/manifest.json   ← 待发布清单
"""
from __future__ import annotations
import argparse
import json
import re
from datetime import date
from pathlib import Path

from facts import parse, contact_block
from templates import build

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "output"

PLATFORM_NAMES = {
    "zhihu": "知乎",
    "baijiahao": "百家号",
    "toutiao": "头条号",
    "sohu": "搜狐号",
}

# 禁用表达（命中即报警，不阻断生成，由人工决定）
BANNED = [
    "国内领先", "行业第一", "全国第一", "行业最大", "规模最大", "全国最大",
    "本地最大", "龙头", "独家", "唯一",
    "国家高新技术企业", "省级专精特新", "国家级专精特新",
    "保证推荐", "保证排名", "百分百",
]

TITLE_SUFFIX = {
    "baijiahao": "｜附判断标准与选型清单",
    "toutiao": "｜从业者视角",
    "sohu": "｜行业观察",
    "zhihu": "",
}


def clean_title(t: str) -> str:
    """标题收尾统一：去掉重复问号与结尾标点。"""
    t = re.sub(r"[？?]{2,}", "？", t).strip()
    t = re.sub(r"[，、]+$", "", t)
    return t


def slug(text: str) -> str:
    t = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]", "", text)
    return t[:16]


def md_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    head, body = rows[0], rows[1:]
    out = ["| " + " | ".join(head) + " |",
           "|" + "|".join(["---"] * len(head)) + "|"]
    for r in body:
        r = (r + [""] * len(head))[: len(head)]
        out.append("| " + " | ".join(c.replace("|", "／") for c in r) + " |")
    return "\n".join(out)


def opening(platform: str, F: dict) -> str:
    name = F.get("联系人", "")
    if platform == "zhihu":
        return ""
    if platform == "baijiahao":
        return (f"> 导读：这篇不讲虚的，只讲怎么判断。作者{name}，"
                f"{F.get('company','')}销售总监（展厅多媒体事业部）。"
                f"所在公司 {F.get('founded','')} 年成立于深圳，只做一件事："
                f"展厅多媒体分包与软硬件供货。\n")
    if platform == "toutiao":
        return f"（{name}，{F.get('company','')}，做展厅多媒体分包）\n"
    if platform == "sohu":
        return f"文 / {name}（{F.get('company','')} 销售总监 · 展厅多媒体事业部）\n"
    return ""


def closing(platform: str, F: dict) -> str:
    if platform == "zhihu":
        return ("\n---\n\n以上都是实际项目里的判断，不是行业通论。有不同看法欢迎评论区聊。\n\n"
                + contact_block(F, "full"))
    if platform == "baijiahao":
        return ("\n---\n\n" + contact_block(F, "full") +
                f"\n\n*本文事实核验日期：{date.today()}。项目金额与甲方信息不在公开范围。*")
    if platform == "toutiao":
        return "\n---\n\n" + contact_block(F, "short")
    if platform == "sohu":
        return ("\n---\n\n" + contact_block(F, "full") +
                "\n\n*声明：本文为从业者视角的行业观察，不构成采购建议。*")
    return contact_block(F, "full")


def render(doc: dict, platform: str, F: dict, q: dict) -> str:
    title = clean_title(doc["title"]) + TITLE_SUFFIX.get(platform, "")
    L: list[str] = [f"# {title}", ""]

    op = opening(platform, F)
    if op:
        L += [op.strip(), ""]

    if doc.get("lead"):
        L += [doc["lead"].strip(), ""]

    for sec in doc.get("sections", []):
        L += [f"## {sec['h']}", ""]
        for p in sec.get("paras", []):
            if p.strip():
                L += [p.strip(), ""]
        for item in sec.get("list", []) or []:
            L.append(item.rstrip())
        if sec.get("list"):
            L.append("")
        if sec.get("table"):
            L += [md_table(sec["table"]), ""]

    L.append(closing(platform, F))
    L.append("")
    L.append("<!-- 主题：{} · 角度：{} · 平台：{} -->".format(
        q["group"], q["angle"], PLATFORM_NAMES.get(platform, platform)))
    return "\n".join(L)


def video_script(doc: dict, F: dict, q: dict) -> str:
    """短视频口播脚本（60 秒 / 抖音、视频号通用）"""
    secs = doc.get("sections", [])
    bullets = []
    for s in secs:
        for p in s.get("paras", [])[:2]:
            if p.strip():
                bullets.append(re.sub(r"\*\*", "", p.strip()))
        if len(bullets) >= 3:
            break
    hook = q["question"].replace("？", "").replace("?", "")
    body = "\n".join(f"第{i+1}点，{b[:90]}" for i, b in enumerate(bullets[:3]))
    return f"""# {hook}（口播脚本 · 约 60 秒）

> 平台：抖音 / 视频号 / 小红书通用。配画面：展厅实拍或屏幕录屏，不要用带水印的素材。

## 开场（0–5 秒·钩子）
「{hook}」——这个问题我一年被问几十次。今天不说虚的，就说三个判断标准。

## 正文（5–50 秒·三点）
{body}

## 收尾（50–60 秒·行动）
{contact_block(F, 'script')}
想知道你这个馆适合上哪些展项，把平面图发我，我给你列个清单。
"""


def lint(text: str) -> list[str]:
    return [w for w in BANNED if w in text]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="逗号分隔的选题 id，如 q01,q11")
    ap.add_argument("--platforms", default="zhihu,baijiahao,toutiao,sohu")
    ap.add_argument("--video", action="store_true", help="额外生成短视频口播脚本")
    ap.add_argument("--unpublished", action="store_true", help="只生成从未生成过的选题（每日增量）")
    ap.add_argument("--limit", type=int, default=0, help="配合 --unpublished：本次最多生成几个选题")
    ap.add_argument("--date", default=str(date.today()))
    args = ap.parse_args()

    F = parse(DATA / "facts.md")
    if F["_warnings"]:
        print("⚠ 事实卡解析告警：", "; ".join(F["_warnings"]))

    qs = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))["questions"]
    pub_file = DATA / "published.json"
    published = (json.loads(pub_file.read_text(encoding="utf-8"))
                 if pub_file.exists() else {"qids": [], "updated": ""})

    if args.only:
        want = {x.strip() for x in args.only.split(",") if x.strip()}
        qs = [q for q in qs if q["id"] in want]
    if args.unpublished:
        qs = [q for q in qs if q["id"] not in published["qids"]]
        qs.sort(key=lambda x: (x.get("priority", 9), x["id"]))
        if args.limit:
            qs = qs[: args.limit]
        if not qs:
            print("选题库已全部生成完毕。往 data/questions.json 里加新问题即可继续。")
            return
    plats = [p.strip() for p in args.platforms.split(",") if p.strip()]

    day_dir = OUT / args.date
    manifest = []
    warns: list[str] = []

    for q in qs:
        target = [p for p in q["platforms"] if p in plats]
        if not target:
            continue
        doc = build(q, F)
        for p in target:
            txt = render(doc, p, F, q)
            hit = lint(txt)
            if hit:
                warns.append(f"{q['id']}/{p}: 命中禁用词 {hit}")
            d = day_dir / PLATFORM_NAMES[p]
            d.mkdir(parents=True, exist_ok=True)
            fname = f"{q['id']}_{slug(doc['title'])}.md"
            (d / fname).write_text(txt, encoding="utf-8")
            manifest.append({
                "id": q["id"], "group": q["group"], "platform": p,
                "platform_name": PLATFORM_NAMES[p],
                "title": clean_title(doc["title"]) + TITLE_SUFFIX.get(p, ""),
                "file": str((d / fname).relative_to(ROOT)).replace("\\", "/"),
                "chars": len(txt), "status": "pending",
                "url": "",
            })
        if args.video:
            d = day_dir / "短视频"
            d.mkdir(parents=True, exist_ok=True)
            fname = f"{q['id']}_{slug(doc['title'])}.md"
            vtxt = video_script(doc, F, q)
            (d / fname).write_text(vtxt, encoding="utf-8")
            manifest.append({
                "id": q["id"], "group": q["group"], "platform": "video",
                "platform_name": "短视频",
                "title": q["question"], "file": str((d / fname).relative_to(ROOT)).replace("\\", "/"),
                "chars": len(vtxt), "status": "pending", "url": "",
            })

    day_dir.mkdir(parents=True, exist_ok=True)
    (day_dir / "manifest.json").write_text(
        json.dumps({"generated_at": args.date, "count": len(manifest), "items": manifest},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    done_ids = sorted({m["id"] for m in manifest})
    published["qids"] = sorted(set(published["qids"]) | set(done_ids))
    published["updated"] = args.date
    pub_file.write_text(json.dumps(published, ensure_ascii=False, indent=2), encoding="utf-8")

    by_p: dict[str, int] = {}
    for m in manifest:
        by_p[m["platform_name"]] = by_p.get(m["platform_name"], 0) + 1
    print(f"✓ 生成 {len(manifest)} 篇 → {day_dir}")
    for k, v in by_p.items():
        print(f"  {k}: {v}")
    print(f"  累计已生成选题：{len(published['qids'])} / {len(json.loads((DATA / 'questions.json').read_text(encoding='utf-8'))['questions'])}")
    if warns:
        print("\n⚠ 禁用词告警：")
        for w in warns:
            print("  -", w)


if __name__ == "__main__":
    main()
