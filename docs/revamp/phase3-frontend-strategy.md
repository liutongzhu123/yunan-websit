# 云安华通官网改版 · Phase 3 前端实现策略（定稿）

> 前置：Phase 1 视觉规范、Phase 2 信息架构。本篇为「Astro SSG vs 原地演进」两版论证后的**最终裁决定稿**。事实基线（主理人核查）：全站 40 个 HTML（根目录+blog/products/resources）、CSS 2155 行、原生 JS 625 行、零构建链；assets/fonts 为空——Noto Sans SC/Inter 声明而未加载，渲染全凭客户端系统字体；site-render.js 数据绑定 + admin 草稿已是可用的轻量 CMS；核心重设计页约 10 个（Phase 2 新增 8 页 + 重写 4–5 页），其余为内容页。本篇只做策略，不写组件代码。

---

## 一、最终裁决：原地演进，不引入框架与构建系统

**结论：维持纯静态手写站，以 git 化 + tokens 分层 + 模板骨架 + Python 批量脚本完成组件化升级。** 对 Astro 方案（本作者此前主张）的逐条裁决：

| Astro 方案论据 | 裁决 |
|---|---|
| 构建产物是纯 HTML，"浏览器直接打开"仍可满足 | **不成立（决定性反例）**：Astro 默认产出绝对路径资源引用（`/assets/…`），file:// 协议下解析到磁盘根目录直接白屏；改相对路径属非官方支持的 hack，对无专职前端的团队是长期地雷。手写站相对路径天然成立，离线/内网演示零风险 |
| 30+ 页维护成本爆炸，必须组件化 | **痛点真实但已对冲**：40 页中 30 页内容页不动；全站级改动集中在 nav/footer——Python 批处理脚本一次解决（站点已有 build_rss.py/save-content.py 脚本化先例），不需要框架 |
| 博客需要 Markdown 内容集合 | **不需要**：admin + data-bind 流程已覆盖内容生产；新增博文用脚手架脚本从 page-template 生成即可，且避免博客 URL 迁移风险 |
| 默认零客户端 JS，性能好 | **无差异**：手写站本来就近零 JS，此项非差异化收益 |
| 部署链路不变（scp → Nginx 直出） | 双方相同，不构成选型理由 |
| Next.js | 双方一致否决：无登录、无动态服务端需求，React 心智 2 人团队养不起 |

**放弃 Astro 的根本原因**：其全部收益（组件复用、内容集合、自动 sitemap）服务的是"高频改版"场景；本站实为"一次集中改版 + 低频内容更新（走 admin）"场景。为此引入的构建链维护、file:// 风险、框架心智集中到 1 人的单点依赖，成本大于收益。原地演进以 80% 的成本获得 SSG 约 90% 的工程纪律，且每一分都落在团队既有技能上。

**重评触发条件（防止日后反复摇摆）**：满足任一才重启 SSG 讨论——① 页面总量 >60 且非博客类模板页持续增长；② 引入专职前端；③ admin 流程无法支撑更新频率。在此之前禁止再议框架。

## 二、演进路线的四项工程化升级（双方共识，全部保留）

1. **git 化（最高优先级）**：现状 tar.gz 手工备份不可接受。`git init` → `feature/revamp` 分支开发 → 每期上线打 tag——回滚能力的唯一现实保障，优先于一切开发动作。
2. **CSS 三层，tokens 唯一真源**：新建 `tokens.css`（Phase 1 色彩/字号/间距变量一字不改直译）→ `components.css`（六大叙事组件）→ 旧 `style.css` 保留骨架、变量改引 tokens；旧 `index.css` 随首页重写退役。**防失控三规则**：①色值只允许出现在 tokens.css，部署前脚本 grep 全站硬编码色值即报错；②页面 CSS 只做布局组合，禁止重定义组件外观、禁止私起 layout 类；③字体语义（`--font-body/-num/-seal`）由 tokens 声明，衬线仅工牌/证书类组件可调用。
3. **模板骨架 + 批量脚本**：新页统一从 `page-template.html` 起手（含 SEO meta、JSON-LD、canonical、nav、footer）；脚本四件套——nav 全站替换（**禁 JS 注入导航，链接必须在 HTML 里——百度对 JS 渲染差**）、内链锚文本换「数字员工」系（Phase 2 词表）、旧路径 grep 自检、新博文脚手架。所有脚本执行前必须 git 干净工作区并先干跑 diff。
4. **site-render.js 保留**：易变字段（联系方式/公告）继续 data-bind；结构性内容直接固化进 HTML，缩小运行时绑定面。

## 三、性能红线（<2s 落地清单）

