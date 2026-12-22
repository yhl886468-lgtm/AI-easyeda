# 官方能力矩阵 · 2026-12-18
来源 [官方 Release](https://github.com/easyeda/easyeda-api-skill/releases/tag/v1.1.105)，下载的是 easyeda-api-skill.zip。摘要与版本见 manifest。原包位于同级备份目录 bridge/1.1.105.zip。重装先验证 SHA-256，解压 easyeda-api 到空的 bridge/easyeda-api-skill，保留内部结构。该目录执行 npm.cmd ci --ignore-scripts --no-fund --no-audit，随后 npm.cmd run server。Node 26.15.0，npm 11.21.3，锁定 ws 8.21.3。
安装 [run-api-gateway](https://jlc-ext.com/item/oshwhub/run-api-gateway) 并检查外部交互授权。按实际端口 49620–49629 对 127.0.0.1 查询 /health 和 /eda-windows，核对本机进程路径，避免同名服务。没有目标窗口就停止。不要用其他代理代替。服务具有代码执行能力，按需启动，仅对授权窗口操作，结束用 Ctrl+C 停止本次启动的实例。
## 证据
Verified 仅指本机 npm 启动成功、49620 /health 返回 easyeda-bridge、status ok，/eda-windows 返回 count 0。在线测试依用户要求延后。以下 Documented 以包内 references/classes 同名 md 为索引，未在宿主验证。
|能力|证据|状态|
|---|---|---|
|工程与文档|DMT_Project.getCurrentProjectInfo / DMT_SelectControl.getCurrentDocumentInfo|Documented|
|原理图元件、引脚、移动|SCH_PrimitiveComponent.getAll/getAllPinsByPrimitiveId/create/modify|Documented|
|网络及连线|SCH_Net.getAllNets / SCH_PrimitiveWire.create/modify|Documented|
|封装、坐标、旋转、引脚|PCB_PrimitiveComponent.getAll/getAllPinsByPrimitiveId/modify|Documented|
|走线和过孔|PCB_PrimitiveLine、PCB_PrimitiveVia 的 create/modify|Documented|
|铺铜|PCB_PrimitivePour.create/modify/rebuildAllCopperRegions|Documented|
|网类及差分|PCB_Drc.createNetClass/createDifferentialPair|Documented|
|叠层|PCB_Layer.getStackup|Documented|
|禁布及约束区域|PCB_PrimitiveRegion.create/modify|Documented|
|板框精确重建、禁布类型完整覆盖|PCB_PrimitiveRegion 等需核对具体字段|Unknown|
|原理图规则与板级 DRC|SCH_Drc.check，PCB_Drc.checkDetailed，ERC 覆盖未知|Documented|
|保存与制造导出|SCH_Document.save，PCB_ManufactureData.getGerberFile|Documented|
|版本快照、写拦截、事务回滚|缺少宿主验证|Unknown|
|布局布线质量|PCB_Document.autoLayout/autoRouting 有文档，仍需工程约束算法及复核|Algorithm Required|
无证据时不标 Unsupported。在线验收顺序为指定测试窗口和文档、只读对象计数、授权后用独立测试副本逐项写读比对、原生规则检查、重开核验和恢复。记录宿主版本、输入、前后摘要、错误和限制，不在本目录存工程资料。
