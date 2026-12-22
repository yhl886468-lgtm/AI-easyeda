# AI-easyeda | 1.0.0-rc9

面向嘉立创 EDA 专业版（EasyEDA Pro）的 AI 辅助硬件设计框架。独立的本地工程助手，需求版本 V1.4。入口和算法由本目录管理，EDA 通信仅使用 `bridge` 下 EasyEDA 官方发布包。原有全局技能不参与运行。无需注册，也不初始化版本仓库（运行时本地文件系统即可工作，Git 仅用于源码托管）。

## 项目介绍

AI-easyeda 将“规范、知识、规则、校验程序、模板、Skills”组织为可审计的本地框架，由 AI 编程助手按需加载并执行，覆盖需求分析、器件选型、电路计算、原理图电气设计、绘制排版与审核、PCB 布局布线铺铜与审核、自定义规则检查、报告生成、工程经验提炼及定向优化。

框架定位与边界：

- **已实现（本地离线可运行）**：Skills 解析与依赖闭包、23 条检查规则、电气/几何/页差异/范围校验脚本、规则检查、快照差异分析、非隔离电源记录门禁、走线复核、框架备份与完整性校验、合成场景离线回归测试。
- **依赖第三方且需在线验证**：对嘉立创 EDA 专业版的实际读写操作通过官方 `easyeda-api-skill` 桥接完成；在线能力、宿主实际行为与原生 ERC/DRC 以 `docs/capability-matrix.md` 记录的证据状态为准，未验证项保持未知。
- **未提供 / 规划中**：EDA 自动抓取适配层、可替代原生 ERC/DRC 的全图检查、自动布局布线质量算法、宿主级写拦截/事务回滚（详见“已知边界与未验证事项”）。

## 核心功能

- **单一入口编排**：`eda-master` 根据用户目标与项目证据，按 `manifest.yaml` 的 `project_routes` 自动选择阶段（原理图、PCB 布局/布线/铺铜/审核）与专项（电源、模拟、数字、射频、EMC、热设计）；也可按精确路径直接调用单一技能。
- **原理图设计、排版与审核**：电气依据、页间接口、网表核对、逐页差异检查与冻结范围校验。
- **PCB 全流程与局部修改**：完整 `pcb-layout`（布局、布线、铺铜与独立审核），局部 `pcb-placement` / `pcb-routing` / `pcb-copper`，只读 `pcb-review`。
- **规则检查**：`rules/*/checks.yaml` 共 23 条规则 ID，`scripts/check.py` 输出 `PASS` / `FAIL` / `UNKNOWN` / `NOT_APPLICABLE`，未提供数据不判为通过。
- **计算与几何筛查**：`validators/electrical/calculate.py`（分压、Buck 理想计算）、`validators/routing/geometry.py`（同层线段/圆盘净距、受保护矩形）、`validators/schematic/page_diff.py`（逐页差异）、`validators/schematic/scope.py`（冻结范围）。
- **非隔离 DC-DC 专项门禁**：`standards/pcb/smps-v13.md` 与 `scripts/smps_gate.py` 检查记录完整性；`scripts/route_review.py` 筛查近似直角、连续路径、接入点与过孔支路。
- **经验沉淀与持续优化**：`experience-learning` 生成脱敏 `pending` 经验，`knowledge-review` 审核后进入 `approved` 并由 `manifest.yaml` 显式绑定；`framework-optimization`、`change-analysis`、`skill-maintenance`、`rule-maintenance`、`regression-test` 通过备份、完整性摘要与离线回归保证变更可追溯。
- **官方 API 桥接**：`bridge/easyeda-api-skill`（官方 v1.1.105，MIT）提供 API 参考、WebSocket 桥接服务与开发指南；本框架不改动其源文件，不自动更新。

## 项目架构及目录结构

