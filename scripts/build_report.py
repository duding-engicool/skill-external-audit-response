#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""外部审核迎检文档生成器（txt + md）。

用法：
  python build_report.py --input info.json --out-dir .

info.json 字段（均可选，缺失用默认值）：
  audit_nature   审核性质
  industry       所属行业
  criteria       审核准则
  extra_notes    用户补充情况（可选）
所有产物写入 --out-dir（默认当前工作目录）。仅用标准库。
"""
import argparse
import json
import os
import datetime


def _g(d, k, default="待补充"):
    v = d.get(k)
    return v if v not in (None, "", [], {}) else default


CHECK_TABLE = [
    ("文件资料（必核）", "体系文件为有效版本，无过期，加盖受控章", "过期文件回收封存"),
    ("文件资料（必核）", "内审、管理评审记录完整，整改闭环", "签字齐全，日期连贯"),
    ("文件资料（必核）", "计量校准证书在有效期内，台账一致", "过期证书补办，停用不合格器具"),
    ("文件资料（必核）", "进货/过程/成品检验记录齐全，签字完整", "禁止后补、伪造记录"),
    ("文件资料（必核）", "不合格处置、CAPA 报告闭环", "未闭环项立即验证"),
    ("文件资料（必核）", "相关资质证照齐全有效", "确保在有效期内"),
    ("现场环境（必核）", "物料分区（合格/待检/不合格），标识清晰", "无混放，物理隔离"),
    ("现场环境（必核）", "设备/计量贴状态标签，状态明确", "停用设备贴封条"),
    ("现场环境（必核）", "工位张贴最新作业文件、检验规范", "破损、过期文件更换"),
    ("现场环境（必核）", "应急通道畅通，消防器材完好", "清理堵塞，补充缺失器材"),
    ("现场环境（必核）", "现场整洁，工具物料定置摆放", "1 天内完成基础整改"),
    ("人员应答（必核）", "分工明确（总协调人+部门接口人）", "避免多人抢答"),
    ("人员应答（必核）", "接口人熟悉本岗流程和记录位置", "提前简单培训"),
    ("人员应答（必核）", "应答规范，不瞎猜、不夸大、不顶撞", "严禁隐瞒、造假"),
    ("行业/准则专属（按需核）", "行业/审核准则专属必查记录", "按确认信息补充核对"),
]

GENERIC_PREP = [
    "文件准备：按优先级整理（必查：有效版体系文件、内审+管评记录、资质证照、校准证书；重点：检验记录、不合格处置记录、培训记录；备查：行业/准则专属记录），随查随取；",
    "现场准备：物料分区标识、设备贴状态标签、工位贴最新作业文件、现场整洁、应急通道畅通；",
    "人员准备：指定总协调人和部门接口人，应答遵循「文件→操作→记录」，不瞎猜、不造假。",
]

DIFF_PREP = {
    "nature": "按审核性质：客户审核侧重客户要求相关记录，第三方审核侧重文实一致，内审侧重整改闭环；",
    "industry": "按行业：补充各行业专属必查记录（如汽车行业五大工具、食品行业留样记录）；",
    "criteria": "按审核准则：聚焦准则核心条款，补充对应必查文件和操作要求。",
}

NOTES = [
    "绝对红线：不造假、不补记录、不隐瞒问题，不触碰文实严重不符、计量过期等违规项（直接影响审核结果）；",
    "实操细节：资料 5 分钟内调取，专人陪同应答，不符合项仅确认事实，不现场争执；",
    "应急处理：应答不上协调专人，缺失记录坦诚说明并承诺整改，当场可整改项立即补齐。",
]


def build_md(d):
    nature = _g(d, "audit_nature")
    industry = _g(d, "industry")
    criteria = _g(d, "criteria")
    extra = _g(d, "extra_notes", "")

    # 差异化补充
    diff = []
    if nature != "待补充":
        diff.append(f"- {DIFF_PREP['nature']}（本次：{nature}）")
    if industry != "待补充":
        diff.append(f"- {DIFF_PREP['industry']}（本次：{industry}）")
    if criteria != "待补充":
        diff.append(f"- {DIFF_PREP['criteria']}（本次：{criteria}）")
    if not diff:
        diff = ["- " + DIFF_PREP["nature"], "- " + DIFF_PREP["industry"], "- " + DIFF_PREP["criteria"]]

    # 检查表
    rows = "\n".join(
        f"| {cat} | {item} |   | {remark} |" for cat, item, remark in CHECK_TABLE
    )

    advice = f"""# 迎接审核迎检建议

> 审核性质：{nature} ｜ 所属行业：{industry} ｜ 审核准则：{criteria}
{('> 补充情况：' + extra + '\n') if extra and extra != '待补充' else ''}
## 一、通用迎检建议（所有场景适配）
{chr(10).join('- ' + x for x in GENERIC_PREP)}

## 二、差异化补充（结合本次确认结果）
{chr(10).join(diff)}
"""
    table = f"""# 迎接审核检查表

| 核对类别 | 具体核对项 | 符合/不符合/不涉及 | 备注（整改要求） |
|---|---|---|---|
{rows}
"""
    notes = "# 审核应对核心注意事项\n\n" + "\n".join("- " + x for x in NOTES)
    return advice, table, notes


def md_to_txt(md: str) -> str:
    out = []
    for line in md.splitlines():
        s = line.rstrip()
        if s.startswith("# "):
            out.append(s[2:])
            out.append("=" * 40)
        elif s.startswith("## "):
            out.append(s[3:])
            out.append("-" * 36)
        elif s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            out.append(" | ".join(cells))
        elif s.startswith("- "):
            out.append(s)
        elif s.startswith(">"):
            out.append(s[2:].strip())
        else:
            out.append(s)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="外部审核迎检文档生成器")
    ap.add_argument("--input", required=True, help="信息 JSON 文件路径")
    ap.add_argument("--out-dir", default=os.getcwd(), help="输出目录，默认当前工作目录")
    args = ap.parse_args()

    with open(args.input, encoding="utf-8") as f:
        data = json.load(f)

    advice, table, notes = build_md(data)
    date = datetime.date.today().strftime("%Y%m%d")
    out_dir = args.out_dir
    os.makedirs(out_dir, exist_ok=True)

    files = {
        f"迎接审核迎检建议_{date}": advice,
        f"迎接审核检查表_{date}": table,
        f"审核应对注意事项_{date}": notes,
    }
    for name, content in files.items():
        with open(os.path.join(out_dir, name + ".md"), "w", encoding="utf-8") as f:
            f.write(content)
        with open(os.path.join(out_dir, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(md_to_txt(content))
    for name in files:
        print(f"已生成：{os.path.join(out_dir, name)}.md / .txt")


if __name__ == "__main__":
    main()
