# AI-easyeda 通用硬件设计框架建设需求规范

**版本：V1.4｜运行环境：Windows｜目标软件：嘉立创 EDA 专业版（EasyEDA Pro）**

## 1. 角色与建设目标

你是一名资深硬件研发、PCB Layout、EDA 自动化及 AI Agent 架构工程师。请建立独立、通用、可跨项目复用、可持续优化的 AI-easyeda 框架。覆盖需求分析、器件选型、电路计算、原理图电气设计、绘制排版与审核、PCB 布局布线铺铜与审核、ERC/DRC、自定义规则检查、报告生成、工程经验提炼及定向优化。官方 easyeda-api-skill 负责 EDA 操作，AI-easyeda 负责专业设计能力。不得假设官方工具支持全部目标功能。

## 2. 部署及隔离

根目录为 `<工作区>\AI-easyeda`，环境变量 `AI_EASYEDA_ROOT` 指向该目录。现有 `<工作区>\Skills` 与其同级，保持不变，不创建重复入口，不依赖或修改原有全局 Skills。所有自研专业 Skill 均存放在 AI-easyeda/skills/。仅使用本地文件系统管理，不初始化 Git 仓库，不提交、不推送、不建立远程仓库，不要求安装 Git。

项目资料和公共器件资料库由用户独立管理，不要求与框架位于同一磁盘或父目录。不创建 Projects 或 Component-Library，不保存具体项目原理图、PCB、BOM、参数、报告、原始测试数据、规格书库、符号库、封装库或 3D 模型库。仅访问用户指定的当前任务资料。允许去项目化的最小测试样例及经审核的通用经验。

## 3. 核心原则

- 显式调用：用户直接指定专业 Skill，不默认扫描、模糊搜索或选择替代 Skill。
- 固定依赖：通过 manifest.yaml 声明规范、知识、规则、校验程序、模板、子 Skill 和官方工具。缺失、冲突或不兼容时停止受影响操作。
- 按需加载：仅加载当前任务的必要及明确声明的条件依赖；不读取整个框架，不重复加载未变化的有效上下文。优先程序化计算、筛选和校验；不得为节省 Token 跳过必要检查。
- 单一权威来源：同一规范、规则、流程、映射仅维护一处。
- 最小权限、最小变更：设计与框架维护分离，不修改无关对象。
- 避免过度架构：分阶段建立可运行能力，不创建大量空目录、空 Skill 或重复中间层。

## 4. 目标目录结构

```text
<工作区>\
├── Skills\                         # 原有技能库，保持不变
└── AI-easyeda\
    ├── bridge\
    │   └── easyeda-api-skill\       # 官方 GitHub 仓库
    ├── skills\
    │   ├── eda-master\SKILL.md
    │   ├── schematic-design\SKILL.md
    │   ├── schematic-layout\SKILL.md
    │   ├── schematic-review\SKILL.md
    │   ├── pcb-placement\SKILL.md
    │   ├── pcb-routing\SKILL.md
    │   ├── pcb-copper\SKILL.md
    │   ├── pcb-layout\SKILL.md
    │   ├── pcb-review\SKILL.md
    │   ├── power-design\SKILL.md
    │   ├── analog-design\SKILL.md
    │   ├── digital-design\SKILL.md
    │   ├── rf-design\SKILL.md
    │   ├── emc-design\SKILL.md
    │   ├── thermal-design\SKILL.md
    │   ├── experience-learning\SKILL.md
    │   ├── change-analysis\SKILL.md
    │   ├── framework-optimization\SKILL.md
    │   ├── knowledge-review\SKILL.md
    │   ├── skill-maintenance\SKILL.md
    │   ├── rule-maintenance\SKILL.md
    │   └── regression-test\SKILL.md
    ├── standards\
    │   ├── general\
    │   ├── schematic\
    │   ├── pcb\
    │   ├── power\
    │   ├── analog\
    │   ├── digital\
    │   ├── rf\
    │   ├── emc\
    │   ├── si-pi\
    │   ├── thermal\
    │   ├── safety\
    │   ├── dfm\
    │   └── dft\
    ├── rules\
    │   ├── schematic\
    │   ├── placement\
    │   ├── routing\
    │   ├── copper\
    │   ├── manufacturing\
    │   └── validation\
    ├── validators\
    │   ├── schematic\
    │   ├── placement\
    │   ├── routing\
    │   ├── copper\
    │   ├── electrical\
    │   └── manufacturing\
    ├── knowledge\
    │   ├── circuit-theory\
    │   ├── calculations\
    │   └── failure-mechanisms\
    ├── experience\
    │   ├── pending\
    │   └── approved\
    ├── optimization\
    │   └── analyzers\
    ├── templates\
    ├── tests\
    │   ├── unit\
    │   ├── integration\
    │   └── regression\
    ├── config\
    ├── manifest.yaml
    ├── optimization-map.yaml
    ├── AGENTS.md
    ├── README.md
    └── CHANGELOG.md
```

