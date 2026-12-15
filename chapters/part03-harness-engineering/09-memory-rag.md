# 第09章 · Memory 与 RAG

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](08-harness.md) · [下一章](10-context-engineering.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 09`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：区分状态、记忆、知识库、检索和模型内部记忆，实际构建可跨进程读取的经验库。建议 2 小时。对应 HelloAgents 第八章的记忆与检索架构，并结合第19讲空间与反思记忆。

## 9.1 为什么机器人不能只看当前画面

假设一个杯子曾经出现在桌面右侧，随后被纸箱挡住。当前图像不再看到它，但历史位置可以提示机器人下一步去哪里寻找。另一个场景：机器人昨天抓瓶失败，重新观察后成功；今天遇到相似失败，可以检索这条经验。记忆不是把全部图像和日志塞进模型，而是保存可在正确时机取回、仍然适用的信息。

State 保存当前确定事实，如是否持物、状态版本；Memory 保存经历和知识；Context 决定本轮模型看到什么。RAG 是从外部资源检索相关内容并提供给模型的机制，不等于整个记忆系统。历史位置只是假设线索，不能直接当成当前有效位姿。

## 9.2 记忆类型与生命周期

| 类型 | 存什么 | 取水实例 |
|---|---|---|
| Working | 当前任务、最近结果 | 已到厨房、夹爪空 |
| Episodic | 一次任务的完整经历 | 首次抓取失败后成功 |
| Semantic | 事实、属性、规则 | 容器属性、技能前提 |
| Perceptual | 视频、图像、触觉、轨迹 | 抓取失败关键帧 |
| Spatial | 区域、位姿、拓扑关系 | 冰箱、储物间、最后见到位置 |
| Procedural | 技能程序、策略、参数 | pick 的合同与实现 |
| Reflective | 复盘生成的候选经验 | 失败后重新观测 |

这些是工程分类，边界可以重叠。原文从认知科学介绍程序性记忆，并给出多类工程记忆模块；我们额外强调机器人空间、技能与反思经验。模型内部 Memory Bank 又是另一种实现，不一定是可查询的外部数据库。

记忆生命周期：编码（从轨迹抽取事件）→ 存储（原始证据与摘要分离）→ 检索（根据当前任务）→ 整合（从多条经验总结候选规律）→ 更新/遗忘（过期或低价值信息移出热索引）。安全关键失败和隐私数据需要单独的保留/删除策略。一次成功不能证明候选规则在所有场景都成立。

## 9.3 从 Rollout 生成可检索 Episode

主线的完整 trace 保存每一步 request、result、world snapshot。Memory.add 提取场景、status、错误码列表以及一条规则式 lesson。它用 SQLite 持久化摘要，不保存整个视频或视觉向量。完整轨迹应该另存 JSON，生产环境可用对象存储，并为摘要关联 episode ID、传感器记录地址、模型版本和时间戳。

```python
from robot_agent.core import World, Runtime
from robot_agent.memory import Memory
m = Memory(":memory:")
report = Runtime(World("slip")).run()
m.add(report)
print(m.search("grasp missed"))
m.close()
```

`:memory:` 表示仅当前连接的 SQLite 数据库；传入文件路径才能跨进程保留。`Memory.add` 在看到 grasp_missed 时生成 `Re-observe after a grasp miss.`，其他场景生成验收提醒。这是预先写好的摘要规则，不是 LLM 自动从数据发现物理规律。

## 9.4 RAG 基础：检索如何工作

一个典型知识 RAG 流程是解析资料→切分→编码→索引→查询→检索/重排→上下文→模型生成。机器人可以用事件片段而非固定字符长度切分：抓取开始、接触、滑落、恢复、放置与验收。保留原始证据引用，让使用者能够复核摘要。知识检索、空间检索、历史经验检索与技能检索应根据查询意图选择不同来源。

本项目的 `Memory.search` 使用最简单的词集合匹配：将 query 与摘要文本小写化、拆词，统计词集合交集数量，再按近期 id 排序。它不是 BM25 或 embedding，相似但字面不同的词可能匹配不到。没有匹配的条目仍可能出现在 top-k（score=0），实际系统应加入阈值或拒答机制。

进阶常用向量检索：通过 embedding 模型将文本或图像变成向量，用 cosine 相似度排序。文本与视觉的编码器必须适合相应模态；不同模型生成的向量不能直接假定在同一空间。可以使用 Qdrant 存储向量，Neo4j 存储物体、技能、场景及 Episode 的图关系；不需要在基础课同时安装这些服务。

## 9.5 混合检索、MQE、HyDE 与 GraphRAG

HelloAgents 第八章使用语义、时间及图关系联合评分，还介绍多查询扩展 MQE 与假设文档嵌入 HyDE。机器人可先硬过滤本体、夹爪、技能版本、场景与状态时效，再比较语义、视觉、任务与空间相似度。例如 `S=0.4*semantic+0.3*task+0.2*visual+0.1*recency` 只是待校准示例。不要让高语义相似度压过硬性可执行条件。

查询“透明瓶抓取失败”可以扩展为“深度异常”“抓持滑落”“夹爪未持物”。MQE 提高检索覆盖；HyDE 用假设性经历改善语义匹配，但生成的假设不是诊断证据。GraphRAG 可沿 Episode→Object→Skill→Robot 查询适用策略；空间位置需要坐标系和更新时间，图关系并非永久真理。

```mermaid
flowchart LR
 Q[当前失败与任务] --> H[本体 / 版本 / 时效过滤]
 H --> R[文本 / 向量 / 图检索]
 R --> S[重排与证据引用]
 S --> C[Context Builder]
 C --> P[Planner proposes]
 P --> V[Gateway and Evaluator]
```

## 9.6 实验：跨进程记忆

```bash
python -m labs.run 09
python -m robot_agent.cli run --scenario slip --memory examples/memory.sqlite
python -m robot_agent.cli run --scenario normal --memory examples/memory.sqlite
python -m robot_agent.cli memory --query "grasp missed"
```

第09章实验在临时目录建立文件数据库、写入两条经历、关闭再打开并查询。期望含 grasp_missed 的记录排名靠前。CLI 的数据库会留在 examples/，多次运行会累积记录；该文件应保持在本地。规则策略不会读取记忆并改变行为，只有 LLMPolicy 会把检索摘要放入 Context。故当前实验验证的是存储与检索链，不是 RAG 提升成功率。第10章进一步观察检索结果怎样被预算筛选。

## 9.7 如何评估记忆真的有价值

检索层指标：Recall@K（相关经验中多少被取回）、Precision@K（返回结果中多少相关）、MRR（首个正确结果排名倒数的平均）、延迟、存储开销。任务层指标：成功率、失败恢复率、重复错误比例、Token 开销。固定环境、策略和评测种子，对比无记忆、相关记忆、错误记忆、随机记忆，才能证明效果来自记忆而不是额外模型能力。不要用模型自评代替实际任务结果。

前沿阅读：[ReMEmbR](https://github.com/NVIDIA-AI-IOT/remembr) 时空检索、[RoboMemory](https://arxiv.org/abs/2508.01415) 多记忆、[REFLECT](https://robot-reflect.github.io/) 分层失败摘要、[MemoryVLA](https://arxiv.org/abs/2508.19236) 内部感知认知记忆、[RoboMME](https://robomme.github.io/) 记忆评测。它们分别解决不同问题，不是同一种数据库架构。

## 9.8 练习与参考答案

1. 查“grasp missed”和“unknown word”，比较 score。后者可能全为0但仍返回近期记录，应加阈值。
2. 如何保存一次真实机器人失败？保留原始图像、动作、状态、时间戳、版本，抽取错误码和摘要，建立索引引用；不直接将推测写成事实。
3. 空间记忆发现水瓶在昨天的位置，能否直接抓？不能；先重新观察确认当前状态与坐标系。
4. 忘记策略是否只删除失败？不是，失败可能最重要。应结合冗余、适用性、隐私及安全记录策略。

**本课交付**：一个 SQLite 经验库、至少两条检索记录、一份记忆评测方案。可删除自己生成的教学数据库重置实验；真实家庭数据需依权限、保留策略和衍生索引共同管理。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](08-harness.md) · [下一章](10-context-engineering.md)
