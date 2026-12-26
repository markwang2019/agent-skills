# Agent Skills

本仓库存放 Mark 的 Agent Skills，并与 Google Drive `Skill GitHub_2026` 同步。

每个 Skill 以独立目录保存。下表汇总当前 5 个 Skill 的作用与入口文件；后文按 Skill 分别说明用途、适用场景和相关附件。

## 技能一览

| Skill | 作用 | 入口文件 |
| --- | --- | --- |
| `export-chat-verbatim` | 对话全文原样导出 Word | [`export-chat-verbatim/SKILL.md`](export-chat-verbatim/SKILL.md) |
| `build-cognitive-framework-20261201-v2` | 建立第三层认知框架 | [`build-cognitive-framework-20261201-v2/build-cognitive-framework-20261201-V2.md`](build-cognitive-framework-20261201-v2/build-cognitive-framework-20261201-V2.md) |
| `design-agent-quality-controls` | Agent 质量风险识别与管控单元设计 | [`design-agent-quality-controls/SKILL.md`](design-agent-quality-controls/SKILL.md) |
| `draw-agent-chain` | Agent 技术可行性链路图 | [`draw-agent-chain/draw-agent-chain.md`](draw-agent-chain/draw-agent-chain.md) |
| `task-acceptance` | SH_任务交付skill（任务评估与任务目标设定） | [`task-acceptance/任务接受执行Skill.md`](task-acceptance/任务接受执行Skill.md) |

## 各技能说明

### `export-chat-verbatim`：对话全文原样导出 Word

入口文件：[`export-chat-verbatim/SKILL.md`](export-chat-verbatim/SKILL.md)

将指定对话的全部提问、回复、原图、前端渲染图、表格、公式和代码按原顺序原样导出为 `.docx`，并核对文字、顺序与图像。已有 Word 时支持定位新增内容后做增量更新，再核验衔接处与保留区域。

适用于“原封不动、全文照抄、一模一样导出/更新 Word”等场景，例如把整段对话及前端渲染图片完整导出，或把新增内容接到上次 Word 后面生成更新版。

同目录还包含采集与复核说明、采集清单格式，以及用于生成、追加和结构校验的脚本 `scripts/transcript_docx.py`。

### `build-cognitive-framework-20261201-v2`：建立第三层认知框架

入口文件：[`build-cognitive-framework-20261201-v2/build-cognitive-framework-20261201-V2.md`](build-cognitive-framework-20261201-v2/build-cognitive-framework-20261201-V2.md)

按学习对象、切入维度、应用目的与目标，经 Layer0（整体表现）→ Layer1（横向主要因子与主线）→ Layer2（纵向因子内部规律）建立可迁移的作用原理、设计原则与判定依据。产物是原理、作用关系、成立条件和判据；把这些判据应用到具体对象并决定方案、材料、参数、分工或动作，属于第二层应用。

适用于学习陌生对象并掌握底层规律，例如先看清整体表现与主要因子，再追问每个关键因子内部为何有效、依据什么判断。

### `design-agent-quality-controls`：Agent 质量风险识别与管控单元设计

入口文件：[`design-agent-quality-controls/SKILL.md`](design-agent-quality-controls/SKILL.md)（原文件为英文）

识别业务 Agent 的质量风险（Q01–Q13 及 52 个 A 情形），设计并验证具体管控 Unit（B/C/D 知识资产），并基于上线后缺陷案例进行根因分析与知识库迭代。新 Agent 按“业务目标 → 可能失败 → 证据 → Unit 组合 → 案例化管控 → 验证”推进；上线后若仍出现质量问题，则对照计划管控、实际落地、观察行为与业务结果做反馈分析。

适用于业务 Agent 的质量风险发现、管控设计与评审、失败案例反馈，以及更新 A–D 知识资产并同步本 Skill。

仓库内附：

- Q1–Q13 与 Unit 关系图：[`design-agent-quality-controls/Agent质量管控_Q1-Q13与Unit关系图.png`](design-agent-quality-controls/Agent质量管控_Q1-Q13与Unit关系图.png)
- 知识库表格：[`design-agent-quality-controls/Agent质量管控知识库_V1.0_A情形Q名称与Unit逐行.xlsx`](design-agent-quality-controls/Agent质量管控知识库_V1.0_A情形Q名称与Unit逐行.xlsx)

风险目录、Unit 目录、案例流程、具体化示例与案例反馈说明见同目录 `references/`。

### `draw-agent-chain`：Agent 技术可行性链路图

入口文件：[`draw-agent-chain/draw-agent-chain.md`](draw-agent-chain/draw-agent-chain.md)

从开发者亲手从零搭建的视角，拆解目标 Agent 产品必须攻克的核心技术难点、解决机制与依赖关系，绘制端到端技术可行性链路图。图中每个难点交代“如何做到”，节点按技术依赖连接，并标明真实程度与原型可行性。

适用于“这个 Agent 怎么实现”“让我看懂以后能自己搭”“按这张图的技术维度画另一个产品”，或将业务运行图改画为技术方案图。

### `task-acceptance`：SH_任务交付skill（任务评估与任务目标设定）

入口文件：[`task-acceptance/任务接受执行Skill.md`](task-acceptance/任务接受执行Skill.md)

当项目经理收到客户或需求输入方的邮件、文件或口头要求时，评估是否涉及本侧产线/产品；如需要，按标准流程确定任务目标、输入文件、角色责任人、交付时间与交付形式。评估结论引用邮件或附件中的原文依据；边界不清的事项标注为需与需求输入方确认。

适用于集成项目中，本侧项目经理判断对方要求是否需要本侧完成，并组织内部闭环后向需求输入方提交可供汇总、答复或验收的反馈。

## 相关独立仓库

- [cognitive-framework-skill](https://github.com/markwang2019/cognitive-framework-skill)：认知框架 Skill：用八个维度理解事物，明确目标，再用七项判定标准检验分析。
