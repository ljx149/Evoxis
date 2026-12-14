# Evoxis · V1.0.0

**Learn. Apply. Evolve.** 让每次开发的经验都能被下一位 Agent 继承。

让新接手的编程 Agent 从项目证据出发，用尽量少的阅读、沟通和记录完成一次可验证的交付。适合独立开发者、维护多个仓库的小团队和准备引入多 Agent 的项目。中文工作指南，可按项目语言输出。

**第一次试用**　把下面这句话交给已加载本 Skill 的 Agent。

> 使用 $evoxis，只读接手当前项目。选一条实际交付路径，指出最影响交付的三个风险，附证据和最小验证办法。资料不足时宁可少报，不修改文件。

## 安装

下载整个项目，在含 install.py 的根目录执行。核心文本可直接阅读，辅助脚本用 Python 3.9+ 标准库，无需联网、API Key、第三方依赖或后台服务。安装前先审阅来源和脚本。

```sh
python3 install.py "${CODEX_HOME:-$HOME/.codex}/skills"
```

参数为宿主读取的 Skills **父目录**。脚本安装其中的 `evoxis/`。其他支持 SKILL.md 的宿主按自身配置指定目录。若宿主不支持自动发现，可明确要求 Agent 读取 [SKILL.md](skills/evoxis/SKILL.md) 并按其中的相对路径工作。仅复制单个 Markdown 会丢失工具、模板和参考文档。

安装后在新的会话中显式调用 `$evoxis`，让 Agent 报告加载的入口路径和 VERSION。宿主是否自动触发由宿主决定。不要把源码仓库根目录当作单个 Skill 目录。安装到个人目录无需在每个项目重复安装。

## 拿来就用

| 你希望做什么 | 可直接发送的任务 |
| --- | --- |
| 接管二开项目 | 检查 README、贡献规范和自动化配置是否仍指向上游。先列证据，不动历史和发布行为。 |
| 执行一次轻量修复 | 修复设置页错别字。检查资源同步和差异，不创建新流程文件。 |
| 判断工作归属 | Android 想参考 iOS 的列表交互。查现有编号和决策，给出最小验收范围。 |
| 跨仓开发 | 客户端需要新接口。先说明归属、参与仓、兼容策略、并行边界和实际应测的版本组合。 |
| 接手与验收 | 查当前模块尚未验收的场景，区分开发、测试、验收、发布和上线验证，给下一位 Agent 留一句可执行交接。 |
| 复盘 | 从本次修复提取可复用经验，给候选和适用范围，不写入数据，等我确认。 |

以上示例可加 `$evoxis` 前缀。日常无需记命令。已有项目保留原有规范、Issue、CI 和文档位置。

## 先用命令做只读检查

以下命令从发行源码根目录执行。将 R 换成项目绝对路径。

```sh
S="$PWD/skills/evoxis"
R="$PWD"
python3 "$S/scripts/evoxis.py" inspect "$R"
python3 "$S/scripts/evoxis.py" check "$R"
python3 "$S/scripts/evoxis.py" init "$R"
```

inspect 定位入口，check 只检查约定格式的任务索引。新项目没有索引时显示 missing_indexes 属正常结果。init 默认只预览，明确需要新表时才加 `--write`。看[真实样例](docs/examples.md)和[工具边界](skills/evoxis/references/tools.md)。

## 更新与本地经验

- 从可信来源取得新版完整目录，先读变更并备份本地数据，再从新版根目录运行 `python3 install.py "${CODEX_HOME:-$HOME/.codex}/skills" --update`。不自动下载或发布。
- 核心目录保存安装清单。相同内容重复安装不做变更。直接改动核心、增删文件、发现软链接、遇到手工安装或缺失清单时拒绝覆盖。请将本地差异转到外部配置、项目约定或私有分支，再决定是否替换。切勿直接清空目录。
- 更新时旧包备份到 `${EVOXIS_HOME:-$HOME/.evoxis}/backups/`。如需恢复，将可信的旧包备份解压到空目录，核对内容，关闭使用中的任务，保留当前副本，再将解压目录作为完整 Skill 目录放回。勿并发更新。脚本不处理断电恢复、跨版本数据迁移或自动合并。
- 个人偏好和项目经验[分别存储](skills/evoxis/references/memory.md)。备份只包含旧核心，外部数据需单独备份。第三方平台强制覆盖安装目录时，本安装器不能介入。卸载时仅移走安装的 evoxis 目录，保留外部数据由用户决定是否删除。

## 继续开发

- 新维护者或新 Agent 先读 [AGENTS.md](AGENTS.md)，再读[设计与边界](docs/design.md)、[版本路线与验收](docs/roadmap.md)。
- 推荐阅读入口是 [核心工作流](skills/evoxis/SKILL.md) 和[最小模板](skills/evoxis/assets/records.md)。运行 `python3 -B -m unittest discover -s tests -v` 做回归。
- 当前交付为可分发源码草案，尚未选择开源许可证或发布渠道。公开分发前请维护者确定授权条款和版本来源。