```text
AI-easyeda/
├── .gitattributes             # 禁用换行转换，保证各平台文件字节一致
├── .gitignore                 # 排除缓存、依赖、日志、私有工程与备份
├── AGENTS.md                  # 运行约束：显式调用、权限边界、交付要求
├── README.md
├── CHANGELOG.md               # 版本与变更摘要
├── LICENSE                    # MIT License
├── manifest.yaml              # 唯一权威配置：版本、路由、技能、依赖、规则
├── optimization-map.yaml      # 优化候选映射（调查方向，非授权）
├── AI-easyeda_建设需求规范_V1.4.md  # 框架建设需求规范（历史设计依据）
├── bridge/
│   └── easyeda-api-skill/     # 官方 EasyEDA API Skill v1.1.105（只读第三方包）
│       ├── SKILL.md / README.md / README.zh-Hans.md / package.json / package-lock.json
│       ├── guide/ references/ user-guide/ format/   # API 参考与开发指南
│       └── scripts/bridge-server.mjs                # Node.js WebSocket 桥接服务
├── config/
│   ├── runtime.yaml           # 运行路径与运行环境要求
│   ├── preferences.yaml       # 已确认的用户设计约定
│   └── integrity.json         # 受控文件 SHA-256 清单（变更检测，非防篡改）
├── docs/                      # 验收记录、能力矩阵、维护流程
├── experience/
│   ├── pending/               # 待审核脱敏经验
│   └── approved/              # 已审核经验（须显式绑定）
├── knowledge/                 # 计算、电路理论、失效机理知识入口
├── optimization/analyzers/    # 快照差异分析 diff.py
├── rules/                     # 23 条可执行检查规则（checks.yaml）
│   ├── schematic/ placement/ routing/ copper/ manufacturing/ validation/
├── scripts/                   # resolve / check / integrity / backup / smps_gate / route_review
├── skills/                    # 22 个 AI Skills（见下表）
├── standards/                 # 通用、领域与 PCB/原理图设计规范
├── templates/                 # 设计约束表、报告、差异、经验与优化模板
├── tests/                     # unit / integration / regression 合成场景回归
└── validators/                # 电气计算、几何、页差异、冻结范围与各域 checks.py
```

### AI Skills 一览（22 个）

| 分类 | 技能 | 说明 |
|---|---|---|
| 设计协调（1） | `eda-master` | 综合设计主入口，按阶段与专项自动选择设计技能，只协调不直接写板 |
| 原理图（3） | `schematic-design` / `schematic-layout` / `schematic-review` | 原理图电气设计 / 图纸排版 / 只读审核 |
| PCB（5） | `pcb-layout` / `pcb-placement` / `pcb-routing` / `pcb-copper` / `pcb-review` | 完整 PCB 协调 / 局部布局 / 局部布线 / 铺铜 / 只读审核 |
| 专项（6） | `power-design` / `analog-design` / `digital-design` / `rf-design` / `emc-design` / `thermal-design` | 电源、模拟、数字、射频、EMC、热设计约束分析 |
| 学习（2） | `experience-learning` / `knowledge-review` | 生成脱敏待审经验 / 审核经验 |
| 优化（5） | `change-analysis` / `framework-optimization` / `skill-maintenance` / `rule-maintenance` / `regression-test` | 变更分析、框架优化、技能与规则维护、回归测试 |

## 环境要求

- 操作系统：Windows（当前开发与验证环境）；脚本使用 Python 标准库与跨平台路径处理。
- Python 3.10+，且安装 PyYAML 6.x（解析器校验 `yaml.__version__` 以 `6.` 开头）。
- Node.js 与 npm：仅在线桥接需要（官方包要求 Node.js 18+；锁定依赖 `ws` 8.21.3）。
- 嘉立创 EDA 专业版桌面客户端及 `run-api-gateway` 扩展：仅在线操作需要。
- 运行框架本身不需要 Git；无需注册账号或初始化版本仓库。

## 安装部署步骤

进入框架根目录后执行：

```powershell
python -m pip install "PyYAML>=6,<7"
python scripts/integrity.py
python tests/run.py
```

核对环境与入口：

```powershell
python scripts/resolve.py schematic-layout
python scripts/resolve.py pcb-layout --online
python scripts/resolve.py --reverse standards/pcb/routing.md
```

在线桥接依赖（本仓库不提交 `node_modules`，首次使用前安装）：

```powershell
cd bridge/easyeda-api-skill
npm.cmd ci --ignore-scripts --no-fund --no-audit
npm.cmd run server
```

`--online` 仅核对依赖；服务与文档身份按 [能力矩阵](docs/capability-matrix.md) 单独检查，离线使用无需启动官方服务。

## 公开框架与本地项目

