# Baton Marketplace

[Baton](https://github.com/dengdai68/Baton) 的公共插件、Agent Skill 与 MCP 目录。根目录的 [marketplace.json](marketplace.json) 是 Baton 市场清单。每条登记指向作者仓库中的一个固定 Git 提交。安装、员工分配和目标 Runtime 的兼容性检查由 Baton 处理。

选好条目后点 **下载 ZIP**，解压，再到 Baton 的 **插件市场 → 安装插件 → 本地目录** 选择解压出的目录。首次安装时 Baton 会从上游获取固定版本的文件。

## 本机 MCP

在支持本机安装的 Baton 中打开 **MCP 市场 → 在线发现**，搜索 Obscura 并安装。首期支持 Apple Silicon Mac。安装后在员工或角色设置中选择它。各员工使用独立的身份目录，卸载会移除程序并保留登录数据。无需 Docker 或插件 ZIP。

[Obscura 0.3.0](https://github.com/h4ckf0r0day/obscura/releases/tag/v0.3.0) 使用上游原生标准版。安装脚本核验压缩包 SHA-256 和两个程序的签名完整性。签名完整性不代表通过 Apple 公证。若 macOS 拦截，请核对来源及“系统设置 → 隐私与安全性”的提示，无法确认时停止安装。

### 维护本机条目

所有服务放在 `mcps.json` 的 `entries` 数组。远程使用 `type: "http"` 和 HTTPS 地址，旧条目可省略 type。stdio 可以直接运行已在系统 PATH 中的命令，也可先通过脚本安装依赖。

```json
[
  {"name":"remote","type":"http","description":"远程","url":"https://example.org/mcp"},
  {"name":"shared","type":"stdio","description":"共用命令","command":"example-mcp","args":["serve"]},
  {"name":"example","type":"stdio","description":"分平台安装","version":"1.0.0",
   "platform":{"darwin-arm64":{"path":"example-mac"},"linux":{"path":"example-linux"},"default":{"command":"example-mcp"}}}
]
```

按服务端的系统和架构、系统、default 顺序匹配。无匹配方案时隐藏该条目。省略 platform 或填 null、空字符串、空对象时使用顶层方案。path 指向同一提交的 `local/<path>/`，省略时默认按服务名查找。脚本方案需要 /bin/sh，包含以下三个文件。

- `install.sh` 由普通用户通过 /bin/sh 执行。脚本从固定的上游版本下载并校验归档，只向 BATON_INSTALL_DIR 解压列出的运行文件。标准输出仅返回配置。退出码 11、12、13、14 分别表示下载、摘要、解压、签名失败。
- `mcp.json` 只声明一个同名 stdio 服务，命令为 start.sh，args 为字符串数组。
- `start.sh` 在运行目录初始化身份并启动服务。HOME 和 BATON_DATA_DIR 指向员工独立的持久目录，探测使用隔离目录。脚本还可使用 BATON_OS、BATON_ARCH，安装时另有 BATON_PACKAGE_DIR。

执行 `python3 tools/catalog.py` 检查目录和配置结构。无需维护 files 或 runtime 摘要表。脚本以普通用户权限运行。

## 远程 MCP

在 Baton 的 **MCP 市场 → 在线发现** 中搜索服务，核对详情中的地址后安装。“免登录可用”表示收录时可匿名读取工具列表，实际调用可能有额外限制。其他服务需登录或提供访问令牌。具体权限和用量限制以服务商为准。可搜索“设计与原型”“视频与媒体”“免登录”等关键词。需要授权的服务可能要求 API 密钥、付费套餐或管理员批准。

### 按用途查找新服务

- **设计与原型**　canva、magicpath、picsart、icons8、lottiefiles、lottiefiles-creator、spline、webflow、wix、excalidraw、excalidraw-plus、tldraw、mermaid、eraser、biorender、gamma、pitch、nuxt-ui
- **视频与媒体**　higgsfield、heygen、cloudinary-assets、cloudinary-analysis、cloudinary-video、imagekit
- **办公与协作**　airtable、clickup、monday、todoist、dropbox、docusign、zoom、granola、fireflies、otter、readwise
- **开发与部署**　gitlab、circleci、postman、jam、replit、expo、digitalocean、render、datadog、grafana、elastic、mapbox、clerk、better-auth、google-developer-knowledge、astro-docs、svelte、nuxt
- **数据与内容**　motherduck、prisma、upstash、algolia、amplitude、mixpanel、statsig、contentful、sanity
- **检索与研究**　consensus、firecrawl、apify、ahrefs、semrush、similarweb
- **客户与运营**　attio、help-scout、brevo、mailerlite、resend、paypal

### 常用服务文档

- 创意工具：[Canva](https://github.com/openai/plugins/blob/main/plugins/canva/.mcp.json)、[Icons8](https://developers.icons8.com/docs/mcp)、[LottieFiles Creator](https://docs.lottiefiles.com/en/creator-mcp/quickstart)、[tldraw](https://mcp.tldraw.com/)、[Excalidraw+](https://plus.excalidraw.com/docs/mcp)、[Pitch](https://help.pitch.com/en/articles/16849368-an-overview-of-pitch-s-mcp)、[Cloudinary](https://cloudinary.com/documentation/cloudinary_llm_mcp)
- 搜索与代码阅读：[context7](https://context7.com/docs/clients/claude-code)、[deepwiki](https://mcp.deepwiki.com/)、[exa](https://exa.ai/mcp)、[hugging-face](https://huggingface.co/docs/hub/en/agents-mcp)、[tavily](https://docs.tavily.com/documentation/mcp)
- 官方技术文档：[openai-docs](https://developers.openai.com/learn/docs-mcp)、[microsoft-learn](https://learn.microsoft.com/en-us/training/support/mcp)、[aws-knowledge](https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server)、[cloudflare-docs](https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/)
- 设计与协作：[Pixso](https://pixso.cn/pixso-mcp/)、[Figma](https://developers.figma.com/docs/figma-mcp-server/)、[Notion](https://developers.notion.com/guides/mcp/get-started-with-mcp)、[Linear](https://linear.app/docs/mcp)、[github](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/extend-copilot-with-tools-and-context/set-up-the-github-mcp-server)、[atlassian](https://support.atlassian.com/atlassian-ai-gateway/docs/how-to-upgrade-from-atlassian-mcp-v1-to-atlassian-mcp-v2/)、[asana](https://developers.asana.com/docs/using-asanas-mcp-server)、[miro](https://developers.miro.com/docs/connecting-to-miro-mcp)
- 部署与监控：[sentry](https://mcp.sentry.dev/)、[vercel](https://vercel.com/docs/agent-resources/vercel-mcp)、[netlify](https://docs.netlify.com/build/build-with-ai/agent-setup-guides/agent-setup-overview/)、[cloudflare](https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/)
- 数据库与分析：[supabase](https://supabase.com/docs/guides/ai-tools/mcp)、[neon](https://neon.com/docs/ai/neon-mcp-server)、[posthog](https://posthog.com/docs/model-context-protocol)
- 客服与支付：[intercom](https://developers.intercom.com/docs/guides/mcp)、[stripe](https://docs.stripe.com/mcp)

[mcps.json](mcps.json) 统一维护远程和 stdio 服务。顶层 `oauthProviders` 按条目名称声明预置授权方式。`github-device` 仅用于 GitHub 官方 MCP 地址。客户端验证地址并提供公开 Client ID，目录不提供授权端点、密钥或令牌。远程条目登记唯一名称、说明、类型和公开 HTTPS 端点，不包含凭据、请求头或本机启动命令。运行 `python3 tools/catalog.py` 校验两份清单。

<!-- catalog:start -->

## 可安装目录（33 项）

| 条目 | 类型 | 用途 | 固定版本源码 | 安装包 |
| --- | --- | --- | --- | --- |
| **airtable** | 插件 | 成套安装 Airtable 官方插件，用于表格查询和产品、营销、销售运营。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/airtable.zip) |
| **airtable-filters** | Skill | 构造 Airtable 查询筛选条件。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable/skills/airtable-filters) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/airtable-filters.zip) |
| **airtable-overview** | Skill | 理解 Airtable 的数据模型、表、视图和自动化。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable/skills/airtable-overview) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/airtable-overview.zip) |
| **algorithmic-art** | Skill | 使用 p5.js 和可复现的随机参数创作交互式生成艺术。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/algorithmic-art) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/algorithmic-art.zip) |
| **brainstorming** | Skill | 把需求讨论整理成可评审的设计方案。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/brainstorming) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/brainstorming.zip) |
| **brand-guidelines** | Skill | 为文档和演示应用 Anthropic 的品牌配色与字体。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/brand-guidelines) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/brand-guidelines.zip) |
| **canvas-design** | Skill | 设计可导出为 PNG 或 PDF 的海报和静态视觉作品。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/canvas-design) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/canvas-design.zip) |
| **docx** | Skill | 创建和编辑 Word 文件，处理标题、表格、批注及修订。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/docx) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/docx.zip) |
| **expo** | 插件 | 成套安装 Expo 官方插件，用于移动应用开发、构建、发布与维护。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo.zip) |
| **expo-animation** | Skill | 为 React Native 和 Expo 界面设计手势、转场和动画。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo/skills/expo-animation) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo-animation.zip) |
| **expo-data-fetching** | Skill | 在 Expo 应用中处理网络请求、缓存和错误。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo/skills/expo-data-fetching) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo-data-fetching.zip) |
| **expo-dom** | Skill | 用 Expo DOM 组件在原生应用中复用 Web 界面。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo/skills/expo-dom) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo-dom.zip) |
| **expo-native-ui** | Skill | 使用 Expo Router 构建原生移动界面。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo/skills/expo-native-ui) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo-native-ui.zip) |
| **expo-project-structure** | Skill | 规划 Expo 项目的目录与模块布局。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo/skills/expo-project-structure) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo-project-structure.zip) |
| **expo-router** | Skill | 组织 Expo 应用的文件路由、导航和深层链接。 | [expo/skills](https://github.com/expo/skills/tree/d7589dd9875ad491421babcd1cc530a330cee9d4/plugins/expo/skills/expo-router) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/expo-router.zip) |
| **frontend-design** | 插件 | 使用 Anthropic 的前端设计插件实现用户界面。 | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/97d48671a0c2549d39b604f82d76fbd4e73e9d6a/plugins/frontend-design) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/frontend-design.zip) |
| **internal-comms** | Skill | 起草项目进展、内部简报、常见问题和团队公告。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/internal-comms) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/internal-comms.zip) |
| **marketing-ops** | Skill | 在 Airtable 中管理营销活动、内容日历和创意审批。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable/skills/marketing-ops) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/marketing-ops.zip) |
| **pdf** | Skill | 提取 PDF 的文本和表格，合并、拆分页面，或为扫描件添加文字识别。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/pdf) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/pdf.zip) |
| **pptx** | Skill | 创建或修改 PowerPoint 幻灯片，调整版式并检查导出效果。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/pptx) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/pptx.zip) |
| **product-ops** | Skill | 在 Airtable 中组织产品路线图、用户反馈和发布计划。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable/skills/product-ops) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/product-ops.zip) |
| **receiving-code-review** | Skill | 核实代码评审意见，决定修改并验证结果。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/receiving-code-review) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/receiving-code-review.zip) |
| **requesting-code-review** | Skill | 准备变更背景、提交范围和代码评审请求。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/requesting-code-review) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/requesting-code-review.zip) |
| **sales-ops** | Skill | 在 Airtable 中管理销售线索、客户关系和续约流程。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable/skills/sales-ops) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/sales-ops.zip) |
| **skill-creator** | Skill | 编写、测试和改进 Agent Skill。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/skill-creator.zip) |
| **slack-gif-creator** | Skill | 制作适合在 Slack 中使用的短动画 GIF。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/slack-gif-creator) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/slack-gif-creator.zip) |
| **systematic-debugging** | Skill | 逐步缩小故障范围，定位根因并验证修复。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/systematic-debugging.zip) |
| **test-driven-development** | Skill | 先写失败用例，再实现功能并重构。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/test-driven-development) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/test-driven-development.zip) |
| **theme-factory** | Skill | 为演示文稿、报告和网页选择统一的配色与字体。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/theme-factory) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/theme-factory.zip) |
| **using-git-worktrees** | Skill | 用 Git worktree 为独立开发任务准备工作目录。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-git-worktrees) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/using-git-worktrees.zip) |
| **verification-before-completion** | Skill | 在提交成果前执行验证命令并核对结果。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/verification-before-completion.zip) |
| **writing-plans** | Skill | 将设计拆成有验收条件的实现步骤。 | [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/writing-plans.zip) |
| **xlsx** | Skill | 清洗电子表格数据，编写公式并生成图表。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/xlsx) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/xlsx.zip) |

