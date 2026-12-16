# EasyEDA Designer Skill

#嘉立创EDA AI生态热身赛

为使用嘉立创 EDA 专业版的硬件设计者和 AI Agent 提供一套独立的设计与审查流程。核心问题是**画出来的电路和原先想接的电路是否一致**。即使每个引脚都接上了，也可能有两个引脚接反。首版工具可以逐网列出预期端点和实际端点，帮助定位这类差异。

[Skill 入口](SKILL.md) · [目标验收表](docs/acceptance.md) · [开发记录](https://github.com/RicardoZXXX/easyeda-designer-skill/commits/main/) · [上游来源](THIRD_PARTY_NOTICES.md)

## 首版能做什么

| 工作 | 当前能力 | 范围 |
| --- | --- | --- |
| 设计规划 | 梳理供电、接口和机械约束，核对料号、符号与封装映射 | 由 Agent 按设计资料判断，未确认项单独记录 |
| 客户端诊断 | 复用官方探测器，区分未安装、多个版本、未连接、版本不一致等情况 | 只读，诊断不会创建工程 |
| 连接检查 | 检查规范化 JSON 中的重复位号、漏连、重复连接和无效引脚 | 可离线工作，要求所有声明引脚均已分配网络 |
| 网表比对 | 对比两份模型的器件参数、封装和各网络端点，忽略数组顺序 | 需要独立取得实际数据，暂不直接解析 EDA 原生文件 |
| 原理图与 PCB | 提供放置、连线、导入变更、布局布线、DRC 和导出的操作指引 | 实际操作由 Agent 调用本机客户端完成，首版尚未做真实工程联调 |

## 工作方式

**设计意图** → 确认工程范围和器件映射 → 建立预期连接 → **实际工程** → 从编辑器独立回读 → **逐网比较与审查**。

离线检查只需要规范化模型。访问桌面端时，Agent 先确认端点、版本和目标工程，按本机 CLI 帮助查询 API，再通过编辑器会话调用 JavaScript。交付时分别记录网表差异、原理图与 PCB 设计规则检查（DRC）、磁盘文件和会话状态。

网表一致只能说明两份输入对得上。电源余量、信号完整性、机械配合与可制造性仍需依据具体器件资料和实物条件审核。

## 项目结构

| 路径 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) · [agents/](agents/) | 独立 Skill 的工作流程和 Codex 显示信息，标识为 `easyeda-designer` |
| [references/design/](references/design/) | 需求、器件、原理图、PCB 和验收规范 |
| [references/easyeda/](references/easyeda/) | 客户端、API、会话和故障处理 |
| [scripts/vendor/easyeda-cli/](scripts/vendor/easyeda-cli/) | 固定版本的官方 PowerShell、CMD、Bash 检测脚本及来源清单 |
| [scripts/easyeda/](scripts/easyeda/) | 只读客户端诊断入口 |
| [schemas/](schemas/) · [scripts/validation/](scripts/validation/) | 自定义电路模型及连接校验器 |
| [assets/templates/](assets/templates/) | 工程交付报告模板 |
| [tests/](tests/) | 开发自测，客户端部分使用模拟返回值 |

## 运行边界与来源

两个 Python 工具使用 Python 3.10+ 标准库。桌面诊断额外使用 Windows PowerShell 或 PowerShell 7，macOS 和 Linux 使用 Bash。编辑器操作依赖具备 CLI 的嘉立创 EDA 专业版桌面客户端，浏览器版不提供此会话接口。

项目独立维护，随附 [easyeda/easyeda-cli-skill](https://github.com/easyeda/easyeda-cli-skill) 的探测脚本，无需同时加载官方 Skill 或配置 MCP。接口以本机版本为准，参阅[嘉立创 CLI 指南](https://prodocs.lceda.cn/cn/api/guide/cli.html)和[面向 AI 的官方文档](https://prodocs.lceda.cn/storage/texts/api/guide/cli-for-ai.md)。

## 许可

项目采用 [Apache-2.0](LICENSE)。上游版本、原始文件和校验信息见[第三方代码说明](THIRD_PARTY_NOTICES.md)。
