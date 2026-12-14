# Evoxis

**换一个编程 Agent，也能从上次停下的地方继续。**

Evoxis 是一套可安装的 AI 编程 Skill。它让不同的 Agent 从项目文件里找回决策、任务和验证证据，接着已有进度开发，并把这次学到的东西留给下一次。

[快速开始](#快速开始) · [不同 Agent 怎么用](#不同-agent-怎么用) · [交接示例](#一次真实的交接) · [设计原则](docs/design.md) · [路线图](docs/roadmap.md) · [MIT](LICENSE)

## 为什么叫 Evoxis

**Evo** 取自 *Evolution*（演进），**xis** 取自 *Praxis*（实践）。我们把两个词合在一起，是因为每次开发都有两份值得保留的成果。一份是能运行的软件，另一份是团队下次可以直接复用的判断。

一次修复可以留下防止问题重现的测试。一次技术选型可以留下放弃其他方案的理由。即使换了会话、模型或开发者，这些经验也能继续发挥作用。

*Learn. Apply. Evolve.*

## 一次真实的交接

Evoxis 起源于 Xagent 的多仓开发。桌面插件与服务端、iOS、Android 各有自己的仓库。随着参与的 Agent 增多，人反而成了负责转述项目历史的那一个。为什么当初选了这个方案？哪个端已经验收过？还有哪些结果只在模拟器上看过？

我们用一个问题做了接手演练，接手的 Agent 看不到之前的聊天记录。

> iOS 长会话滚动时发热，准备优化渲染。要给三个仓库都建任务吗？

它找到了原有的 `IOS-TASK-004`，确认真机测量仍待完成。下一步是在同一台设备、同一段长会话上对比帧耗时和 CPU，再检查输入和流式输出。只有证据表明其他端也需要修改或独立验证时，才关联相应任务。

**这次交接省下了重新讲背景和重复建单的工作。** 性能问题仍需实测。Evoxis 希望让每次接手都能分清这两件事。

## 快速开始

使用已有的编程 Agent 即可。安装器和本地工具只需要 Python 3.9+ 标准库，不需要额外的 API Key 或后台服务。以下命令适用于 macOS 和 Linux。

```sh
git clone https://github.com/ljx149/Evoxis.git
cd Evoxis
```

如果已下载源码，直接进入含 `install.py` 的目录。按下表选择一种方式安装，再回到**你真正要开发的项目**打开 Agent 会话。

## 不同 Agent 怎么用

| 编程工具 | 在 Evoxis 源码根目录执行 | 在目标项目里调用 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `python3 install.py "$HOME/.agents/skills"` | 输入 `$evoxis`，后接任务 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python3 install.py "$HOME/.claude/skills"` | 输入 `/evoxis`，后接任务 |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `python3 install.py "$HOME/.gemini/skills"` | 运行 `gemini skills list` 确认发现，再在会话中说明要使用 Evoxis 和任务目标 |
| DeepSeek Harness（DSH） | `python3 install.py "/目标项目绝对路径/.dsh/skills"` | 在该项目中使用启用了 `dsh-skill-filesystem` 的配置，要求 Agent 加载 `evoxis` 后执行任务 |
| 其他能读取本地文件的 Agent | 可以直接用源码，见下方手动方式 | 明确指定入口文件和目标项目 |

DSH 示例需要把占位路径换成目标仓库根目录，安装结果仅对该项目生效。若未启用本地 Skill 发现，可使用下方手动方式。

Codex 和 Gemini CLI 都可读取 `~/.agents/skills`，同时使用时可共用一份。若旧版 Evoxis 已装在 `~/.codex/skills` 等可用目录中，更新时沿用原路径，避免重复发现。安装器参数是父目录，它会自动创建 `evoxis/`。

### 第一次试用

在 Codex 中输入以下内容。换成 Claude Code 时，把开头替换成 `/evoxis`。使用 Gemini CLI 时，以「请使用 Evoxis」开头。

```text
$evoxis 只读接手当前项目。找一个尚未验收的任务，告诉我它的原始编号、
已验证的结果、还缺什么证据，以及下一步怎么验证。不要修改文件。
找不到可靠记录时，请直接说明。
```

### 手动加载

如果宿主无法自动发现 Skill，在 Evoxis 源码根目录运行 `pwd` 取得绝对路径。确保 Agent 可以读取该目录，再在目标项目发送下面的请求，替换尖括号中的路径。

```text
请读取 <Evoxis 绝对路径>/skills/evoxis/SKILL.md，按这个文件所在目录
解析参考资料和脚本。以当前工作区为目标项目，只读检查 README 中的
安装步骤与实际脚本是否一致，列出证据和最小验证办法。
```

宿主的目录权限和版本会影响加载。可让 Agent 报告实际读取的入口和同目录下的 `VERSION`。只复制 `SKILL.md` 会遗漏工具、模板与参考文档。

## 在日常开发中怎么用

| 你可以这样问 | Evoxis 引导 Agent 做什么 |
| --- | --- |
| 这个项目从上游独立出来了，帮我检查发布流程 | 从文档追到脚本和 CI 触发条件，区分旧说明与真实发布风险 |
| 修一下设置页文案 | 检查资源同步和差异，无需新建需求文档 |
| 这个接口为什么要保留旧参数？ | 查找架构决策记录（ADR）、兼容约束与重新评估条件，缺少依据时标明未知 |
| 客户端要新增一个服务端接口，帮我拆任务 | 指定业务归属、接口责任、兼容策略和联调人，只关联实际交付方 |
| 这次修复可以发布了吗？ | 分开核对开发、测试、验收、发布和上线验证，报告缺口 |
| 把这次排障经验留给下一个 Agent | 提炼适用条件、证据和回归办法，交由用户确认后复用 |

已有 Issue、PR 或任务表可以继续用。选择 Markdown 时，TODO 和 DONE 只放索引，详情保留在原位置。小改动可以只留提交说明。[查看可复制模板](skills/evoxis/assets/records.md) · [跟着示例走一遍](docs/examples.md)

## 经验如何保留

- **团队知识**留在项目的测试、需求详情、问题复盘和 ADR 中。能够访问这些文件的 Agent 可以复用它们。
- **个人偏好**默认放在 `~/.evoxis/`，可用 `EVOXIS_HOME` 指定位置。项目专属设置放在项目的 `.evoxis/` 中。
- **经验需要审核**。只有标记为 `approved` 且标签匹配的经验才进入检索结果。Agent 仍需核对依据，经验不能授予推送或发布权限。V1 不会自动上传经验或改写自己的核心。[配置示例](skills/evoxis/references/memory.md)

<details>
<summary>本地工具、升级与恢复</summary>

从 Evoxis 源码根目录运行以下示例。默认检查当前目录，把 R 改为实际项目路径即可检查其他项目。

```sh
S="$PWD/skills/evoxis"
R="$PWD"
python3 "$S/scripts/evoxis.py" inspect "$R"
python3 "$S/scripts/evoxis.py" check "$R"
python3 "$S/scripts/evoxis.py" context "$R" --topic reconnect
python3 "$S/scripts/evoxis.py" init "$R"
```

`inspect` 列出常见入口，`check` 检查约定格式的任务索引，`context` 检索相关偏好和经验。`init` 默认预览，仅在需要新建索引时加 `--write`。零条匹配不代表所有任务已完成。[工具边界](skills/evoxis/references/tools.md)

更新时在可信新版源码根目录执行原安装命令并加 `--update`。安装器检查文件清单，检测到核心被改动、缺少清单或存在软链接时拒绝覆盖。请先手工比对差异。相同内容重复安装不会修改文件。

旧核心备份在 `${EVOXIS_HOME:-$HOME/.evoxis}/backups/`。恢复时先停用相关任务，保留当前副本，将可信备份解压到空目录并核对后，再整体放回。外部数据需独立备份。卸载时仅移走安装目录中的 `evoxis/`。避免并发更新。第三方强制覆盖、断电恢复、数据迁移与自动合并不在安装器的保护范围内。

</details>

## 愿景

我们希望开发者可以自由切换 Agent，也能和新的团队成员协作，而无需反复讲述项目历史。衡量进步的方式很具体：接手者多久能正确定位问题，多少调查可以复用，哪些回归在交付前就被发现。

**V1.0.0** 提供可独立使用的工作流、模板、离线检查工具和本地经验检索。代码执行与设备操作取决于宿主能力和用户授权。

**接下来**，核心将保持通用，专业方法通过可选知识包提供，模拟器操作等能力交给单独授权的执行插件。未来再探索团队经验共享和多 Agent 调度。这些能力仍在规划中。

[设计取舍](docs/design.md) · [版本路线与验收标准](docs/roadmap.md) · [维护者与下一位 Agent 入口](AGENTS.md)

## 参与开发

在源码根目录运行 `python3 -B -m unittest discover -s tests -v`。欢迎带着可复现的交接问题、测试用例或改进建议参与。提交案例前请移除账号、密钥、内部地址和真实会话内容。

[MIT License](LICENSE) · Copyright © 2026 Joseph
