# Spotify 评论 → 修复优先级（CSS 5120 Final Project）

把 1,000 条 Spotify 商店评论变成一张「下个版本先修什么」的优先级表，并在页面上证明这张表值得信：
**标注可靠性**（50 条人工 gold，每类 P/R/F1 + 混淆矩阵）与**排序一致性**（Spearman）。

- 学生：ZHOU Yuzhu (225030222) · Group 7
- 展示：2026-12-10 · 提交：2026-12-17
- 范围与已锁定决定：见 `PROJECT_CONTEXT.md`；逐日计划见 `GUIDE_final_project_11days.md`

## 现在到哪一步了

**Day 1（2026-11-29）完成：地基。** 已经有数据、码本、环境；**还没有** `app.py`（Day 4 才写）。
今天能验证的只有两件事：数据文件对不对、Streamlit 能不能跑。

| 里程碑 | 日期 | 状态 |
|---|---|---|
| 地基：数据 + 码本 + 环境 | 11/29 | ✅ |
| 单条抽取 | 11/30 | ⬜ |
| 批量 + 校验重试（`out/rows.csv`） | 12/1 | ⬜ |
| 网页 v1 | 12/2 | ⬜ |
| 标 50 条 gold | 12/3–12/4 | ⬜ |
| 评测（RQ1/RQ2） | 12/5 | ⬜ |
| 优先级 + 版本（新增/遗留） | 12/6 | ⬜ |
| MCP server | 12/7 | ⬜ |
| Skill + 消融 | 12/8 | ⬜ |
| slides + 讲稿 | 12/9 | ⬜ |

## 目录

```
final/
├── app.py                  # Streamlit 入口（Day 4 建）
├── codebook.md             # ★ 码本 v0：5 大类 / 10 子类 + 判定规则
├── codebook_changelog.md   # 码本每次改动的原因
├── devlog.md               # 每天三行
├── prompts.md              # 开发用提示词（待建）
├── feedback.md             # 12/10 课堂反馈（待建）
├── PROJECT_CONTEXT.md      # 项目约定（给 agent 看的上下文）
├── requirements.txt
├── data/
│   ├── spotify.csv         # 1,000 条 Spotify 评论（12 个版本）
│   ├── gold_50.csv         # 50 条待标注（每星级 10 条，标签留空）
│   └── samples/demo_5.csv  # 现场演示用的 5 条（不与 gold 重叠）
├── src/
│   └── build_datasets.py   # 今天的数据切分脚本（可复现，seed 固定）
├── eval/                   # Day 5–7
├── out/                    # rows.csv（Day 3）
├── logs/                   # repair.log（Day 3）
├── agent_logs/             # 每次会话一段关键交互
├── skill/                  # SKILL.md（Day 10）
└── demo/                   # slides + 讲稿（Day 11）
```

## 怎么跑（Windows）

第一次用，先激活虚拟环境（激活成功后提示符前面会出现 `(.venv)`）

```bat
cd C:\Users\bamboo\Desktop\Term3\5120\final
.venv\Scripts\activate
```

验证环境（Day 1 的验收动作）：

```bat
streamlit hello
```

期待：浏览器打开 `http://localhost:8501`，出现 Streamlit 的官方示例页（有动画和几个 demo app）。看完按 `Ctrl+C` 停掉。

重新生成数据（一般不用跑，除非想验证可复现性）：

```bat
python src\build_datasets.py
```

期待输出 `OK`，并且 `gold_50.csv` 的 50 条 review_id 和上次完全一样（seed 固定为 42）。

## 数据

- 来源：Zenodo `10204232`，*User Feedback Dataset from the Top 15 Downloaded Mobile Applications*，**CC BY 4.0**
- 原始文件：`UserFeedbackData.csv`（15,000 行 / 15 个 App / 每个恰好 1,000 条）
- 本项目只用 **Spotify** 子集：1,000 条、12 个版本、无空值；星级 1★451 / 2★197 / 3★164 / 4★104 / 5★84
- **没有日期字段**，所以不做时间序列；用版本号递增代替时间，且版本要粗化成 5–6 个区间（Day 8）
- 每个 App 是固定抽样的 1,000 条 → 结果一律报**占比**，不报绝对提及量

## 许可与引用

数据 CC BY 4.0，报告与 README 中需注明来源（Zenodo record 10204232）。
