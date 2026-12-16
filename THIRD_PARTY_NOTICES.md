# 第三方代码说明

## EasyEDA CLI Skill 客户端检测脚本

本项目将 [easyeda/easyeda-cli-skill](https://github.com/easyeda/easyeda-cli-skill) 的客户端检测脚本随 Skill 分发。使用者无需另行安装官方 Skill。当前版本固定在提交 [`0bbcd31`](https://github.com/easyeda/easyeda-cli-skill/tree/0bbcd31e0903db6b4ca2db35129d8a68fea27bb0)，下列文件均保留上游原始字节，采用 [Apache License 2.0](scripts/vendor/easyeda-cli/LICENSE)。

| 上游路径 | 本地副本 | 用途 |
| --- | --- | --- |
| `scripts/detect-easyeda-cli.ps1` | [PowerShell 脚本](scripts/vendor/easyeda-cli/detect-easyeda-cli.ps1) | 检测 Windows 专业版客户端 |
| `scripts/detect-easyeda-cli.cmd` | [CMD 入口](scripts/vendor/easyeda-cli/detect-easyeda-cli.cmd) | 转发参数至同目录的 PowerShell 脚本 |
| `scripts/detect-easyeda-cli.sh` | [Bash 脚本](scripts/vendor/easyeda-cli/detect-easyeda-cli.sh) | 检测 macOS、Linux 及 Windows Bash 环境中的客户端 |
| `LICENSE` | [许可证原文](scripts/vendor/easyeda-cli/LICENSE) | 上游许可条款 |

## 校验和升级

完整提交号和文件 SHA-256 见 [upstream.json](scripts/vendor/easyeda-cli/upstream.json)。在仓库根目录运行以下命令可离线校验四个副本，无需打开编辑器。

```sh
python -c "import hashlib,json,pathlib,sys; d=pathlib.Path('scripts/vendor/easyeda-cli'); files=json.loads((d/'upstream.json').read_text(encoding='utf-8'))['files']; errors=[n for n,h in files.items() if hashlib.sha256((d/n).read_bytes()).hexdigest()!=h]; print(errors or 'OK'); sys.exit(bool(errors))"
```

升级时先审查上游提交差异及许可证变更。按表中路径从同一提交提取原始 Git 对象，保留换行及编码，逐个对照上游文件校验。更新清单中的提交号和散列值、本文链接及任何新增的署名声明，再运行校验和项目测试。若修改上游文件，应在相应文件中注明改动。
