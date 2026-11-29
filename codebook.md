# Codebook v0 — issue taxonomy for Spotify app reviews

> 版本 **v0** · 建立 2026-11-29 (Day 1) · 状态：**待 Day 5 首次标注时检验**
> 变更记录见 `codebook_changelog.md`。范围与已锁定决定见 `PROJECT_CONTEXT.md`。

## 0. 这份文件是给谁看的

同一套标签要同时给三方用，所以定义必须短到能塞进 prompt、清楚到人能做判断：

1. **模型**：Day 2 起，整份「1. 标签空间 + 2. 类别定义 + 3. 判定规则」会被拼进抽取 prompt。
2. **你（人工标注者）**：Day 5–6 用同一套规则标 50 条 gold，才能和模型对比（RQ1）。
3. **读者（老师/面试官）**：报告里要能一句话说清「什么叫崩溃、什么叫卡顿」。

**一条评论只给一个主标签**（详见 R1）。分析单位 = 一条评论，聚合维度 = 大类 × 版本区间。

## 1. 标签空间

| 层级 | 取值 | 用在哪 |
|---|---|---|
| `category`（主标签，必填） | `stability` / `usability` / `function_content` / `monetisation` / `service_governance` / `none` | RQ1 评测就在这一层（5 大类 + `none` 桶） |
| `subtype`（子标签，选填） | 见下表 10 个 | 只用于错误分析（`eval/ERRORS.md`），**不进 RQ1** |
| `funnel_stage` | `acquisition` / `activation` / `retention` / `monetisation` | Fix List 的「影响环节」列 |
| `severity` | 1–5 整数 | 优先级排序（占比 × 平均严重度） |
| `confidence` | 0.0–1.0 | < 0.6 的行要人工复核，也是报告里的「不可靠区」 |
| `evidence` | 原文逐字引文，≤ 25 词 | 证明标签不是编的 |

**关于 `none`**：它不是第六类「问题」，而是「**没有可执行问题**」的桶。没有它，5★ 纯夸奖的评论会被迫被贴上一个问题标签，RQ1 的假阳性就没法测量。评测时 5 大类各算一遍 P/R/F1，`none` 单独报（见 §7 待确认项）。

## 2. 五大类 / 十子类

每类给三样东西：**定义**、**正例**（真是这一类）、**反例**（长得像但属于别的类——这是减少误标的关键）。

### 1. `stability` 稳定性 — 应用本身跑不动

#### 1.1 `crash` 崩溃
**定义**：应用异常退出、闪退、卡死无响应、启动即崩。判据是 **app 没了/卡住**，不是「播放断了」。
- 正例（`10_41`, 1★）：`Crashes, none stop.`
- 反例（`10_11`, 1★）：`It keeps stopping midway through my songs` → 播放中断，app 还在 → `playback_offline`。

#### 1.2 `performance` 卡顿性能
**定义**：慢、卡、加载久、点击后要等、占内存大。判据是 **能用，但很慢**。
- 正例（`10_16`, 1★）：`sometimes it takes up to 30 seconds to even begin`
- 反例（`10_92`, 1★）：`it closes randomly` → 直接退出是 `crash`，不是慢。

#### 1.3 `playback_offline` 播放与离线
**定义**：播放行为本身出错——跳歌、自动重播、播完不接下一首、没声音、下载了却离线播不了、进度错乱。
- 正例（`10_10`, 2★）：`Offline playlists have a hard time playing offline`
- 反例（`10_74`, 2★）：`4 ads for every 3 songs is too much` → 是广告，不是播放故障。

### 2. `usability` 可用性 — 能用，但用起来别扭

#### 2.1 `navigation` 导航与界面
**定义**：找不到东西、层级太深、改版后不直观、主页组织混乱、多余点击、要求回滚旧版布局。
- 正例（`10_1`, 2★）：`it is just a long line of playlists and podcasts with no organization` / `significantly harder to navigate`
- 反例（`10_13`, 4★）：`you can't create folders for your playlists` → 这是「没有这个能力」→ `missing_feature`。

