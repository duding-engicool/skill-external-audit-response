# 外部审核应对（external-audit-response）

> 主色：`#C8102E`
> 范式：混合式双版（MD + HTML），由 `scripts/build_report.py` 生成。

## 简介

面向体系经理与对接人的外部审核应对助手。覆盖认证机构第三方审核（初评/监督/复评/特殊）与客户第二方审核的迎审筹备与现场应对：分阶段准备清单、分部门模拟问答、不符合项应对建议。

## 适用角色

- 体系经理 / 体系主管：牵头迎审、资料统筹、陪同接待。
- 对接人 / 部门负责人：资料备查、现场应答、整改闭环。

## 目录结构

```
external-audit-response/
├── SKILL.md                  # 技能定义（10 节结构 + TRACE 自评）
├── README.md                 # 本文件
├── scripts/
│   └── build_report.py       # 双版应对手册生成器（MD + HTML）
└── references/
    └── clause_index.md       # 审核关注点与标准条款对应索引
```

## 快速开始

1. 调用技能，提供：审核类型（第三方/二方）、标准、预计日期、范围。
2. 获取倒推式准备清单与分部门模拟问答。
3. 运行脚本产出应对手册双版：

```bash
python scripts/build_report.py --input sample.json --md-out output/response_handbook.md --html-out output/response_handbook.html
# 或使用内置演示数据：
python scripts/build_report.py
```

## 报告双版说明

- **MD 版**：适合任务分发、逐项打勾与版本管理。
- **HTML 版**：适合迎审启动会演示，主色 `#C8102E`，含准备清单甘特式分段与部门问答卡。

## 注意事项

- 所有正式交涉与应答口径由企业人员确认，技能仅提供方法与模拟。
- 标准条款以 ISO 9001:2015 / IATF 16949:2016 为准；企业认证合同特殊要求以「待企业补充」标注。
- 演示数据为内置小样本，正式使用前请替换为真实资料。