不创建自研 bridge/easyeda、bridge/mcp、bridge/adapters、bridge/middleware。优化映射统一由 optimization-map.yaml 管理，不建立重复 mappings；优化流程归 framework-optimization Skill，不建立重复 workflows。失效经验通过本地备份及 CHANGELOG.md 管理，不参与日常依赖加载。

## 5. 官方桥接工具

在 GitHub 核实嘉立创 EDA 官方 easyeda-api-skill 仓库及所属组织，阅读官方文档，下载至 `<工作区>\AI-easyeda\bridge\easyeda-api-skill`。采用官方 ZIP 下载并解压至目标目录，保留原始结构，不使用 Git Clone 或 Git Submodule。记录仓库 URL、下载日期、官方版本或对应 Commit ID（如可核实）、压缩包 SHA-256、安装方式、运行环境及已知限制。已有目录先检查，不覆盖用户文件。

完整保留官方仓库原始结构、源代码、配置和说明。bridge 仅存放官方工具，不自研 API 封装、MCP Server、适配器、中间件或通信层。官方仓库自身包含的模块不得删除。默认只读，不在日常任务中自动更新，不属于常规定向优化范围。

验证客户端调用、EDA 连接及实际操作能力，建立能力矩阵：Verified（实际验证）、Documented（文档支持）、Unsupported（不支持）、Unknown（未知）、Algorithm Required（底层操作可用但需要算法）。检查工程与文档读取、原理图对象及连接读写、PCB 封装焊盘、移动旋转、走线、过孔、铺铜、网络分类、约束、板框、叠层、禁布、ERC/DRC、保存导出及版本差异。不得将底层操作等同于成熟自动布局布线算法。

专业 Skill 按固定依赖使用官方工具，用户无需重复引用。离线任务不启动桥接。操作前确认工程、范围、参数及必要备份；操作后读取实际状态并校验。删除对象、改变已确认拓扑、替换关键器件或突破约束须确认。若官方不支持事务、拦截、回滚或某项功能，报告限制及官方替代方式，不擅自开发额外桥接。区分文字指令与程序强制控制。更新官方版本须经批准并执行兼容性及集成测试。

## 6. 专业 Skill

每个 SKILL.md 包含名称、版本、适用与不适用范围、输入、manifest 引用、工具要求、执行流程、阶段检查、异常处理、输出、验收标准。使用客户端实际支持的元数据格式。依赖清单以 manifest 为唯一权威来源。

| Skill | 职责 |
|---|---|
| eda-master | 综合任务协调 |
| schematic-design | 电路拓扑、选型、参数及电气连接 |
| schematic-layout | 原理图排列、功能分区、图页、连线可读性 |
| schematic-review | 原理图电气及绘制审核 |
| pcb-placement | PCB 元器件位置、方向及区域 |
| pcb-routing | 走线路径、线宽、层及过孔 |
| pcb-copper | 铺铜、接地、参考平面 |
| pcb-layout | 按固定依赖协调布局、布线、铺铜、审核 |
| pcb-review | PCB 设计及制造审核 |
| power-design / analog-design / digital-design | 电源、模拟、数字专业设计 |
| rf-design / emc-design / thermal-design | RF、EMC、热设计 |
| experience-learning | 通用经验提炼 |
| change-analysis | 修改前后差异分析 |
| framework-optimization | 根因定位及定向优化 |
| knowledge-review | 知识及经验审核 |
| skill-maintenance / rule-maintenance | 指定 Skill、规则及校验程序维护 |
| regression-test | 回归测试 |

原理图排版不得改变电气连接，应验证前后网络一致性。仅布局不布线，单独布线不擅自移动已确认器件，单独铺铜不擅自改变走线。审核任务只读，经验提炼不自动修改正式规范，优化分析不未经批准写入框架。综合 Skill 不重复子 Skill 的流程。

## 7. 硬件设计规范

standards 定义应该如何设计，依据规格书、制造工艺、适用行业标准、厂商参考设计和可靠工程理论。明确适用条件、技术依据、例外及验证方法，不虚构标准条款。

