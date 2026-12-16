# 专业版桌面客户端操作

以[官方 CLI 指南](https://prodocs.lceda.cn/cn/api/guide/cli.html)和[面向 Agent 的工作流](https://prodocs.lceda.cn/storage/texts/api/guide/cli-for-ai.md)为参考。签名、可用方法和版本以用户本机的帮助为准。网页版不能提供这一套桌面会话。

## 探测

`scripts/easyeda/client.py` 只读取官方探测器输出。Windows 使用 PowerShell，macOS 和 Linux 使用 Bash。探测器会调用候选程序的 `--help` 和选中程序的 `doctor`，不主动打开工程。其顶层 `ok` 仅说明发现安装，封装脚本会进一步检查 `selected.cliCapable` 和 `doctor.raw` 的结果。

| 探测状态 | 处理 |
| --- | --- |
| `ready` | 同一发行版的客户端与桥已连接，继续确认工程、窗口和文档 |
| `not_found` / `cli_unavailable` | 检查专业版桌面程序的路径、版本和帮助输出。仅在用户委托时安装或升级软件 |
| `ambiguous` | 同时发现国内版和国际版。按下方原始脚本命令读取 `installations`，根据用户指定的发行版选取支持 CLI 的 `executable`。未指定时先问清楚，再对选中路径单独执行 `doctor` |
| `disconnected` | 当前没有可用桥。若用户要求创建或打开工程，确认目标后可用 `open` 建立窗口，再查 `doctor`。仅诊断时直接报告 |
| `version_mismatch` / `version_unknown` | 比对安装版本、运行中客户端和桥的版本。不要操作无法确定归属的会话 |
| `detector_error` / `doctor_error` | 检查解释器、脚本执行条件及原始 CLI 错误。不要把执行失败报告为未安装 |

缺少 Python 时，可直接在 Skill 根目录使用上游脚本并按同样的条件核对结果。Windows 执行 `powershell.exe -NoProfile -File scripts/vendor/easyeda-cli/detect-easyeda-cli.ps1 -Doctor`，macOS 或 Linux 执行 `bash scripts/vendor/easyeda-cli/detect-easyeda-cli.sh --doctor`。原始检测输出可能包含本地路径，分享前清理个人信息。

## 会话与调用

1. 国内版命令名为 `lceda-pro`，国际版为 `easyeda-pro`。始终使用所选路径。先看 `--help`，再看具体子命令的帮助。按关键词、类名、方法名逐级缩小 `doc api` 查询，避免加载整份 API 目录。
2. 记录 `session list` 初始列表和目标路径。已有目标窗口时确认路径和工程身份后复用。新开窗口用 `open`，已有本地工程按帮助提供 `--path`，保存返回的 `value.sessionId`。路径相同的工程不要开两个写入窗口。
3. 新建时通过项目 API 创建工程、原理图、图页、PCB 和 Board 中本任务需要的部分，回读各自 ID。对已有工程先读文档树，禁止默认取第一个板或第一页。
4. 使用 `invoke --session <ID> --code-file <JS路径>`。脚本是编辑器内异步函数体，显式返回可序列化的结果。通过参数传入外部数据，不把器件值、路径或用户文本拼进可执行 JS。
5. 文档层接口依赖打开的文档。调用 `dmt_EditorControl.openDocument` 后等待 `waitForDocumentReady`，核实活动文档。原理图 Source 接口使用显式的工程和页面标识。
6. 检查进程退出码、JSON 顶层 `ok`、`value` 中的返回值和错误。若请求超时，编辑器内脚本可能仍在执行。查询现有图元或作业，判断是否需要重试。
7. 只在本次任务写入后保存并确认落盘。只读审查和导出不要顺带保存用户的其他修改。按本机 `session --help` 只关闭本轮创建、无需保留且无未保存变更的会话，重新列出会话确认。不要关闭整个客户端或用户其他窗口。
