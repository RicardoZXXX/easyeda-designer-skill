# 目标验收表

[返回项目首页](../README.md) · [查看实际提交](https://github.com/RicardoZXXX/easyeda-designer-skill/commits/main/)

首版优先交付可独立维护的 Skill、官方探测脚本和离线检查能力。表中将代码或文档完成情况与在真实工程上的验证分开记录。

| 编号 | 目标 | 可核查的验收条件 | 首版状态 | 依据 |
| --- | --- | --- | --- | --- |
| A01 | 独立 Skill | 入口声明名称和触发场景，所需参考资料和辅助脚本均在仓库内 | 已完成 | [入口](../SKILL.md) · [元数据](../agents/openai.yaml) |
| A02 | 复用官方检测脚本 | Windows、macOS 和 Linux 的上游脚本有固定提交和散列，含原始许可证 | 文件已核对 | [来源清单](../scripts/vendor/easyeda-cli/upstream.json) · [许可说明](../THIRD_PARTY_NOTICES.md) |
| A03 | 区分安装与可用状态 | 能区分缺失、发行版歧义、断开连接、版本不匹配和探测失败 | 模拟自测通过，待实机联调 | [诊断入口](../scripts/easyeda/client.py) · [开发自测](../tests/test_client.py) |
| A04 | 校验预期电路 | 位号、网络、引脚引用和端点归属异常时返回可定位的错误 | 离线自测通过 | [模型](../schemas/design.schema.json) · [校验器](../scripts/validation/netlist.py) |
| A05 | 比较连接差异 | 排序变化不误报，器件参数和网络成员变化能定位到位号或网络 | 离线自测通过 | [开发自测](../tests/test_netlist.py) |
| A06 | 从原理图取得实际连接 | 独立读取实际引脚和网表，能说明无法规范化的关系 | 已写流程，原生数据转换与实机验证待完成 | [原理图](../references/design/schematic.md) · [验收规则](../references/design/verification.md) |
| A07 | PCB 与生产文件 | 核对板与图纸关联、布线终态、未布通网络、DRC、输出文件和会话 | 已写流程，待实机验证 | [PCB](../references/design/pcb.md) · [交付报告](../assets/templates/report.md) |
| A08 | 开源材料 | 公开源码、中文 README、目标验收表，按真实开发过程保留提交 | 已建立，后续持续记录 | [项目首页](../README.md) · [提交历史](https://github.com/RicardoZXXX/easyeda-designer-skill/commits/main/) |
| A09 | 参赛复现材料 | 至少三个可运行案例及对应安装、运行与预期结果说明 | 暂缓 | 开发自测不计作参赛复现材料 |
| A10 | 演示视频 | 展示真实输入、操作、结果、异常处理及完成范围 | 暂缓 | 本阶段不制作 |