| 项 | 现状 | 动作 |
|---|---|---|
| 字体 | 声明未加载，演示现场品牌字不可控——**第一优先级** | 自托管 woff2 子集：Noto Sans SC ≤400KB/字重（常用 3500 字+数字/拉丁，400/500/700 三字重），Inter 官方子集 ≤30KB，`font-display: swap`，严禁 Google Fonts CDN（国内不可用）。**衬线 Noto Serif SC 子集必须优先包含数字 0–9、连字符、大写拉丁与「号/编/制」用字（"DE-2026-001" 编号回退系统 sans 会破编制仪式感），优先级高于汉字覆盖量**；≤80KB |
| Hero canvas | 粒子全屏常驻 | 密度按 Phase 1 降 60%；IntersectionObserver 离屏即停；reduced-motion 渲染静态渐变；**博客长文页与移动端一律 CSS 静态渐变，禁 canvas** |
| 资源加载 | — | JS defer；首屏外图片 lazy + 显式宽高防 CLS；架构图/工牌优先内联 SVG；preconnect 仅限表单提交域 |
| 检测 | 仅百度统计 | 每模板页 Lighthouse 移动端 ≥85 准入；关键页 LCP ≤2.5s / CLS ≤0.1 写入验收 |

## 四、301 与 SEO（严格按序，顺序错则收录空窗）

1. 新页全部上线可达（/product/ 四页、/solutions/ 两页、/resources/）；
2. Nginx 301：`products/linkclaw.html`→`/product/`、`services.html`→`/solutions/`、LinkClaw 相关旧链→对应新页（单条 `return 301`，禁批量通配跳首页）；
3. sitemap.xml 重写（仅列新 URL + 保留页，剔除已 301 项），build_rss.py 同步；
4. 站内旧 URL 内链替换完毕（grep 旧路径 = 0）；
5. robots.txt / llms.txt / llms-full.txt / ai.txt 按 Phase 2 页面清单重排（考核页与对比长文置顶——AI 引用入口）；
6. 新 sitemap 提交百度资源平台，baidu-push.sh 恢复每日推送；
7. 观察 2 周收录后再清理服务器旧 HTML 物理文件。

JSON-LD：全站 Organization+WebSite（含 400 电话）、blog Article/BlogPosting、新目录页 BreadcrumbList、产品页 SoftwareApplication、对比长文 FAQPage（抢精选摘要）。语义化硬规则：H1 每页唯一、H1→H3 不跳级、`<nav>` 语义、区块标题进大纲。

## 五、核心组件实现要点（含最新两处修订）

| 组件 | 要点 |
|---|---|
| Hero 工牌卡 | 纯 CSS + 内联 SVG；状态灯呼吸用 CSS 非 JS |
| 六层架构图 | 单个内联 SVG；数据流用 CSS stroke-dashoffset（免 JS、reduced-motion 整体可关）；运行时层高亮 1.1 倍；<768px 用**同一 SVG 的 CSS grid 竖版变体，不做第二张图** |
| 台账时间线+考核看板 | 移动端原生 `<details>/<summary>` 手风琴；**收起态对 details 内容容器整体加 `inert`（一处盖住全部可聚焦后代，summary 保持可聚焦），不支持时用特性检测工具函数执行 aria-hidden + tabindex="-1" 回退，禁止默认双写**；看板 tabular-nums；回放按钮真实 `<button aria-label>`；sparkline 内联 SVG |
| 档案盒/金色 CTA | 卡片网格复用、金/青行业标签；CTA 文案带行业词；8px 圆角三档体系，nav 金按钮全站唯一 |

## 六、四期上线计划（每期独立 git tag，可单独回滚）

- **M1（第 1–2 周）地基+首页**：git 化 → tokens → 字体子集 → 模板骨架 → 首页（Hero 工牌 + 五句话术分栏 + ROI 证据 + 双 CTA）→ nav 批量替换。验收：Lighthouse ≥85、投影走查。形象提升的最小集，必须最先做。
- **M2（第 3–4 周）产品叙事+行业页**：/product/ 四页（架构图、runtime、assessment 台账/看板、security）+ /solutions/ 两页 + about/cases/contact 内容换血。验收：架构图与台账 1280px 大屏演示效果。
- **M3（第 5–6 周）迁移收口+转化**：301 七步全量 → /resources/ 白皮书钩子 → 表单（可选行业/岗位字段 + 编制编号反馈）→ 移动端全站走查。验收：<2s 全站达标。
- **M4（第 7 周）收尾**：a11y 清单过检（架构图文本替代、键盘可达、reduced-motion）、色值扫描进部署检查、admin 发布流程复核、月度体检机制启动。

**工作量（原地演进口径）**：合计约 36 人日 / 6–7 周。核心 2 人约 26 人日（git 架构、tokens、components.css、首页与产品四页、301 与脚本）；外援约 10 人日（照 components.css 范例填行业页/资源页切版，不做架构决策）。比 Astro 路线省去框架学习与构建链搭建，每页手写成本略高，总量相当。

**风险与对策**：① 301 生效慢——Phase 2 已判旧权重为零，以外链节奏对冲，不因收录慢回滚；② 批处理脚本误伤——git 干净区执行 + 干跑 diff 确认后再落盘；③ "万物皆卡片"复发——防失控三规则 + 色值扫描进部署流程；④ admin 只管内容，视觉模板变更一律走 git 分支，不经 admin。

## 七、交接清单

1. tokens.css＝Phase 1 第二节直译；2. 模板骨架 SEO 区从现有最佳页抽取改造；3. 301 路径表＝Phase 2 第一节处置表 + 本文七步顺序；4. 移动三断点＝Phase 2 第六节 + 本文第五节；5. 批处理脚本清单与干跑要求；6. 路线重评触发条件（见第一节）——满足前不再议框架。
