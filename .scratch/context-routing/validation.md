# 协作规则精简验证

2026-12-14，基线 `1c68b1e`，Windows，Python 3.12。仅改技能入口和参考文档。未调整测试、运行代码、协议字段、状态机或工具配置。

## 规则文本量

对 UTF-8 文件统一换行后，按下表顺序拼接原文，使用本地 `tiktoken` 的 `o200k_base` 分词。只计技能规则，不含票、项目规范、代码、回合、工具返回包装和模型输出。短路径假定能按章节读取、没有依赖、未启用编码验收档案。缓存、费用与实际长期会话占用未测。

| 读取范围 | 基线 token | 更新后 token |
| --- | ---: | ---: |
| 入口 | 5,606 | 2,023 |
| 普通实施 | 10,913 | 3,507 |
| 代码修订，含交接示例 | 10,913 | 3,644 |
| 代码审核，含实施分级 | 10,913 | 3,866 |
| 独立验证 | 10,913 | 3,363 |
| 开发者把所需文件全读 | 12,951 | 7,072 |

- 基线按章节读取取入口、完整 protocol、tickets 的「按角色执行任务」和 artifact-format。四文件全读为 12,951。
- 更新后按章节读取取入口、protocol 的 Processing Algorithm 至 Concurrency、role-workflows 的「共同约束」及相应职责。实施另查类型、动作和状态三节时合计 4,000。全读入口、protocol、role-workflows 为 7,072。
- 更新后五份文件全读为 10,045。协调者初次派工按需约 7,023，含票据、风险和测试分级、权限、标识符和通知章节。角色、交付物、依赖或风险变化会追加所需章节。

## 规则和场景

- 最终安装位置通过 `quick_validate.py`。从入口和 references 检查 69 个本地链接及锚点。对照 CLI 枚举核对 9 类回合、11 种动作、10 种状态和 7 种角色。逐行比对原角色表的 14 条前后检查。scripts、tests、ui、agents 四个目录共 88 个文件的 SHA-256 与原副本一致，排除解释器缓存。
- 两个独立会话分别从旧版和候选版回答同一组 12 题，核对关键决策。覆盖缺票、反馈与重复项、协调者权限、风险升级、依赖与浏览器、并行修订、档案恢复与独立性、通知、无人值守、项目教训、界面启动和终态。未发现候选版在这些判断上放宽条件。
- 另查 8 个边界场景，结合独立路由审核修正了代码审核权、用例送审、研究票交付、非 Codex 监听、修订类型等入口。新会话按修订后的链接再答 8 题，能定位上述规则。此项为定性推演，未以答题数量折算任务成功率。
- 使用临时项目从 Markdown 提取入口的 inspect 及 examples 的四条命令，执行四回合。验证拒绝过期 UUID、动作不一致和重复轮次，成功发布自动记账，重复检查不写文件，协调者无代码编辑权，取消后只确认一次。最终安装位置复跑通过。
- 实际模拟一次五回合协作。协调者把未批准的可配置归一化建议混入只修剪首尾 ASCII 空格的票。开发会话只修改展示函数和回归测试。协调者亲查代码和测试，重跑 5 项通过。独立验证会话另比对 10 组输入、预期、展示值和原值，保留制表符、换行及非 ASCII 空白。验收复核通过后才关闭模拟票。验证者只 ACK 终态，重查为 DUPLICATE。开发者曾猜错清单名，已在入口补齐 thread.json 路径。

## 回归及限制

在两份隔离快照分别运行 `python -X utf8 -B -m unittest discover -s tests -p 'test_*.py' -v`。每份独立临时目录和 UI 主目录，关闭系统和全局 Git 配置。整套测试覆盖运行程序，无法直接衡量指令理解。候选版全量测试期间仍在收紧文档，最终文本另做结构、真实命令及重点回归。

| 初次同环境全量对照 | 总数 | 通过 | 断言失败 | 错误 | 跳过 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 旧版 | 598 | 497 | 18 | 32 | 51 |
| 候选版 | 598 | 495 | 19 | 33 | 51 |

- 594 项前后状态相同。四个差异项两版各交替复跑 3 次。`test_concurrent_claim_has_one_winner`、`test_new_capture_is_local_ignored_and_still_changes_recovery_fingerprint`、`test_previously_published_private_modification_is_excluded_without_deletion` 复跑均通过。UI 的 `test_final_validation_timeout_does_not_publish_a_new_version` 在这三轮旧版失败 1 次、候选版失败 3 次。另按新、旧、旧、新各 5 次单独运行，旧版 9/10 通过，候选版 8/10 通过。失败时均在 30 毫秒预算内只到达一次指纹调用，断言需要两次。保留该波动，不据此判定已修复。
- 首轮共同报错中 21 项依赖可供克隆的 Git 仓库，快照缺少 .git。改用临时本地克隆后旧版 18 通过、2 报错、1 跳过，候选版 19 通过、1 报错、1 跳过。两项异常对照复跑后，过滤器与钩子用例两版均通过，`run.sh` 可执行位比较两版均报 KeyError。跳过项限 POSIX 字节文件名。
- 另有 28 项共同失败或报错，涉及提供商探测与兼容性 16 项、shell 适配器 2 项、并发任务写入 2 项、UI 7 项、watch 的 Git 同步 1 项。未对这些既有异常逐一定位根因，也未改脚本或跳过断言。
- 两版的 test_collab、test_task_model、test_simulated_collaboration_e2e、test_listener_policy、test_manual_ingress、test_thread_session_feedback、test_human_events、test_task_discovery 合计均为 131 通过，1 项因 Windows 符号链接权限跳过。
- 在最终安装目录的 tests 下重跑 `python -X utf8 -B -m unittest -v test_collab test_listener_policy test_thread_session_feedback test_simulated_collaboration_e2e`，20 项全部通过，包含 5 项端到端协作。

本次未操作真实用户协作线程、授权外部提供商或对长期生产会话做随机对照。所测范围内未观察到稳定的新协作规则退化，不能由此保证所有客户端和长任务表现一致。
