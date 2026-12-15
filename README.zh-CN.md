<a name="top"></a>

<h1 align="center">Agent Collaboration Skill</h1>

<p align="center"><strong>让 Codex、Claude Code 和 Cursor 接力开发、审核和复验，省去来回复制聊天记录的麻烦。</strong></p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.fr.md">Français</a> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#readme-quick-start">运行示例</a> · <a href="#readme-installation">安装</a> · <a href="#readme-validation">实测结果</a> · <a href="#readme-reference">参考资料</a>
</p>

参与者把决策、审核意见和待办事项写入项目里的 Markdown 和 JSON 文件。即使使用不同工具，双方也能从同一份记录接着做。

<a name="readme-quick-start"></a>

## 先跑一次交接

审核者发现问题，开发者修完后重启了会话。收件箱里还有原来的任务，**该再做一遍，还是等对方审核？**

用 Git 和 Python 3.9+ 运行下面的示例。它在临时项目里实际修复一个小问题并运行回归测试，无需模型、API Key 或后台服务。

```sh
git clone https://github.com/longligooo/agent-collaboration-skill.git agent-collaboration
cd agent-collaboration
python benchmarks/demo.py
```

```text
lead -> scout      NEW
scout -> builder   NEW
builder restarts   DUPLICATE
lead inbox         NEW REVIEW
```

开发者已经回复过这条消息。接下来该由协调者审核。调度器在唤醒模型之前就能判断这一点。

<a name="readme-installation"></a>

## 在自己的项目里试试

1. **让工具找到 [SKILL.md](SKILL.md)**。把刚克隆的目录复制或链接到 Codex 的 `~/.agents/skills/agent-collaboration/` 或 Claude Code 的 `~/.claude/skills/agent-collaboration/`。Cursor 可以在项目规则中引用技能的绝对路径。详见[工具配置](references/tool-adapters.md)。
2. **用两个会话打开同一个项目**。两边都要能读写同一份工作目录，包括本地的 `.ai-collab/`。单独克隆两份仓库不会自动同步这些文件。
3. **给参与者起固定的名字**。选一个容易验证的小任务，参考下面的对话。

<a name="readme-tickets"></a>

**会话一 · 协调者 lead**

> 使用 agent-collaboration。你是协调者 lead。请为“标签去重并保留首次出现顺序”写一份规格和一张任务票，要求提供回归测试。写完票先停下。

确认票的内容后，在同一个会话继续。

> 这张票交给 builder。新建 label-order 线程并发布任务。交付后由你亲自审核。你不要改产品文件，也不要提交。

**会话二 · 开发者 builder**

> 使用 agent-collaboration。你是 builder。请检查 label-order 线程，读票和规格，完成本轮改动及自测，把证据交给 lead 审核。不要提交。

回到 **lead**，请它检查 `label-order`，对照票据复核实际改动和测试结果。手动模式下只需提醒对方查看线程，无需复制另一段对话。

<a name="readme-workflow"></a>

## 换了会话，还能找回什么？

| 你关心的问题 | 从哪里查 |
| --- | --- |
| 当初约定交付什么？ | [规格和任务票](references/tickets.md)记录决策和验收条件。 |
| 上轮审核还有哪些问题？ | 每轮保留独立的 Markdown 记录，用固定的问题编号跟踪证据和修复。 |
| 现在轮到谁？ | 每位收件人都有自己的 JSON 通知和已处理消息记录。 |
| 这个版本能验收吗？ | 核对审核结果和必要测试。可选的[编码任务](references/coding-tasks.md)会检查证据和独立审核是否依然适用于当前版本。 |

并行工作分线程进行，同一线程按顺序发布。同一收件人的通知只指向最新一轮。确认收件不会自动通过验收。

<a name="readme-validation"></a>

## 实测结果

我们用 Codex 子代理做了 **54 次小型 Python 任务交接**。两组都可以自由留文件，每组 9 个任务各跑 3 次，审核结束后由新会话接手实施。

| 观测项目 | 普通共享文件 | 使用 Skill |
| --- | ---: | ---: |
| 交付通过全部隐藏用例 | 27/27 | 27/27 |
| 用有效反例发现的预埋缺陷 | 18/18 | 18/18 |
| 换会话后保留既有行为并落实新决定 | 9/9 | 9/9 |
| 重复通知后跳过且未写文件 | 9/9 | 9/9 |
| 请求补发缺失信息的次数 | 0 | 0 |
| 审核原文件保持不变¹ | 9/27 | 27/27 |

两组各通过 **180/180 项检查**。实验统一安排唤醒，没有测量真人操作时间。这批任务未显示交付质量差异。

¹ 事后核对发现，普通组有两批把审核和交付合写在一个文件里，仍保留了审核段落。Skill 组单独保存每次正式审核，交付后仍能校验原文件。

[实验方法和局限](benchmarks/README.md) · [逐次观测记录](benchmarks/results/observations.json) · [复算脚本](benchmarks/score.py)

<a name="readme-automatic-multi-round-collaboration"></a>
<a name="readme-security-and-scope"></a>

## 需要自动交接时

仅写入文件不会唤醒对话。建议先手动跑通，再根据场景选用[已打开会话的通知与监听](references/scoped-listeners.md)或[无人值守协作](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch)。启用前检查各工具权限。共享文件里不要写密钥。收到消息不会自动获得部署、提交或推送权限。

<a name="readme-reference"></a>

[协作示例](references/examples.md) · [角色职责](references/role-workflows.md) · [协作协议](references/protocol.md) · [文件格式](references/artifact-format.md) · [MIT 许可证](LICENSE)
