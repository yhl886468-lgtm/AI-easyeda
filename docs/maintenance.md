# 本地维护
1. 用户明确提出框架、技能或规则优化即授权直接执行，无需先报告范围或再次批准。核对用户目标、已有证据及优化映射。反向查询目标路径，列出最小修改集、验证用例、风险及恢复点。依赖唯一来源 manifest.yaml，候选映射只决定调查方向，不能代替因果证据。
2. 使用 python scripts/backup.py backup manifest.yaml config/integrity.json CHANGELOG.md 加上全部将改动的现有相对文件路径。返回的 OPT 编号在根目录同级 AI-easyeda-Backups/framework 下。备份采用逐文件 SHA-256，另存更新原因、旧新版本、授权依据与回归到 CHANGELOG。仅备份指定文件，不打包工程。新增文件单列清单，恢复不自动删除新增项或重建已删除文件。不得依赖此工具恢复 EDA。
3. Skill 入口用 UTF-8，name 与目录一致，description 明确用途，正文含版本、范围、输入、依赖引用、官方使用、执行阶段、检查、异常和交付。只引用正式规范。同步修改 manifest 版本，按需要更新映射、反查、测试和 CHANGELOG。approved 下仅添加去身份化且经批准的经验，明确列入目标 files。
4. 检查实际差异与用户要求，拒绝额外变化。核对后直接执行 python scripts/integrity.py --approved-refresh 和 python tests/run.py，再执行 python scripts/integrity.py。摘要是变更检测，不防恶意篡改。未通过不得发布。每阶段记录结论。
5. 恢复前运行 python scripts/backup.py restore OPT编号 预览。确认后追加 --approved，先备份当前版本，再逐文件替换并复核。多文件非原子，异常需按实际结果核对重放。恢复后重新检查完整性与回归。备份保留在外部，正常设计不读取。
6. 官方更新需单独授权，先完整外部备份旧版及版本清单，再按官方发布摘要核验新包，独立暂存验证后切换。切勿修改发布包源文件。更新后重跑兼容测试和获准的在线测试。