#### 2.2 `notifications` 通知打扰
**定义**：通知与推送本身的问题——锁屏/通知栏播放控件失效、推送太吵、该通知的不通知。
- 正例（`10_95`, 2★）：`When I show notifications it removes the feature to play the song completely when it stops`
- 反例（`10_8`, 3★）：`you have to listen to ads every few songs` → 界面内广告 → `ads`。

### 3. `function_content` 功能与内容

#### 3.1 `missing_feature` 功能缺失
**定义**：想要的能力不存在，或明确要求「加回来」某个具体功能（文件夹、睡眠定时、歌词、桌面控件、关掉新设计）。
- 正例（`10_13`, 4★）：`On the app, you can't create folders for your playlists.`
- 反例（`10_216`, 2★）：`I am no longer able to quickly find the music and artists` → 是「找不到」→ `navigation`。

#### 3.2 `content_recommendation` 内容与推荐质量
**定义**：推荐/算法质量差（重复、推不想听的、把不想听的塞进歌单）、shuffle 老是那几首、曲库缺歌、搜索匹配不准。
- 正例（`10_52`, 4★）：`the shuffle plays the same handful of songs every time`
- 反例（`10_202`, 1★）：`they need to bring back the previous version` → 指整体改版 → `navigation`。

### 4. `monetisation` 商业化

#### 4.1 `ads` 广告
**定义**：广告的数量/频率/时机/位置烦人；免费层因广告体验差；付费后仍有广告/推广卡。
- 正例（`10_74`, 2★）：`There is too many ads... 4 ads for every 3 songs is too much`
- 反例（`10_111`, 2★）：`Takes my money for minimal work` → 钱与价值 → `pricing_subscription`。

#### 4.2 `pricing_subscription` 定价与订阅
**定义**：价格、涨价值不值、免费/付费差异、试用与取消、订阅条款不清。
- 正例（`10_111`, 2★）：`Takes my money for minimal work, if it works at all.`
- 反例（`10_24`, 1★）：`Ads everywhere, I played one song, and had 3 30 second ads` → `ads`。

### 5. `service_governance` 服务与治理

#### 5.1 `support_account` 客服与账号
**定义**：登录/登出、账号同步、换设备、支付方式绑定失败、被降级/封号、客服无回应或踢皮球。
- 正例（`10_152`, 1★）：`tried updating payment information, but Spotify's barely functional software wouldn't accept the new payment method`
- 反例（`10_41`, 1★）：`Crashes, none stop.` → `crash`。

### 6. `none` 无问题
**定义**：没有可执行的问题——纯夸奖、只描述使用场景、只有情绪没有具体对象。
- 正例（`10_162`, 5★）：`I've been using Spotify for a year now and I love it.`
- 反例（`10_37`, **5★**）：`I don't like the recent updates. I can't access my stations from the homepage now!` → 星级高但有具体抱怨 → `navigation`。**星级不等于标签（R3）。**

## 3. 判定规则

| # | 规则 |
|---|---|
| **R1** | 一条评论 = 一个 `category`。多问题不拆条，避免重复计数。 |
| **R2** | 多个问题时，选「用户会因此卸载/降星的那个」；并列则选着墨最多的；再并列选先出现的。 |
| **R3** | **星级不参与判定**。5★ 可以带抱怨（照标抱怨类），1★ 也可以是纯情绪（标 `none`）。 |
| **R4** | 只标「可执行的问题」。纯发泄、纯描述、纯推荐语 → `none`。 |
| **R5** | 广告体验 → `ads`；价格/条款/值不值 → `pricing_subscription`。 |
| **R6** | 通知与推送行为 → `notifications`；界面内广告位 → `ads`。 |
| **R7** | 布局/找不到/不直观/要求回滚旧版 → `navigation`；某个能力不存在 → `missing_feature`。 |
| **R8** | 慢/卡 → `performance`；播出错（跳、停、无声、离线失效）→ `playback_offline`；app 退出/卡死 → `crash`。 |
| **R9** | 账号访问、支付方式绑定失败、客服 → `support_account`；价格与订阅条款 → `pricing_subscription`。 |
| **R10** | `evidence` 必须逐字摘自评论（可截断，用 `...` 连接，不改写、不拼接）。找不到逐字证据 → `confidence` ≤ 0.4。 |
| **R11** | 犹豫时：先按 R2 选，再把 `confidence` 压到 < 0.6，并把纠结原因写进 gold 表的 `notes` 列。 |