- 原理图电气：功能模块、电源、选型、计算、额定值与降额、MCU 引脚、去耦、滤波、复位、启动、时钟、ADC/DAC、通信、电平转换、保护、时序、网络命名、测试点、烧录、DFM/DFT、规格书一致性。
- 原理图排版：图页、功能分区、器件排列、信号流向、电源地符号、交叉连线、网络标签、位号、文字、图框、跨页连接、可读性、电气一致性。
- PCB 布局：区域划分、优先级、电源路径、去耦、高 di/dt 回路、高 dv/dt 节点、模拟数字、晶振、RF、天线、大电流、散热、机械、安规、装配维修。
- PCB 布线：网络分类、优先级、线宽载流、过孔、回流、参考平面、阻抗、差分、高速、模拟采样、Kelvin、RF、串扰、EMC、叠层、制造约束。
- PCB 铺铜：电源铜皮、地平面、优先级、间距、孤岛、热焊盘、大电流、接地过孔、高频回流、SW 铜皮面积、天线净空及 DRC。
- 专业领域：开关及线性电源、电池低功耗、模拟调理、数字高速接口、RF、EMC/ESD/浪涌、SI/PI、热、安全、DFM/DFT。

禁止把单一项目固定线宽、电容值、距离、过孔数量直接推广。应提炼计算方法、参数来源、适用条件及例外。用户偏好不得覆盖安全、器件额定值或制造硬性约束。

## 8. 工程知识

knowledge 解释为什么，不建立完整教科书，优先高复用、易出错及需要精确计算的内容。

- circuit-theory：反馈、环路稳定性、滤波、电源、SI/PI、传输线、电磁耦合、器件机理。
- calculations：输出电压、电感电容、MOSFET 损耗、ADC 分压、电流采样、PCB 及过孔载流、热阻温升、电池续航、滤波计算。明确公式来源、单位、输入、限制；优先经过测试的程序。
- failure-mechanisms：地弹、振荡、环路不稳、雪崩、过冲、反射、回流异常、热失控、降额不足、ESD。

knowledge 解释原理；standards 定义要求；skills 定义流程；rules 定义可执行约束；validators 检查设计；experience 沉淀经验。不得重复维护。

## 9. 规则与校验

使用 YAML/JSON 等结构化规则，区分强制、推荐、条件、偏好、项目运行时及人工判断规则。每条包含唯一 ID、版本、对象、触发条件、参数单位、检查方法、严重等级、依据、违规处理、例外及关联规范/Skill。项目专用规则仅作为外部输入。

执行操作前、操作后、阶段及最终检查；区分自动检查、人工审核、仿真与实测。无法检查的硬性约束不得标为通过。覆盖网络一致性、引脚、额定值、电源、线宽间距、过孔、禁布、相对位置、关键布局、短路未连接、铺铜、参考平面、制造、ERC/DRC。几何检查通过不代表 EMC、电气、热或可靠性验证完成。

## 10. 固定依赖管理

manifest.yaml 管理框架及 Skill 版本、精确路径、必要及条件依赖、工具、权限、兼容性、异常策略。它是自定义配置，不是客户端原生机制，必须实现实际解析及检查程序，且不建立额外 EDA 桥接层。

```yaml
framework:
  name: AI-easyeda
  root: .
  root_env: AI_EASYEDA_ROOT
  skill_root: skills
official_bridge:
  name: easyeda-api-skill
  path: bridge/easyeda-api-skill
  source: null
  commit: null
  read_only: true
  auto_update: false
  custom_bridge_allowed: false
execution:
  invocation_mode: explicit
  allow_skill_search: false
  allow_dependency_search: false
  allow_fallback_skill: false
  allow_cross_project_access: false
  on_missing_dependency: abort
  on_rule_conflict: abort
  require_validation: true
design_mode:
  framework_read_only: true
  allow_project_data_persistence: false
optimization:
  mapping_file: optimization-map.yaml
  require_root_cause_analysis: true
  require_exact_target: true
  require_user_approval: true
  require_regression_test: true
  allow_official_bridge_update: false
  allow_unrelated_module_update: false
skills:
  pcb-routing:
    entry: skills/pcb-routing/SKILL.md
    standards: [standards/pcb/routing.md]
    knowledge: [knowledge/calculations/trace-width.md]
    rules: [rules/routing/general.yaml]
    validators: [validators/routing/routing_check.py]
    tools: [easyeda-api-skill]
```

