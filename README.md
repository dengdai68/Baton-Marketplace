# Baton Marketplace

[Baton](https://github.com/dengdai68/Baton) 的公共插件与 Agent Skill 目录。每条登记指向作者仓库中的一个固定 Git 提交。目录由 GitHub 托管，安装、员工分配及任务运行由用户的 Baton 处理。

选好条目后点 **下载 ZIP**，解压，再到 Baton 的 **插件市场 → 安装插件 → 本地目录** 选择解压出的目录。首次安装时 Baton 会从上游获取固定版本的文件。

<!-- catalog:start -->

## 可安装目录（3 项）

| 条目 | 类型 | 用途 | 固定版本源码 | 安装包 |
| --- | --- | --- | --- | --- |
| **airtable-overview** | Skill | 理解 Airtable 的数据模型、表、视图和自动化。 | [Airtable/skills](https://github.com/Airtable/skills/tree/812ee67f1fd3d76fb45ff8df40afaa0448602ba8/plugins/airtable/skills/airtable-overview) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/airtable-overview.zip) |
| **brand-guidelines** | Skill | 为文档和演示应用 Anthropic 的品牌配色与字体。 | [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/brand-guidelines) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/brand-guidelines.zip) |
| **frontend-design** | 插件 | 使用 Anthropic 的前端设计插件实现用户界面。 | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/97d48671a0c2549d39b604f82d76fbd4e73e9d6a/plugins/frontend-design) | [下载 ZIP](https://github.com/dengdai68/Baton-Marketplace/releases/download/catalog/frontend-design.zip) |

<!-- catalog:end -->

## 安装

在带有「在线发现」入口的 Baton 客户端打开 **插件市场 → 在线发现**，搜索名称或用途，检查来源后安装，再到员工或角色的工具配置中添加插件。

现有支持本地市场清单的 Baton 客户端也可以安装单项扩展。下载对应的 ZIP，解压，在 **插件市场 → 安装插件 → 本地目录** 填入解压出的插件目录。包里保存的是单项清单，首次安装需要连接 GitHub。[单项安装包](https://github.com/dengdai68/Baton-Marketplace/releases/tag/catalog)

如需安装登记的全部扩展，在 **安装插件 → Git 仓库** 中输入 `https://github.com/dengdai68/Baton-Marketplace.git`。完整安装会处理清单中的每一项。插件包含的 MCP 服务在 Baton 中单独分配。

## 登记或更新

编辑 [marketplace.json](.claude-plugin/marketplace.json) 的 `plugins` 数组并提交 PR。沿用已有条目的格式，填写唯一名称、用途、上游许可证、HTTPS Git 地址与完整的 40 位小写提交 SHA。仓库子目录用 `git-subdir` 和相对路径；根插件可用 `url`。裸 Skill 需显式写 `"skills": ["./SKILL.md"]` 和 `"strict": false`。原生插件沿用其自己的 manifest。

本地可运行 `python3 tools/catalog.py` 校验，或运行 `python3 tools/catalog.py --output dist` 生成可导入的单项 ZIP。合入 main 后，Baton 在线目录会读取更新，GitHub Actions 会更新下载包。升级时保持条目名称稳定并修改 SHA。下架时从数组删除条目。

提交 PR 后，CI 会访问新增或变更条目固定提交中的 `SKILL.md` 或插件 manifest。可在本机执行 `python3 tools/catalog.py --verify-upstream` 核对全部登记的入口文件。第三方扩展各自适用上游许可。
