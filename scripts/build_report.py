#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
外部审核应对手册生成器
读入结构化结果 JSON，生成 MD 文档 + 精美网页版 HTML（主色 #C8102E）。

用法：
  python build_report.py --input result.json --md-out handbook.md --html-out handbook.html
  python build_report.py                      # 使用内置演示数据，输出到 ./output/

输入 JSON 结构：
{
  "meta": {"audit_type":"监督审核","standard":"IATF16949:2016","date":"2026-05-12","scope":"QMS全范围"},
  "checklist": [{"phase":"审核前1个月","task":"收集过程绩效数据","owner":"质量部","status":"待办"}],
  "mock_qa": [{"dept":"体系部","question":"如何证明你们开展了内审？","answer":"提供年度内审方案、检查表、不符合项及整改闭环记录。","intent":"验证内审真实有效"}]
}
"""
import argparse
import json
import os
import sys
import html
from datetime import datetime

MAIN = "#C8102E"  # 主色


def esc(s):
    return html.escape(str(s), quote=True)


def load_result(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ----------------------------- 内置演示数据 -----------------------------
DEMO = {
    "meta": {
        "audit_type": "监督审核（第三方，演示数据，待企业补充）",
        "standard": "IATF16949:2016",
        "date": "2026-05-12",
        "scope": "QMS 全范围及制造过程"
    },
    "checklist": [
        {"phase": "审核前3个月", "task": "体系文件自查并更新过期文件", "owner": "体系部", "status": "进行中"},
        {"phase": "审核前3个月", "task": "完成内审并关闭不符合项", "owner": "内审组", "status": "待办"},
        {"phase": "审核前3个月", "task": "召开管理评审并输出报告", "owner": "管代", "status": "待办"},
        {"phase": "审核前1个月", "task": "汇总过程绩效（Cpk/不良率/交付）", "owner": "质量部", "status": "待办"},
        {"phase": "审核前1个月", "task": "整理顾客投诉8D与PPAP记录", "owner": "项目/采购", "status": "待办"},
        {"phase": "审核前1周", "task": "现场5S整理与文件柜备查", "owner": "生产/仓储", "status": "待办"},
        {"phase": "审核前1周", "task": "确定陪同与记录人员分工", "owner": "体系部", "status": "待办"},
        {"phase": "审核当天", "task": "首末次会议签到与记录", "owner": "体系部", "status": "待办"}
    ],
    "mock_qa": [
        {"dept": "体系部", "question": "如何证明你们开展了内部审核？",
         "answer": "提供年度内审方案、检查表、不符合项报告及整改闭环记录，说明三类审核（体系/过程/产品）覆盖情况。",
         "intent": "验证内审真实有效、覆盖充分"},
        {"dept": "生产部", "question": "员工如何知道按什么标准作业？",
         "answer": "工位悬挂现行受控SOP，上岗前完成培训并签字；更改时通过文件控制换发。",
         "intent": "验证作业指导受控与能力"},
        {"dept": "质量部", "question": "出现不合格品怎么处理？",
         "answer": "按不合格控制程序标识隔离、评审处置（返工/返修/让步），必要时启动纠正措施并横向展开。",
         "intent": "验证不合格控制与纠正措施"},
        {"dept": "采购部", "question": "如何控制供应商质量？",
         "answer": "按供应商管理程序分级、准入、绩效监控；关键件要求PPAP，定期现场/文件审核。",
         "intent": "验证外部供方控制"}
    ]
}


# ----------------------------- MD 生成 -----------------------------
def build_md(r):
    L = []
    m = r.get("meta", {})
    L.append("# 外部审核应对手册\n")
    L.append("## 一、审核基本信息\n")
    L.append(f"- 审核类型：{m.get('audit_type','')}")
    L.append(f"- 审核标准：{m.get('standard','')}")
    L.append(f"- 预计日期：{m.get('date','')}")
    L.append(f"- 审核范围：{m.get('scope','')}")
    L.append("")
    L.append("## 二、分阶段准备清单\n")
    L.append("| 阶段 | 准备任务 | 责任部门 | 状态 |")
    L.append("|------|----------|----------|------|")
    for c in r.get("checklist", []) or []:
        L.append(f"| {c.get('phase','')} | {c.get('task','')} | {c.get('owner','')} | {c.get('status','')} |")
    L.append("")
    L.append("## 三、分部门模拟问答\n")
    for q in r.get("mock_qa", []) or []:
        L.append(f"### 〔{q.get('dept','')}〕")
        L.append(f"- **审核员可能问**：{q.get('question','')}")
        L.append(f"- **审核意图**：{q.get('intent','')}")
        L.append(f"- **建议口径**：{q.get('answer','')} 〔建议口径，最终以企业实际为准〕")
        L.append("")
    L.append("## 四、现场应对要点\n")
    L.append("- 首次会议：准时参加、核对范围与计划，疑问当场提出。")
    L.append("- 现场审核：陪同紧跟但不过度护短；要记录立刻提供；结论先行+证据支撑。")
    L.append("- 末次会议：认真听取、不当场争辩，异议会后申诉。")
    L.append("- 不符合项：分类（严重/一般/观察）+ 时限整改，衔接内审整改台账。")
    L.append("")
    L.append(f"> 报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')} ｜ 主色 {MAIN}")
    return "\n".join(L)


# ----------------------------- HTML 生成 -----------------------------
CSS = """
:root{ --main:%s; --bg:#f7f8fa; --card:#fff; --ink:#1f2937; --muted:#6b7280; --line:#e5e7eb; }
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.7;padding:32px}
.wrap{max-width:1100px;margin:0 auto}
header{text-align:center;padding:30px 0 20px;border-bottom:3px solid var(--main);margin-bottom:28px}
header h1{font-size:27px;letter-spacing:1px}
header .meta{color:var(--muted);font-size:14px;margin-top:10px}
.sec{background:var(--card);border-radius:14px;padding:24px;box-shadow:0 4px 16px rgba(0,0,0,.06);margin-bottom:26px}
.sec h2{font-size:21px;margin-bottom:16px;border-left:5px solid var(--main);padding-left:12px}
table{width:100%%;border-collapse:collapse;font-size:14px}
th,td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}
th{background:#fef2f4;color:var(--main);font-weight:700}
tr:nth-child(even){background:#fafafa}
.qcard{border-radius:10px;padding:16px 18px;background:#fef2f4;border-left:5px solid var(--main);margin-bottom:14px}
.qcard .dept{font-weight:700;color:var(--main)}
.qcard .q{margin:6px 0;font-weight:600}
.qcard .a{font-size:14px;color:#374151}
.tag{display:inline-block;font-size:12px;color:var(--main);background:#fde8ec;border-radius:6px;padding:1px 8px;margin-left:6px}
footer{text-align:center;color:var(--muted);font-size:12px;margin-top:20px}
""" % MAIN


def build_html(r):
    m = r.get("meta", {})
    chk_rows = "".join(
        f"<tr><td>{esc(c.get('phase',''))}</td><td>{esc(c.get('task',''))}</td>"
        f"<td>{esc(c.get('owner',''))}</td><td>{esc(c.get('status',''))}</td></tr>"
        for c in r.get("checklist", []) or [])
    qa_html = ""
    for q in r.get("mock_qa", []) or []:
        qa_html += (f'<div class="qcard"><div class="dept">〔{esc(q.get("dept",""))}〕'
                    f'<span class="tag">模拟问答</span></div>'
                    f'<div class="q">审核员可能问：{esc(q.get("question",""))}</div>'
                    f'<div class="a"><b>审核意图：</b>{esc(q.get("intent",""))}</div>'
                    f'<div class="a"><b>建议口径：</b>{esc(q.get("answer",""))} 〔建议口径，最终以企业实际为准〕</div></div>')

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>外部审核应对手册 · {esc(m.get('standard',''))}</title>
<style>{CSS}</style></head>
<body><div class="wrap">
<header>
  <h1>外部审核应对手册</h1>
  <div class="meta">类型：{esc(m.get('audit_type',''))} ｜ 标准：{esc(m.get('standard',''))} ｜ 范围：{esc(m.get('scope',''))}</div>
  <div class="meta">预计日期：{esc(m.get('date',''))}</div>
</header>

<section class="sec">
  <h2>一、分阶段准备清单</h2>
  <table><thead><tr><th>阶段</th><th>准备任务</th><th>责任部门</th><th>状态</th></tr></thead>
  <tbody>{chk_rows}</tbody></table>
</section>

<section class="sec">
  <h2>二、分部门模拟问答</h2>
  {qa_html}
</section>

<section class="sec">
  <h2>三、现场应对要点</h2>
  <ul style="font-size:14px;padding-left:20px;line-height:2">
    <li>首次会议：准时参加、核对范围与计划，疑问当场提出。</li>
    <li>现场审核：陪同紧跟但不过度护短；要记录立刻提供；结论先行+证据支撑。</li>
    <li>末次会议：认真听取、不当场争辩，异议会后申诉。</li>
    <li>不符合项：分类（严重/一般/观察）+ 时限整改，衔接内审整改台账。</li>
  </ul>
</section>

<footer>本报告由 外部审核应对技能 生成 · {datetime.now().strftime('%Y-%m-%d %H:%M')} · 主色 {MAIN}</footer>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser(description="外部审核应对手册生成器")
    ap.add_argument("--input", help="结构化结果 JSON 路径（缺省使用内置演示数据）")
    ap.add_argument("--md-out", help="输出 MD 路径")
    ap.add_argument("--html-out", help="输出 HTML 路径")
    args = ap.parse_args()

    if args.input:
        try:
            r = load_result(args.input)
        except Exception as e:
            sys.stderr.write(f"读取输入失败：{e}\n")
            sys.exit(1)
    else:
        r = DEMO
        sys.stderr.write("未指定 --input，使用内置演示数据。\n")

    if not args.md_out and not args.html_out:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
        os.makedirs(out_dir, exist_ok=True)
        args.md_out = os.path.join(out_dir, "response_handbook.md")
        args.html_out = os.path.join(out_dir, "response_handbook.html")

    if args.md_out:
        with open(args.md_out, "w", encoding="utf-8") as f:
            f.write(build_md(r))
        sys.stderr.write(f"MD 已生成：{args.md_out}\n")
    if args.html_out:
        with open(args.html_out, "w", encoding="utf-8") as f:
            f.write(build_html(r))
        sys.stderr.write(f"HTML 已生成：{args.html_out}\n")


if __name__ == "__main__":
    main()
