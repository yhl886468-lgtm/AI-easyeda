---
name: eda-master
description: 明确调用 eda-master 时，根据工程资料、任务阶段和专业领域自动选择 AI-easyeda 设计技能，组织原理图、PCB、专项设计和审核。主入口只协调。
---
# 综合设计协调 · 1.0.3

## 识别项目
从本文件向上两级到框架根目录，读取 AGENTS.md。运行 python -B scripts/resolve.py eda-master 验证入口，读取 manifest.yaml 的 project_routes 和 templates/design.md。主入口自行判断阶段与专项，不要求用户填写参数或点名子技能。只用当前任务、用户指定资料及已授权读取的实际工程，优先识别用户要求的交付物。按板号独立选择，不因资料提到某技术就启用全部流程。

## 自动选择阶段
- 设计原理图选 schematic，图纸排版选 sheets，仅审核原理图选 schematic-review。
- 局部布局选 placement，优化走线、换层、过孔选 routing，处理铺铜选 copper。只审核 PCB 选 board-review。
- 完整 PCB Layout 选 board，按布局、布线、铺铜、审核顺序交接。从原理图到 PCB 的完整设计选 full。已有 PCB 的局部改线不能升级为完整设计。
- 多个独立阶段可以重复传 --stage。board 和 full 已含的步骤不重复传。禁止动铜时按实际需求选 placement、routing、board-review 等获准子集，跳过重铺并记录未验证点。只读请求不得选择含修改步骤的组合。
- 只有专项分析时可只选领域。任务不明确时先整理需求和证据，仅对影响选择或安全的缺口提问。不得无条件回退到 full。

## 自动选择专项
根据要解决的问题和电路证据组合 --domain。电源变换、保护、载流或低功耗选 power，采样、放大、反馈精度选 analog，逻辑接口、时序、数字总线选 digital，天线和射频链路选 rf，干扰、屏蔽与回流耦合选 emc，温升、散热路径与降额选 thermal。专项仅作约束分析。反馈位置的纯几何修线可仅用 routing。若新证据改变选择，先更新项目记录，再重新解析。

## 执行
在框架根目录用自己选出的参数再次运行解析器。示例分别对应电源板只读审核与采样电路局部布线。
```powershell
python -B scripts/resolve.py eda-master --stage board-review --domain power
python -B scripts/resolve.py eda-master --stage routing --domain analog
```
在线任务追加 --online。只按解析结果 order 中精确的 skills/<名称>/SKILL.md 依次加载和执行，跳过末尾的 eda-master 自身。组合技能协调已选步骤，不重复执行。解析失败时停止受影响部分。selection 记录选择理由所对应的类别，files 给出依赖摘要。无参数解析只核对主入口，必须完成上面的项目选择才能进入设计任务。
主入口不写板。每个阶段以用户允许范围、子技能权限和保护域的交集为限。检查用实际子技能名称调用 scripts/check.py 与 validators/schematic/scope.py。审核只读，写操作须有用户授权、基线和恢复方案。核对实际窗口、工程和目标文档后才可在线操作。禁止将子技能的默认行为视为授权。

## 外部项目资料
已明确项目时，用当前工程全名核对同级 AI-easyeda-Projects 下的对应目录，空格转为短横线。只检查该目录的 project.json，禁止列举其他项目。存在时在阶段解析命令上追加 --project 和完整名称。确认返回的 project_input 对应目标板后读取指定基线。未配置时使用本次用户资料，禁止沿用上一工程的输入。不得把项目名称、路径或摘要写入公开模板。

## 项目交接
按 templates/design.md 分板记录选用技能、依据、版本、冻结项、候选方案、极限工况和验证结果。跨板逐端核对连接器脚号、方向、供电来源、电平及共地。更新系统框图时仅改指定页，按电源、信号和反馈分区，核对每条 MCU 信号的 GPIO、外设通道、方向、电平和对端位号。失败阶段阻断依赖它的步骤。只交付有证据支持的结论，列明未覆盖项和下一项复验条件。
