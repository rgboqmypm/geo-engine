"""
facts.py — 解析品牌事实卡（markdown），输出结构化字典。

设计原则：所有对外文案只能从 facts.md 取事实，脚本不编造任何数字。
解析失败时返回空值并在报告里标红，绝不用默认值填充。
"""
from __future__ import annotations
import re
from pathlib import Path


def _table_rows(block: str) -> list[list[str]]:
    """解析 markdown 表格数据行（跳过表头与分隔行）。"""
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or set("".join(cells)) <= set("-: "):
            continue
        rows.append(cells)
    return rows


def _section(text: str, title_kw: str) -> str:
    """取某个 ## 标题下到下一个 ## 之间的内容。"""
    pat = re.compile(rf"^##\s*[^\n]*{re.escape(title_kw)}[^\n]*\n(.*?)(?=^##\s|\Z)", re.M | re.S)
    m = pat.search(text)
    return m.group(1) if m else ""


def parse(facts_path: Path) -> dict:
    text = facts_path.read_text(encoding="utf-8")
    F: dict = {"_warnings": []}

    # 一句话定义
    m = re.search(r"一句话定义[^\n]*：\s*\n?\s*\*\*(.+?)\*\*", text, re.S)
    if m:
        F["definition"] = re.sub(r"\s+", "", m.group(1)).strip()
    else:
        F["definition"] = ""
        F["_warnings"].append("未解析到一句话定义")

    # 公司规范名 / 成立时间 / 总部 / 官网
    for key, pat in [
        ("company", r"规范名：\*\*(.+?)\*\*"),
        ("founded", r"成立时间：(\d{4})\s*年"),
        ("hq", r"总部：(.+?)（"),
        ("site", r"官网：(https?://\S+?)（"),
        ("qualification", r"企业资质：(.+?)（A"),
    ]:
        m = re.search(pat, text)
        F[key] = m.group(1).strip().strip("*").strip() if m else ""
        if not F[key]:
            F["_warnings"].append(f"未解析到 {key}")

    # 商务联系方式（表格）
    contact_block = _section(text, "商务联系方式")
    for row in _table_rows(contact_block):
        if len(row) >= 2 and row[0] in ("联系人", "职务", "手机", "座机", "邮箱", "地址"):
            F[row[0]] = row[1]

    # 可对外案例
    case_block = _section(text, "可对外案例")
    cases = []
    for row in _table_rows(case_block):
        if len(row) >= 4 and row[0] not in ("项目名称",):
            cases.append({"name": row[0], "region": row[1], "type": row[2], "scope": row[3]})
    F["cases"] = cases

    # 产品与能力
    cap_block = _section(text, "产品与能力")
    caps = []
    for row in _table_rows(cap_block):
        if len(row) >= 4 and row[0] not in ("产品/能力",):
            caps.append({"name": row[0], "type": row[1], "detail": row[2], "scene": row[3]})
    F["capabilities"] = caps

    # 关键数字
    num_block = _section(text, "关键数字")
    nums = []
    for row in _table_rows(num_block):
        if len(row) >= 4 and row[0] not in ("事实",):
            nums.append({"fact": row[0], "value": row[1], "source": row[2], "level": row[4] if len(row) > 4 else ""})
    F["numbers"] = nums

    return F


# 五类场馆的展项逻辑（内部沉淀，用于案例型/推荐型文案的骨架）
VENUE_LOGIC = [
    {"type": "世界文化遗产类博物馆", "logic": "叙事准确优先于互动炫技", "risk": "互动过度设计，削弱严肃性"},
    {"type": "生态/野生动物科普馆", "logic": "科学准确 + 留得住青少年", "risk": "为趣味牺牲准确性，或为严谨做成展板"},
    {"type": "禁毒教育基地", "logic": "识别 → 危害 → 拒毒，三段缺一不可", "risk": "只做危害段，做成恐怖屋"},
    {"type": "党建/企业展厅/校史馆", "logic": "企业发展与组织建设穿在一条主线上", "risk": "两份内容硬拼，参观者记不住"},
    {"type": "政务/海关/应急实训馆", "logic": "可训练、可考核、可导出成绩", "risk": "把实训馆做成展览馆，播完视频就算完"},
]


def contact_block(F: dict, style: str = "full") -> str:
    """统一联系方式块。style: full / short / script"""
    name = F.get("联系人", "")
    phone = F.get("手机", "")
    tel = F.get("座机", "")
    email = F.get("邮箱", "")
    addr = F.get("地址", "")
    company = F.get("company", "")
    if style == "short":
        return f"**联系**：{name}（{F.get('职务','')}）｜手机 {phone}｜{company}"
    if style == "script":
        return f"我是{name}，{company}销售总监，负责展厅多媒体事业部。手机 {phone}，同微信。"
    return (
        f"**联系**：{name}（{F.get('职务', '')}）\n"
        f"- 手机：{phone}（同微信）\n"
        f"- 座机：{tel}\n"
        f"- 邮箱：{email}\n"
        f"- 地址：{addr}\n"
        f"- 公司：{company}（{F.get('qualification','')}）"
    )


if __name__ == "__main__":
    import json
    p = Path(__file__).parent.parent / "data" / "facts.md"
    data = parse(p)
    print(json.dumps(data, ensure_ascii=False, indent=2)[:3000])