以上为示例，实际路径须存在，官方 URL 和 Commit 核实后填写。检查文件存在、可读性、版本、冲突、循环依赖、工具、权限、完整性；支持反向依赖分析。客户端不支持外部 Skill 注册时，使用精确文件路径读取，不虚构注册语法。

## 11. 标准任务流程

显式指定 Skill → 确认根目录 → 读取 AGENTS.md → 解析 manifest → 检查依赖 → 确认当前工程与范围 → 读取指定项目资料及必要规格书 → 加载规范、知识、经验、规则 → 分析约束、设计及计算 → 操作前检查及必要备份 → 调用官方工具 → 读取实际结果 → 阶段校验及整改 → 最终校验 → 输出结果、未解决问题及人工确认事项 → 记录实际版本。

离线任务跳过 EDA 写入。项目日志、报告、输出及快照保存到用户指定外部位置，不默认写入框架。

## 12. 运行模式及经验

**Design Mode**：框架核心及官方工具只读，不自动更新 Skill、规范、规则或工具；发现缺陷仅提出建议。

**Learning Mode**：显式调用 experience-learning，提取问题、机理、根因、依据、解决方法、适用及不适用条件、验证方法、证据、关联 Skill 和规则化可能性。候选经验进入 pending，经审核验证及用户批准进入 approved；可量化成熟经验转为规则或校验。正式规范成为权威来源，经验仅保留来源及引用。不得把单项目经验未经验证提升为强制规则。

**Optimization Mode**：显式调用 framework-optimization，分析人工修改、审核、测试整改、生产、失效及执行错误，精确定位模块，用户批准后修改。持续优化是外部文件及程序的版本更新，不是模型权重训练。

## 13. 基于项目修改的定向优化

### 13.1 输入及差异分析

使用修改前后原理图、PCB、工程版本、操作记录、人工说明、审核报告、测试及生产反馈。设计结束时在外部位置保留基线版本、必要对象快照、实际 Skill/规范/规则/官方工具版本及校验结果。缺少基线、修改原因或验证依据时明确报告，不猜测用户意图，不默认人工修改正确。

优先使用官方工具提供的结构化数据、网络表及版本信息；不支持时使用用户提供的官方导出。通过对象 ID、位号、网络、几何属性匹配。区分：

- 原理图电气：器件增删替换、拓扑、参数、引脚、网络、电源、保护及测试电路。
- 原理图排版：位置、方向、模块、图页、连线路径、标签、文字及可读性；区分视觉与电气变化。
- PCB：位置、旋转、区域、走线路径/宽度/层、过孔、铺铜、参考平面、禁布、板框、机械、叠层、规则、丝印及装配。

不得仅凭截图推断全部电气变化。

### 13.2 根本原因与优化对象

| 根本原因 | 优先优化对象 |
|---|---|
| 知识缺失或错误 | knowledge |
| 规范缺失或错误 | standards |
| 执行流程或顺序错误 | 对应 Skill |
| 依赖未加载 | manifest.yaml |
| 已有规范未遵守 | Skill、rules、validators，按根因确定 |
| 规则缺失或参数错误 | rules |
| 检查覆盖不足 | validators |
| 官方工具调用错误 | 对应 Skill 或配置 |
| 官方工具缺陷或能力不足 | 记录限制，不修改官方仓库 |
| 项目特殊需求或需求变化 | 不修改通用框架 |
| 通用个人偏好 | 经批准更新 preferences |

### 13.3 optimization-map.yaml

唯一权威映射文件，包含变更分类 ID、候选 Skill、模块、规范、规则、校验程序、根因条件、优先级、影响及验证要求。

| 设计变更 | 候选 Skill 或模块 |
|---|---|
| 原理图排列、方向、图页、视觉分区、连线可读性 | schematic-layout |
| 电气连接、功能划分、拓扑 | schematic-design、对应专业 Skill |
| 选型错误 | 对应专业 Skill |
| 参数计算错误 | knowledge/calculations、对应 Skill |
| 原理图审核遗漏 | schematic-review、validators |
| PCB 位置、方向、功能区域 | pcb-placement |
| PCB 路径、层、线宽、过孔 | pcb-routing、rules |
| 铺铜、参考平面 | pcb-copper、SI/PI 规范 |
| 整体 Layout 流程 | pcb-layout |
| DC-DC 环路 | power-design、pcb-placement、pcb-routing |
| 模拟采样 | analog-design、pcb-placement、pcb-routing |
| 数字接口 | digital-design |
| 天线净空、RF | rf-design |
| EMC、散热 | emc-design、thermal-design |
| PCB 审核遗漏 | pcb-review、validators |
| 调用错误 | 对应 Skill、manifest、config |
| 违规未发现 | rules、validators |
| 加载错误规范 | manifest.yaml |
| 调用错误子 Skill | eda-master 或综合 Skill |