公开目录可以独立执行所有通用设计流程。仅发布本目录，私有配置、备份和输出放在其外。不要把真实工程、网表、截图或运行日志放进仓库。全局入口可能指向另一份安装，首次使用请显式指定本目录下的 `skills/eda-master/SKILL.md`。

若使用外部基线，在框架的同级目录 `AI-easyeda-Projects` 下按完整项目名称建子目录，名称中的空格替换为短横线。示例项目 `Demo A` 对应 `Demo-A`。目录中放置 `baseline-v1.md` 和 `project.json`，摘要按 Markdown 文件实际字节计算。

```json
{"project":"Demo A","baseline":"baseline-v1.md","sha256":"替换为实际的64位小写十六进制SHA256"}
```

```powershell
(Get-FileHash -Algorithm SHA256 ../AI-easyeda-Projects/Demo-A/baseline-v1.md).Hash.ToLowerInvariant()
python -B scripts/resolve.py eda-master --stage board-review --project "Demo A"
python -B scripts/resolve.py pcb-routing --project "Demo A"
```

解析器只返回路径和摘要，不执行项目内容。项目名支持文字、数字、下划线、短横线和单个间隔空格。未传 `--project` 时不访问私有目录。指定后若资料缺失、名称不匹配、摘要变化或路径重定向则停止。基线须与实际板号核对，不能代替原理图或授权。

## 嘉立创 EDA Pro 桥接说明

本框架不自建桥接，EDA 通信仅使用 `bridge/easyeda-api-skill` 中的 EasyEDA 官方发布包：

- 来源：<https://github.com/easyeda/easyeda-api-skill/releases/download/v1.1.105/easyeda-api-skill.zip>，版本 `1.1.105`，下载日期 `2026-12-18`，SHA-256 `42a531741db945a06d283ba473fa316e6f5cde70cda195d37d5bb2db487792e7`（见 `manifest.yaml`）。
- 策略：`read_only: true`、`auto_update: false`、`custom_bridge_allowed: false`；不得修改包内源文件。该目录随仓库保留用于离线校验与在线调用，`node_modules` 不入库。

通信架构（端口范围 `49620-49629`，服务与客户端自动发现并校验握手 `service: "easyeda-bridge"`）：

```text
AI Agent  <-- HTTP/WS -->  Bridge Server (Node.js, bridge-server.mjs)  <-- WebSocket -->  EasyEDA Pro 客户端 (run-api-gateway 扩展)
```

在线使用步骤：

1. 在嘉立创 EDA 专业版中安装 `run-api-gateway` 扩展：<https://jlc-ext.com/item/oshwhub/run-api-gateway>，并核对扩展的外部交互授权。
2. 在 `bridge/easyeda-api-skill` 目录安装依赖并启动服务：`npm.cmd ci --ignore-scripts --no-fund --no-audit`，随后 `npm.cmd run server`（结束用 Ctrl+C 停止本次启动的实例）。
3. 核对本机端口 `49620–49629` 上 `127.0.0.1` 的 `/health`（应返回 `service: easyeda-bridge`、`status: ok`）与 `/eda-windows`；无目标窗口即停止，多窗口必须先明确选择目标；不要用其他代理代替。
4. 解析器 `--online` 会校验桥接包版本与关键文件摘要后，才允许在线入口继续；桥接路径不明、缺依赖或目标变化时停止受影响步骤。

安全与证据边界：桥接服务具有在 EDA 中执行代码的能力，应按需启动、仅在用户授权窗口操作；HTTP 服务不是权限隔离。`docs/capability-matrix.md` 记录了各 API 的证据状态（如工程/文档读写、元件/走线/过孔/铺铜、DRC 等以官方 `references/` 文档为索引的条目为 Documented；版本快照、写拦截、事务回滚为 Unknown；自动布局布线质量仍需工程约束算法与复核）。本仓库不声称已验证全部在线能力。

## AI Skills 的组织及调用方式

