# 06 · 记忆

<!-- title_en: Memory -->
<!-- stage_zh: Part 03 · 核心工程 -->
<!-- stage_en: Part 03 · Harness Engineering -->
<!-- demo: memory -->
<!-- scenario: slip -->
<!-- mode: react -->

## 中文

Context 是这一轮的输入。State 是当前事实。Memory 是可以检索的历史。RAG 只是把检索结果放进上下文，不是一整套记忆系统。

本课把 episode 摘要写进 SQLite。搜索是词集合相交，按最近记录排序，不是向量检索。默认规则策略不会因为检索到经验就改变动作。一次抓取失败可以写成候选经验，不能写成物理定律。

## English

Context is the input for this turn. State is the current fact. Memory is history you can retrieve. RAG only inserts a retrieval into the context. It is not a full memory system.

This lesson stores an episode summary in SQLite. Search is a word overlap, ranked toward recent rows, not a vector index. The default rule policy does not change its action because a memory hit appeared. A missed grasp can become a candidate lesson. It does not become a physical law.

## 代码

```python
# grasp_missed is stored on the episode, then found by the query words.
lesson = "Re-observe after a grasp miss."
```

```bash
python -m robot_agent.cli run --scenario slip --memory examples/memory.sqlite
python -m robot_agent.cli memory --query "grasp missed"
```