映射仅用于定位候选对象，最终根据根因确定，不机械修改全部关联 Skill。

### 13.4 示例

原理图纯排版修改：优先 schematic-layout，不修改 schematic-design。电源拓扑或反馈电阻修改：优先 schematic-design、power-design、计算知识。输入电容移动：优先 pcb-placement、power-design 及布局规范；已有规范未加载则修复依赖。大电流线宽、过孔修改：优先 pcb-routing、载流计算、规则及校验，提炼电流、铜厚、温升等条件而非固定线宽。地平面及孤岛修改：优先 pcb-copper，若顺序错误则 pcb-layout。MCU 引脚审核遗漏：优先 schematic-review 及校验。坐标偏移：核对官方参数、单位、角度、实际返回；调用错误修复 Skill，官方缺陷仅记录。

### 13.5 优化报告与执行

每项变更报告必须包含 Change ID、对象、修改前后、已确认原因、正确性、根因、通用性、主要及关联模块、精确 Skill、完整文件路径、章节/函数/规则 ID、当前内容、建议内容、依据、风险、影响范围、验证方案及审批状态。禁止仅给出“优化 PCB Layout Skill”等笼统结论。

流程：显式调用 framework-optimization → change-analysis → 正确性及通用性判断 → 根因 → optimization-map → 最小实际范围 → 报告 → 用户批准 → 更新唯一权威文件 → 回归测试 → 本地版本记录/CHANGELOG → 后续项目使用。

按固定依赖调用 experience-learning、knowledge-review、skill-maintenance、rule-maintenance、regression-test。optimization/analyzers 仅存放实际分析程序。禁止修改无关模块、官方工具或全局 Skills。详细项目报告外部保存，框架仅保留通用变更记录。

## 14. 模板

templates 存放通用设计方案、计算表、原理图及 PCB 审核清单和报告、经验提炼、差异分析、优化报告及 HTML/Markdown 模板。通过 manifest 引用，初期不必过度细分，不保存具体项目报告。

## 15. 测试及回归

unit：计算、单位、规则解析、依赖、数据筛选、差异及校验。integration：Skill 与依赖、官方工具连接及调用、规则与校验、结果读取及版本兼容。regression：原问题识别、正确流程、违规发现、关联 Skill 影响、重复规范、项目参数污染、官方兼容及无关文件变更。

使用去项目化最小样例和明确验收标准。EDA 写入测试使用专门测试工程或授权对象，不破坏正式项目。AI 执行质量须通过可重复场景评估，不凭一次输出宣称可靠。失败则报告，不标记稳定，必要时回退。

## 16. 配置

config/runtime.yaml 管理路径、环境、日志位置、缓存及官方运行参数引用；preferences.yaml 管理经确认的通用偏好，如便于手焊、非必要避免 BGA、供应稳定性、排版及报告风格。官方配置按官方文档管理，不重复建立 MCP/API 配置。禁止保存明文密钥、密码、令牌。偏好不得覆盖安全及工艺硬约束。

## 17. 全局约束与版本

AGENTS.md 明确仅本地管理、禁止 Git 初始化及上传、独立部署、隔离、显式调用、固定依赖、禁止无关扫描、唯一来源、官方工具只读、禁止自研桥接、设计只读、根因分析、批准、测试及禁止虚构。核实客户端实际加载范围，不能自动加载时明确读取。

README.md 记录架构、安装、连接、调用、依赖、经验、优化、官方更新、故障及限制。采用本地版本号、文件备份及变更记录管理框架、Skill、规范、规则、程序、映射及官方依赖版本。正式优化或官方工具更新前，将受影响文件备份至用户确认的本地外部位置，记录原路径、版本及校验值；测试失败时恢复对应文件并重新验证。不得自动扫描或加载备份。CHANGELOG 记录编号、原因、根因、文件、前后版本、影响、审批及测试；官方更新单独记录。不创建 .gitignore 或 .git 目录。缓存、临时文件及日志存放于用户指定的外部位置，不保存明文密钥或项目数据。禁止自动上传、同步或发布框架文件。