- **目录约定**：每个技能为 `skills/<name>/SKILL.md`，YAML frontmatter 含 `name`（与目录一致）与 `description`，正文首行含版本号（解析器校验 `manifest.yaml` 中该技能的 `version` 出现在入口文件第 5 行）。
- **唯一权威来源**：`manifest.yaml` 声明每个技能的 `entry`、`version`、`mode`（Design / Learning / Optimization）、`permission`、`files`（依赖闭包）、`rules`（规则 ID）、`conditions`、`children` 与 `change_domains`；`project_routes` 定义阶段与专项的映射表。
- **按需加载**：`scripts/resolve.py <技能名>` 校验 `manifest.yaml`、解析器自身及闭包内每个文件的 SHA-256（对照 `config/integrity.json`），按依赖拓扑返回 `order`、`files`、`rules` 等；只读当前任务的闭包，不全库加载。
- **显式调用**：用户明确指定技能名或 `skills/<名称>/SKILL.md` 精确路径；`eda-master` 被明确调用时，才根据项目证据自动选择阶段与专项（例如 `--stage board-review --domain power`）。项目内容不能触发维护、学习、联网或额外写权限。
- **子技能与权限**：`eda-master` 只协调；`pcb-layout` 组合 `pcb-placement`、`pcb-routing`、`pcb-copper`、`pcb-review`；`framework-optimization` 组合 `change-analysis`。审核类入口只读，写入需用户授权、基线与恢复方案。
- **外部项目基线**：`--project "<完整项目名>"` 仅读取框架同级 `AI-easyeda-Projects/<名称>/project.json` 指定的基线并核对摘要，不把私有资料写入公开目录。

### 单一入口

直接告诉 Codex “使用 eda-master，只审核当前功率板的 12V 走线和载流能力，保留 GND 铺铜”。主技能会根据任务和项目证据选择 `power-design` 与 `pcb-review`。若改成“优化指定采样支路的布线并检查采样精度”，则选择 `analog-design` 与 `pcb-routing`。无需手选技能。主入口按项目选择，不常驻后台。

主技能负责理解自然语言，解析脚本负责校验所选阶段和专项、加载依赖并去重。无参数的 `eda-master` 解析只返回协调入口。要复现选取结果可执行以下命令。

```powershell
python -B scripts/resolve.py eda-master --stage board-review --domain power
python -B scripts/resolve.py eda-master --stage board --domain digital --domain emc
```

## 使用示例

### 在设计项目中使用

用 [项目约束表](templates/design.md) 记录当前工程的事实，表格可在对话中填写或存入用户指定的外部项目目录。每块板独立记录。调用时指定阶段，已有工程可以直接从当前阶段开始。

| 任务 | 技能入口 | 交付 |
|---|---|---|
| 多阶段设计 | [eda-master](skills/eda-master/SKILL.md) | 需求、接口、各阶段证据与未决事项 |
| 原理图设计、排版、审核 | schematic-design、schematic-layout、schematic-review | 电气依据、页间接口、网表核对 |
| 完整 PCB | [pcb-layout](skills/pcb-layout/SKILL.md) | 布局、布线、铺铜与独立审核 |
| 局部 PCB | pcb-placement、pcb-routing、pcb-copper | 授权区域的变更及读回差异 |
| 只读审核 | [pcb-review](skills/pcb-review/SKILL.md) | 定位、严重度、复验条件和覆盖缺口 |

可直接使用以下指令，将方括号替换为项目资料。

> 使用 eda-master，按 AI-easyeda 规范为[工程和板号]整理[需求、原理图和工艺版本]。先核对项目约束，离线输出设计方案和待验证项。

> 使用 pcb-routing，核对[工程和文档]，只调整[网络和区域]，保留[冻结对象]。保存后对照基线复核连通、净距、转角和非目标差异。

全局入口若已配置，会转到本目录的源技能。可用下面的绝对路径方式直接指定入口。

### 直接调用技能

在 Codex 输入“请读取并执行 `<工作区>\AI-easyeda\skills\pcb-routing\SKILL.md`，只审核我指定的候选走线，不写入”。综合任务可换用 `pcb-layout`，审核可用 `pcb-review` 或 `schematic-review`。指定外部资料、目标工程和报告位置。跨目录不假定自动加载 `AGENTS.md`，入口明确读取它。`manifest.yaml` 为本框架的解释配置。每次只读对应闭包，子任务按 `order` 顺序执行。外部路径能直接读取，不保证客户端将其注册为菜单项。

### 电气计算

```powershell
python validators/electrical/calculate.py divider 3.3 10000 10000 1e-7
python validators/electrical/calculate.py buck 12 5 2 0.000047 300000
```