## 4. `severity` 锚点（1–5）

| 分 | 含义 | 例子 |
|---|---|---|
| 5 | 完全不能用 / 丢数据 / 丢钱 | 登不进去、放不出声、被重复扣费 |
| 4 | 核心流程坏了，只能绕 | 每首歌播一半就断、离线下载播不了 |
| 3 | 能力受限，要多次操作或换路 | 找不到歌单、搜索不准、shuffle 乱 |
| 2 | 明显摩擦，但任务能完成 | 广告太多、推送太烦 |
| 1 | 外观/细节抱怨 | 图标丑、深色模式刺眼、文案机翻 |

> 排序用 `占比 × 平均严重度`（Day 8 落地），所以 severity 的绝对校准比精确更重要：**同类之间要一致**。

## 5. `funnel_stage` 影响环节

| 取值 | 含义 | 判定线索 |
|---|---|---|
| `acquisition` | 还没装/刚想装就流失 | 提到「听说/朋友推荐/对比别的 App 后不想试」 |
| `activation` | 装了但没成功用起来 | 首次打开就崩、注册/导入歌单失败、找不到入口 |
| `retention` | 日常使用中被磨掉 | 「用了 X 年，最近…」「一直…」 |
| `monetisation` | 影响付费/续订/取消 | 提到 premium、价格、取消订阅、免费层受限 |

判定顺序：**问题发生在哪个环节会让用户走**。一次崩溃在首次打开 = `activation`；同样崩溃发生在日常使用 = `retention`。`pricing_subscription` / `ads` 默认 `monetisation`，除非评论明确说「因为广告所以不装」→ `acquisition`。

## 6. 输出格式（模型必须返回这一个 JSON 对象）

```json
{
  "category": "stability",
  "subtype": "crash",
  "funnel_stage": "retention",
  "severity": 4,
  "confidence": 0.86,
  "evidence": "Crashes, none stop.",
  "is_new": null
}
```

- `category` 必须是 §1 的 6 个取值之一；`subtype` 必须是 10 个子类之一，**`category = "none"` 时 `subtype` 为 `null`**。
- `is_new` 在抽取阶段一律 `null`：它是**版本层面**的属性（这个版本才出现 vs 之前就有），Day 8 用粗化后的版本区间算，不由单条评论判断。
- 解析失败 → 重试；仍失败 → 记为 `category = "parse_error"` 并写 `logs/repair.log`（不混进统计）。

## 7. 已知歧义 / 待确认（Day 5 标注后回来改）

1. **`none` 桶进不进混淆矩阵？** 暂定：进，作为第 6 行/列单独报，5 大类指标仍按 5 类算。标注 50 条后看 `none` 有多少条再定。
2. **多问题只留一个主标签**会系统性低估总量（例如「又崩又有广告」只记崩溃）。报告 limitations 里必须写。
3. **`playback_offline` 合并了「播放故障」和「离线下载」**，粒度偏粗；如果错标集中在这里，Day 6 拆成两个子类（仍算同一大类，不影响 RQ1）。
4. **shuffle 归 `content_recommendation`** 是权宜：它既是播放行为也是推荐质量。按「用户抱怨的是选歌逻辑」判。
5. **`none` 与低置信度可能混淆**：读不懂的评论标 `none` + 低 confidence，而不是硬猜。
