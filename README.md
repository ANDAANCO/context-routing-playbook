# Context Routing Playbook

**给人和 AI 协作者的项目导航与交接方法**

新成员接到「续借成功后，提醒仍按旧日期发送」，从哪里开始？搜索“提醒”能找到通知模板，也可能把人带到一年前的事故报告。更有效的起点是找出**谁决定到期日，谁保存了它的副本，怎样证明副本已经更新**。

这份指南用一个虚构的图书馆带你完成一次交接。只用 Markdown 就能开始。多人共用工作区时再加写入认领，依赖增多后再建索引。

## 快速上手

1. 打开[案例入口](example/README.md)，根据任务选出首读的模块卡。猜一猜谁需要修改，谁只需参与验证。
2. 对照[推演结果](example/review.md)，分别回答“测试环境验证了什么”和“正式环境运行哪个版本”。
3. 复制[模块卡](templates/module.md)和[当前交接](templates/handoff.md)，用自己项目里两件真实任务试走。请一位不了解背景的同事只看入口接手，记下第一次走错的位置。

## 从定位任务到交付

| 要解决的问题 | 留下什么 | 如何判断有用 |
| --- | --- | --- |
| 这件事要读什么、找谁 | [任务路由](docs/routing.md)、模块职责、关系与依据 | 能说出首读顺序、命中原因和停止扩读的条件 |
| 接下来谁能改、改完凭什么交付 | [协作与交付](docs/workflow.md)、写入范围、验证记录与交接 | 下一位能区分已完成事项、待验证假设和当前生效版本 |
| 资料变了，旧结论还能用吗 | [维护与迁移](docs/maintenance.md)、回归用例、复核清单 | 改错路径或替换成品时，流程能指出哪条结论受影响 |

```mermaid
flowchart LR
    A[任务或文件] --> B[定位责任模块]
    B --> C[读规则与现状]
    C --> D{信息够用吗}
    D -->|否| E[沿有依据的关系扩读]
    E --> C
    D -->|是| F[确认写入范围]
    F --> G[修改与验证]
    G --> H[交接与释放]
    H --> I[补一条易走错的路由用例]
    I -.下次任务.-> B
```

## 按需要采用

- **单人维护**。每个模块写清负责、排除、首读和验证方法。把最新状态放在固定位置。
- **多人或多个 AI 并行**。增加[认领单](templates/claim.md)和[验收单](templates/receipt.md)。同一文件只能有一个当前写入方。
- **跨模块改动频繁**。给依赖标方向和证据，记录[长期决策](templates/decision.md)。用[路由用例](templates/routes.md)检查入口是否仍能找到。
- **准备交给 AI**。把[协作指令模板](templates/instructions.md)按实际目录调整后放进仓库的协作说明。所有模板都可以单独使用。

案例里的日期、角色和结论均为虚构。模板不依赖特定编辑器、模型、托管平台或联网服务。

## 可选的本地工具

在解压后的仓库根目录用 Python 3.10 或更高版本运行。只用标准库。

```sh
python tools/guide.py example/map.json --task "续借后旧提醒仍然发出"
python tools/guide.py example/map.json --impact loans
python tools/guide.py example/map.json --check
python -m unittest discover -s tools
```

第一条应找到 `alerts` 和 `loans`，第二条应找到 `alerts` 和 `calendar`，第三条应通过 8 条路由用例。工具只做导航和检查。写入认领、交付放行与历史回收由团队自行管理。

[清单格式与使用限制](tools/README.md)

## 许可

[MIT](LICENSE)