<!-- catalog:end -->

## 安装

在带有「在线发现」入口的 Baton 客户端打开 **插件市场 → 在线发现**，搜索名称或用途，检查来源后安装，再到员工或角色的工具配置中添加插件。

现有支持本地市场清单的 Baton 客户端也可以安装单项扩展。下载对应的 ZIP，解压，在 **插件市场 → 安装插件 → 本地目录** 填入解压出的插件目录。包里保存的是单项清单，首次安装需要连接 GitHub。[单项安装包](https://github.com/dengdai68/Baton-Marketplace/releases/tag/catalog)

如需安装登记的全部扩展，在 **安装插件 → Git 仓库** 中输入 `https://github.com/dengdai68/Baton-Marketplace.git`。完整安装会处理清单中的每一项。插件包含的 MCP 服务在 Baton 中单独分配。

## 登记或更新

在根目录的 [marketplace.json](marketplace.json) 编辑 `entries`，再运行 `python3 tools/catalog.py --write-legacy` 并提交 PR。`schemaVersion` 当前为 `1`，每条登记需要一个唯一且稳定的 `name`、`description`、上游 `license` 和以下字段。

| 字段 | 填写方法 |
| --- | --- |
| `kind` | 独立 Skill 填 `skill`，其来源目录须含 `SKILL.md`。插件包填 `plugin`，Baton 按上游清单和组件判断各 Runtime 能用的能力。 |
| `source.type` | 公共目录填 `git`。手动安装其他 Baton 市场时，也可用 `local` 和相对于市场根目录的 `path`。 |
| `source.url` | 公共目录使用 `https://github.com/所有者/仓库.git`。 |
| `source.commit` | 完整的 40 位小写 Git 提交 ID。 |
| `source.path` | 可省略。填仓库内的相对目录；省略时使用仓库根目录。 |

`--write-legacy` 从根清单生成供旧版 Baton 读取的 `.claude-plugin/marketplace.json`。本地可运行 `python3 tools/catalog.py` 校验，或运行 `python3 tools/catalog.py --output dist` 生成能被新旧 Baton 导入的单项 ZIP。合入 `main` 后，Baton 在线目录会读取更新，GitHub Actions 会更新下载包和首页表格。升级时保持条目名称稳定并修改 `commit`。下架时从 `entries` 删除条目。

提交 PR 后，CI 会检查生成的兼容清单，并访问新增或变更条目的 `SKILL.md`、`.claude-plugin/plugin.json`、`.codex-plugin/plugin.json` 或根 `plugin.json`。可在本机执行 `python3 tools/catalog.py --verify-upstream` 核对全部登记的入口文件。第三方扩展各自适用上游许可。