## 18. 使用示例

以下为目标体验，@ 路径语法须按客户端实际能力验证。

```text
@<工作区>\AI-easyeda\skills\schematic-design\SKILL.md
根据本次项目需求及规格书完成电气设计。

@<工作区>\AI-easyeda\skills\schematic-layout\SKILL.md
优化原理图排版，不改变拓扑及电气连接。

@<工作区>\AI-easyeda\skills\schematic-review\SKILL.md
审核当前原理图及规格书，输出问题、依据及建议，不擅自修改。

@<工作区>\AI-easyeda\skills\pcb-placement\SKILL.md
完成 PCB 布局，暂不布线及铺铜。

@<工作区>\AI-easyeda\skills\pcb-routing\SKILL.md
基于已确认布局布线，不擅自移动器件。

@<工作区>\AI-easyeda\skills\pcb-copper\SKILL.md
完成铺铜及参考平面，不擅自改变布局和走线。

@<工作区>\AI-easyeda\skills\pcb-layout\SKILL.md
完成布局、布线、铺铜及检查，按固定依赖使用官方工具。

@<工作区>\AI-easyeda\skills\pcb-review\SKILL.md
审核布局、布线、铺铜、回流、电源及制造，不擅自修改。

@<工作区>\AI-easyeda\skills\experience-learning\SKILL.md
提炼跨项目经验，明确依据、条件、关联 Skill，提交审核。

@<工作区>\AI-easyeda\skills\framework-optimization\SKILL.md
分析项目修改前后差异、正确性、通用性及根因，精确定位 Skill、规范、知识、规则、校验或依赖文件，明确章节及规则 ID，输出优化报告。不得保存项目参数、修改无关模块、官方工具或全局 Skills。待我批准后优化、测试及更新版本。
```

## 19. 分阶段实施

1. 环境与官方工具：检查目录、Windows、客户端，核实官方仓库、安装及调用机制，验证连接及能力矩阵。
2. 基础框架：本地目录及版本记录、AGENTS、README、manifest、依赖解析、配置及首批 Skill。
3. 核心能力：原理图设计/排版/审核、PCB 布局/布线/铺铜/综合/审核及对应规范、知识、规则、校验。
4. 专业扩展：电源、模拟、数字、RF、EMC、热设计及配套能力。
5. 经验及定向优化：差异分析、根因、映射、反向依赖、最小更新、报告、审批及回归。
6. 持续完善：验证设计能力、规则覆盖、Token 优化、经验、回归及经批准的官方更新。

每阶段明确前置条件、实施方案、交付物、验收及限制，优先最小可运行框架。

## 20. 交付与验收

交付总体架构、官方仓库及版本、安装配置、能力矩阵、目录、Skill 管理与调用、依赖解析、编写规范、设计规范、知识、规则、校验、经验、差异分析、根因、映射、精确定位、最小更新、审批、模板、隔离、Token 优化、版本管理、测试、使用说明及限制。

验收：不依赖 Git、不创建远程仓库、不上传框架；AI-easyeda 与 Skills 独立；不修改全局 Skills；专业 Skill 唯一维护；bridge 仅官方工具，无自研桥接；来源版本可追溯；显式调用及固定依赖可用；按需读取；官方支持范围内实际操作；违规及不支持操作明确报告；项目和器件资料外部管理；通用经验可提炼；差异可区分电气、排版、布局、布线、铺铜；根因可定位至精确文件、章节或规则；批准后最小更新及回归；跨项目复用。

收到需求后，先检查现有目录及环境，核实官方仓库及文档，验证客户端调用机制，分析可行性、重复与冲突，提出具体实施计划及验收标准，提交用户确认。获得确认后下载官方仓库、创建文件、编写 Skill、规范、规则、校验、依赖及优化机制并实际测试。不得只提供概念方案，不虚构操作、测试或 API 能力。限制须说明原因、影响、替代方案、成本及是否需要确认。不得未经确认改变核心要求。

## 最终建设原则

官方工具复用、禁止重复桥接、独立部署、显式调用、唯一维护位置、固定依赖、按需加载、项目及器件隔离、单一权威来源、规则校验、经验审核、结构化差异、根因定位、精确优化、最小更新、回归验证、版本可追溯及跨项目复用。

最终目标是利用官方 easyeda-api-skill 的操作能力，建立能够随实际项目积累经验、发现自身缺陷、精确优化对应 Skill 和规范的通用硬件设计框架，而不是历史项目知识库或自研 EDA API 工具。