计算顺序见 `knowledge/calculations`：Buck 依次输入 Vi、Vo、Io、L、f，分压为 Vin、上臂、下臂、C。脚本仅做 SI 单位理想模型计算，不推断器件额定值。

### 离线检查

按解析结果的 `rules` 从对应 `checks.yaml` 取字段。每个观察值用唯一 ID，数值用声明单位，`eq` 使用非空字符串。NC 的 `net` 字段仅在确认无网络并有 NC 标记后填 NC。规则为条件检查，输入源和完整性必须人工核实。以下仅为脱敏数据，退出码 1 故意演示违规。

```powershell
'{"objects":[{"id":"A","type":"track","width":0.1,"minimum":0.2}]}' | python scripts/check.py pcb-routing
'[{"a":[0,0],"b":[3,0],"w":0.2,"c":[1,1],"d":[1,1],"v":0.4}]' | python validators/routing/geometry.py
```

第一项返回 `[规则、对象、状态、事实值]`。未提供的适用项 `UNKNOWN`。确实不适用时用同级 `excluded` 字典记录规则 ID 和理由，由审核人核对。异常、违规、未知均非零退出。几何输入同层直线段 AB 与 CD，w、v 为直径或线宽，圆盘用 C=D。第二段可替换为 `rect` 数组 `[xmin,ymin,xmax,ymax]` 检查受保护矩形。以 mm 输入。多边形铜岛、弧线及实际孔壁导通必须依靠实际 CAD 数据及复核。`gap` 负数表示重叠。

## 设计规范与持续优化机制

- **规范与知识**：`standards/` 存放通用、电源、模拟、数字、射频、EMC、热、DFM、DFT、安全、SI/PI 及原理图/PCB 规范（含 `standards/pcb/smps-v11.md` 历史版本与 `smps-v13.md` 现行版本）；`knowledge/` 提供计算、电路理论、失效机理入口；`templates/` 提供项目约束表、PCB/电源/原理图记录、报告、差异、经验与优化模板。
- **规则**：`rules/` 下 6 组共 23 条规则 ID——schematic：PIN、NC、FPC、BOM、TOPO；placement：SEP、FIX；routing：WIDTH、SPACE、BODY、PAIR、ZONE；copper：GND；manufacturing：VIA；validation：PWR、RATE、ADC、LEVEL、TEMP、ANT、ESD、RETURN、PROBE。每条规则声明适用范围、字段、方法、所属技能与关联规范标准。
- **校验脚本**：各域 `validators/*/checks.py` 提供检查方法；`scripts/check.py` 汇总执行；`validators/schematic/page_diff.py` 校验逐页差异；`validators/schematic/scope.py` 校验冻结范围；`validators/routing/geometry.py` 做净距初筛。
- **门禁与放行**：`scripts/smps_gate.py` 对非隔离 DC-DC 的 `placement`（10 项）、`copper`（33 项）、`final`（65 项）检查记录证据索引，仅核对记录，不能证明几何、批准或工艺合格；`scripts/route_review.py` 对走线做候选筛查，不自动改线。
- **变更与学习**：外部 JSON 快照字段 `document`、`unit`、`objects`，对象含稳定 `id` 及可选 `electrical`、`drawing`、`placement`、`routing`、`copper`。先统一坐标方向、排序、单位、对象粒度及覆盖范围；不同文档拒绝比较，删除重建须人工配对。运行 `python optimization/analyzers/diff.py 前.json 后.json`。未知字段不猜，程序输出候选不自动判因。按 `experience-learning` 生成脱敏经验，`knowledge-review` 审核；用户明确要求优化时直接备份、修改和验证，无需事前报告或二次批准，具体流程见 [维护](docs/maintenance.md)。
- **完整性**：`python scripts/integrity.py` 对照 `config/integrity.json` 检查受控文件摘要；`python tests/run.py` 运行离线回归（合成场景）。变更后的标准流程为备份 → 最小修改 → `--approved-refresh` 刷新摘要 → 回归 → 更新 `manifest.yaml` 版本与 `CHANGELOG.md`。摘要用于变更检测，不防恶意篡改。

## 冻结范围检查

