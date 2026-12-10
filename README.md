# Orbit · Follower Outreach Queue

**把一份 follower 名单，变成值得开始的对话。**

逐个阅读 follower 主页很耗时，也不容易回答「为什么要聊、我能给对方什么、第一句话怎么写」。Orbit 根据你的身份、目标和能提供的价值，展示按建联优先级排序的队列：每个人都有双向价值交换、可核对的原帖依据和一条可编辑的 first DM。

> **当前是无需 API key 的 hackathon 演示。** 20 个账号、bio 和帖子全部虚构；默认分数、理由和 DM 是人工编写的预置示例，不是实时 LLM 输出，也不是从 X 读取的真实粉丝。修改个人画像不会重新计算缓存结果。

## 快速启动：不用密钥

需要 **Node.js 22+** 和 npm；本项目使用 Node 24 验证。

当前实现位于 [PR #1 的开发分支](https://github.com/shanminyuan/supabuiderday/pull/1)，尚未合并到 `main`：

```sh
git clone --branch devin/1796930400-orbit-matching https://github.com/shanminyuan/supabuiderday.git
cd supabuiderday
npm ci
npm run dev
```

打开 **http://localhost:5173**。默认就是完整的 20 人模拟队列，不需要 `.env`、模型账号或密钥。

如果已克隆该分支，在工作目录干净时运行 `git pull`，再执行 `npm ci` 和 `npm run dev`。不要覆盖自己或 Claude 的未提交修改。

### 生产构建与本地预览

```sh
npm run build
npm start
```

打开 **http://localhost:3000**。`npm start` 不会自动构建前端，第一次运行前需先执行 `npm run build`。端口冲突时可用 `PORT=3001 npm start`。

开发模式和生产模式都提供前端及相同的 `/api/*` 接口；运行 `npm run dev` 时，不必再启动一个 Node 服务。

## 怎么用

1. 在 **My profile** 填写身份、目标、能提供的价值；默认内容只是可编辑示例。
2. 查看按匹配分降序排列的 20 人队列，或从生成弹窗载入模拟分析结果。
3. 阅读双向价值与引用依据，展开查看 bio 和三条模拟帖子。
4. 编辑 first DM，选择 **Send / Later / Skip**；也可以搜索或按优先级筛选。
5. 导出 JSON，保留本次分析对应的画像、结果、已编辑 DM 与队列状态。

| 操作 | 结果 | 不会做什么 |
| --- | --- | --- |
| **Send** | 复制当前 DM，移入「准备发送」；复制失败不移动 | 不调用 X，不自动发消息 |
| **Later** | 移入「稍后联系」，保留分析与草稿 | 不安排定时发送 |
| **Skip** | 移入「已跳过」，可撤销或放回队列 | 不删除源数据，不拉黑账号 |

「准备发送」只表示已复制，**不代表已发送或送达**。此时草稿只读，放回队列后可继续编辑；改完需再次复制。

状态只保存在页面内存中，刷新会丢失；没有登录、数据库或自动保存。载入演示会重置操作和草稿。导出用于保留结果，当前没有导入恢复功能。

## 匹配机制

优先回答「我能帮对方什么」，而不只是「对方对我有什么用」：

- 对方是否在 bio 或帖子里提出明确需求？你的能力能否回应？
- 对方能带来什么与你目标相关的经验、反馈或机会？
- 是否有具体证据，以及一个低门槛的开聊方式？

不因 VC、大号或头衔自动加分，不编造关系、经历或共同兴趣。

| 输出 | 含义 |
| --- | --- |
| `match_score` | 0–100 的建联优先级，不是成功概率 |
| `Talk now` | 有具体、较强的双向价值 |
| `Nurture` | 有潜在交集，但当前连接理由较弱 |
| `Skip` | 暂无明确相关性，不建议为联系而联系 |

**实现边界：** 演示模式直接展示预置分数；可选实时模式由 LLM 根据提示词综合判断。当前没有实现固定权重的打分公式，也没有经过效果校准。

### First DM 规则

1. 从对方提供的一处具体内容切入。
2. 有真实交换空间时，说明一个自己能提供的小帮助。
3. 以一个容易回答的问题结尾；不恭维，不假装认识。
4. 自然英文，最多 **280 个 Unicode 码点**，中英文与 emoji 都计入。

双向价值与理由使用中文，DM 使用英文。理由必须引用同一个人 bio 或帖子的原文；这只能证明引用存在，不保证推断正确，发送前仍需自己判断。组合 emoji 可能包含多个码点，计数不一定等于肉眼看到的字形数。

本轮输出是 **first DM，不是 cold email**；email 草稿留在 roadmap。

## 数据与代码结构

```text
src/
  App.jsx                 React 队列界面
  styles.css              页面样式
  mock_profiles.json      20 个虚构账号，bio + 3 条帖子
  cached_results.json     与账号一一对应的人工预置结果
  lib/
    analysis.js           默认画像、提示词、校验、模型调用
    analysis.test.js      无需真实密钥的测试
api.mjs                   /api/demo、/api/config、/api/analyze
server.mjs                生产静态服务与 API
vite.config.js            开发环境 API 中间件
.env.example              可选服务端环境变量模板
```

Mock 覆盖 Founder、VC、Student、Creator 和 Other，包含明显相关与低相关账号。用户确认的 X handle 是 `@NovaZhang0102`；默认身份、目标与能力仍为示例，不代表已核实的个人经历。

React 界面使用随应用打包的固定名单，**没有 CSV 上传、粘贴导入或真实 follower 导入功能**。若用 Claude / Streamlit 做 UI，可直接读取两个 JSON 完成无密钥演示，不必连接 Node 后端；实时分析再使用下方契约。

## 可选：真实 LLM 分析

这不是演示的必要步骤。真实请求会消耗服务商额度，需要有模型权限的 OpenAI 或 Anthropic API key。

- **页面输入：** 生成弹窗中展开真实分析，选服务商并输入密钥；只保留在 React 内存中，请求结束或关闭弹窗时清除。
- **本地服务端：** 复制 `.env.example` 为 `.env`，填入 `OPENAI_API_KEY` 或 `ANTHROPIC_API_KEY` 并重启进程；页面密钥留空时使用服务端对应配置。

不要提交密钥，不要使用会进入浏览器构建产物的 `VITE_` 环境变量，不要存入 localStorage / sessionStorage。服务端密钥只用于可信本地环境或有访问控制的部署；当前 API 没有用户鉴权或额度限制。

点击真实分析后，画像与整批 bio / 帖子会发送给所选模型。每批 **一次 provider 请求**，不自动重试；失败保留原队列，不会悄悄改成模拟结果。成功重新分析会替换旧结果、重置操作与草稿；已有编辑或队列操作时先确认。

### 前端 / Claude 接口契约

React 开发服务与生产 Node 服务提供相同的同源接口。独立 Streamlit 可从 Python 服务端请求本地 Node API；不要让浏览器跨端口直连，后端未开放跨域 CORS。

| 接口 | 用途 | 响应 |
| --- | --- | --- |
| `GET /api/demo` | 读取演示数据，无需密钥 | `{ profile, followers, results, mode: "demo", notice }` |
| `GET /api/config` | 查询服务端密钥配置，不返回密钥 | `{ openaiConfigured, anthropicConfigured }` |
| `POST /api/analyze` | 按画像批量分析 1–20 人 | `{ results, model, provider, mode: "live", generatedAt }` |

`profile` 包含 `name`、`handle`、`identity`、`goals`、`offers`；后三项必填，每项最多 2000 字。每个 follower 需要唯一 `@handle`、非空 `bio`、恰好三条非空字符串组成的 `posts`。Mock 另含姓名、角色、分类、地点和颜色，供 UI 展示。

```js
const response = await fetch('/api/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    profile: { name, handle, identity, goals, offers },
    followers,
    provider: 'openai',            // 或 'anthropic'
    apiKey,                        // 可省略，使用本地服务端配置
    model: 'gpt-4.1-mini',         // 可省略；Claude 默认 claude-sonnet-4-5
  }),
});
const data = await response.json();
if (!response.ok) throw new Error(data.error);
// data.results 可传给队列；出错时保留已有结果。
```

每个人的结果结构：

```json
{
  "handle": "@alexbuilds",
  "match_score": 96,
  "i_can_offer": "用金融学习者视角测试产品，提供具体体验反馈。",
  "they_can_offer": "分享 AI research tool 的产品构建经验。",
  "reason": "他写道“Looking for someone who can test our AI research tool”，与我的试用反馈能力有直接交集。",
  "first_dm": "Saw you're looking for finance workflow testers. I can try your research tool from a finance learner's perspective and share feedback. Would a short test be useful?",
  "priority_tag": "Talk now"
}
```

这是结构示例，不代表实时生成。`priority_tag` 只允许 `Talk now | Nurture | Skip`。每个输入 handle 必须恰好出现一次；分数为 0–100 的整数；DM 不超过 280 码点；理由必须用中文引号 `“…”` 包住同一个人原文中 8–80 长度的连续片段。

服务端拒绝未知/重复/缺失账号、非法字段、不合规引用和超长 DM。无效输入、模型报错、超时或无效 JSON 返回 `{ error }`。UI 应保留原队列并明确提供模拟入口，不把缓存标为实时分析。服务端不记录请求正文、模型响应或密钥。

## 验证与已知限制

```sh
npm test
npm run build
```

- **自动测试：** 10 项通过，覆盖数据完整性、原文引用、Unicode 长度、provider 契约、HTTP 错误与缺少构建文件；响应全部 mock，不产生 API 费用。
- **浏览器验证：** 已验证初始队列、排序、证据、搜索、280/281 码点边界、复制式 Send、Later/Skip/撤销及 JSON 导出。
- **待验证：** Claude 后续 UI 修改后的完整回归、移动端、弹窗键盘操作和实时分析流程。真实 OpenAI / Claude 请求尚未用有效密钥执行。

浏览器检查只对应当时的 React 版本，不覆盖其他工具正在修改的 UI。本项目没有 pre-commit hooks。

## MVP 边界与 Roadmap

| 本轮提供 | 后续方向，尚未实现 |
| --- | --- |
| 20 人模拟名单与透明标注的缓存演示 | X OAuth 与经授权的 follower 导入 |
| 双向价值、可核对引用、first DM | 主办方提供的活动参与者名单匹配 |
| 队列操作、搜索筛选、结果导出 | Cold email 草稿 |
| 可选单次 LLM 批量分析 | 真实用户验证与匹配效果评估 |

本轮不做登录、数据库、爬虫、粉丝抓取或自动发送。Orbit 帮你决定值得聊什么，是否联系、在哪里发送，始终由你决定。
