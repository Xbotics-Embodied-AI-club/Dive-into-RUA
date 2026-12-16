# OpenRUA · 环境与安装

以官方仓库与 [openrua.sh](https://openrua.sh/quickstart) 为准。本页只列学习检查清单。

## 建议准备

1. 能运行 Docker 的 Linux 主机（或官方支持的等价环境）。
2. 确认是否需要 ROS 2、仿真器镜像与 GPU；按官方文档安装，不要猜测版本。
3. 准备可用的 Coding Agent 运行时（Codex / Claude Code 等），密钥只放本地环境变量。
4. 先跑官方 smoke / quickstart，再改任务。

## 与 Dive-into-RUA 的衔接

| 本仓库已学 | 进入 OpenRUA 时对照 |
|---|---|
| 第02章 JSON / Tool Calling | Agent 如何发起程序与命令 |
| 第04章仿真层次 | OpenRUA 的仿真/真机接口属于更高保真层 |
| 第08章 Gateway | OpenRUA 把大量约束下放给原生 ROS 与工作区 |

## 常见问题

- **装不上依赖：** 停在官方 issue / docs，不要把失败包装成本仓库必修失败。
- **没有 GPU：** 先完成文档阅读与架构对照；是否支持 CPU-only 以官方说明为准。
- **Windows：** 优先 WSL2 / 远程 Linux；本专区不提供未验证的 Windows 原生安装脚本。