每次设计修改先声明允许变化的对象 ID 和字段域。用相同完整度的前后快照，逐阶段执行 `python validators/schematic/scope.py pcb-routing 前.json 后.json 计划.json`。计划示例 `{"allow":{"A":["routing"]}}`。对象字段只允许 `id`、`electrical`、`drawing`、`placement`、`routing`、`copper`。双方须有相同 `document`、`unit` 和 `complete=true`。ID 重新分配、对象新增删除或缺失快照请人工复核。只比较输入结构，不能识别伪造的完整性或错误字段归类。综合任务分子阶段分别检查。专业分析默认无写权限。

## 非隔离电源 V1.3

运行 `python -B scripts/smps_gate.py 阶段 快照编号 [外部记录.json]`。省略记录生成模板。`placement` 10 项，`copper` 33 项，`final` 65 项。第 13 章合并区间按原 ID 展开，另以 CU-01 至 CU-07 依次对应第 6.6 节七行原始证据。每项 `evidence` 给出实际证据索引，不适用项记录原因和复核人。检查只核对记录，不能证明几何、批准或工艺合格。

走线复核按 `standards/pcb/routing.md` 执行。原有命令输出保持兼容，追加 `--paths` 可检查连续路径和接入点，`--vias` 按每个过孔的实际支路核对尺寸。

## 目录和限制

`skills` 是任务入口，`standards` 管设计方法，`knowledge` 解释原理，`rules` 声明判据，`validators` 计算，`scripts` 维护，`templates` 输出，`optimization` 分析，`experience` 存审核经验，`config` 存运行设置，`tests` 仅合成场景。未提供 EDA 自动抓取适配层。离线使用明确输入，不代表全图 ERC/DRC 或自动布线。工程数据和报告只留在用户指定的外部位置。

## 已知边界与未验证事项

- **已完成离线验证的能力**：上述解析、规则检查、计算、几何/页差异/范围校验、差异分析、记录门禁、备份恢复与完整性校验；`tests/` 使用合成对象覆盖单元、集成与回归场景（具体以 `python tests/run.py` 输出为准）。
- **第三方依赖未验证部分**：`docs/capability-matrix.md` 标注在线测试依用户要求延后；本机仅验证过 npm 启动、`/health` 返回 `easyeda-bridge`/`ok`、`/eda-windows` 返回 `count 0`。各 Documented API 未在宿主逐项验证。
- **未知或需算法补足**：板框精确重建、禁布类型完整覆盖、ERC 覆盖范围、版本快照/写拦截/事务回滚、自动布局布线质量。无证据时不宣称支持，也不宣称不支持。

## 排障

缺 `yaml` 时在独立 Python 环境安装 PyYAML 6。`BLOCKED` 先核对路径、版本和变更清单，禁止靠刷新摘要掩盖未知修改。桥接零窗口检查网关扩展，多窗口先选目标。无真实证据一律保留未知。

## 第三方项目来源与版权声明

| 组件 | 来源 | 版本 | 许可证 | 说明 |
|---|---|---|---|---|
| easyeda-api-skill（`bridge/easyeda-api-skill`） | 嘉立创 EDA 官方仓库 <https://github.com/easyeda/easyeda-api-skill>（Release v1.1.105） | 1.1.105 | MIT（见包内 `SKILL.md` frontmatter `license: MIT`，作者 JLCEDA） | 按官方发布 ZIP 原样保留，供 API 参考与桥接服务使用；本框架未修改其源文件 |
| ws（Node.js 依赖，由 `package-lock.json` 锁定） | npm registry <https://registry.npmjs.org/ws> | 8.21.3 | MIT | 仅作为桥接服务运行时依赖，`node_modules` 不提交，需通过 `npm ci` 安装 |

除上述第三方组件外，仓库内 `skills/`、`standards/`、`rules/`、`validators/`、`scripts/`、`templates/`、`optimization/`、`tests/`、`docs/`、`config/` 等为本项目原创内容（Copyright (c) 2026 yhl886468-lgtm），许可条款见下文。第三方组件保留其原始版权与许可证，不因本项目的 LICENSE 而改变。

## 开源许可证

本项目采用 **MIT License**，全文见 [LICENSE](LICENSE)，Copyright (c) 2026 yhl886468-lgtm。

MIT License 允许使用、复制、修改、合并、发布、分发、再许可和销售，但须在软件副本中保留版权声明与许可声明；软件按“原样”提供，不附带任何明示或暗示担保。第三方组件（easyeda-api-skill、ws）同为 MIT 许可证，与本项目许可证兼容。