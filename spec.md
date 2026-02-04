# Lumancard（卢曼卡片管理工具）开发规格
## 1. 工具基础信息
- 工具名称：lumancard（简写 `lcard`，全局调用推荐用 `lcard`）
- 开发语言：Python 3.8+
- 核心依赖：click（CLI 指令解析）、pathlib（跨平台路径处理）
- 产品形态：纯 CLI 工具，无交互、无 AI、无网络依赖，仅做本地卡片的“创建/读取/追加/列表”
- 核心定位：纯文件驱动的卢曼卡片管理工具，仅负责卡片的基础读写，不干预用户自定义内容格式

## 2. 目录与文件规范
### 2.1 初始化目录结构（lcard init）
执行 `lcard init` 后自动生成固定结构，重复执行仅提示 `Already initialized`：
```
当前工作目录/
└── lumancard_data/          # 工具根目录（固定名称）
    ├── 0/                   # 0号索引卡目录（默认生成）
    │   └── 0.md             # 0号全局索引卡（极简MD格式）
```

### 2.2 卡片存储路径规则
| 卡片编号类型 | 存储路径示例                | 文件名规则       |
|--------------|-----------------------------|------------------|
| 0号索引卡    | lumancard_data/0/0.md       | [id].md          |
| 1级主话题卡  | lumancard_data/1/1.md       | [id].md          |
| 2级子话题卡  | lumancard_data/1/1.1/1.1.md | [id].md          |
| 持续讨论卡   | lumancard_data/1/1.1/1.1a.md| [id].md          |
- 规则：创建卡片时自动生成对应层级目录（如创建 1.1.md 时，自动生成 `lumancard_data/1/1.1/`）。

### 2.3 卡片极简MD格式（工具仅识别2个核心元数据）
工具仅保证卡片第一行的核心格式，其余内容完全由用户自定义（包括关联写法），不包含任何Focus相关示例：
```md
# {id} {title}  <!-- 工具仅提取这一行的id和title作为元数据 -->
{body}          <!-- 用户自定义核心内容，支持任意MD格式 -->
<!-- 以下为用户自定义关联（工具不解析，仅做纯文本存储）-->
[linked_id1]: description1
[linked_id2]: description2
```
- 工具核心规则：仅校验第一行是否为 `# {id} {title}` 格式，其余内容均视为“用户自定义内容”，工具仅做“读取/写入”，不做任何解析或格式限制。

### 2.4 0号索引卡初始内容（lcard init 自动生成）
```md
# 0 Global Index
Global index for all core luman cards, entry point of thinking system.

# Custom links
[1]: Core AI research
[2]: Job market analysis
```

## 3. CLI指令体系（英文+无交互+单指令单功能）
所有指令支持 `lcard [command] --help` 查看英文帮助，核心指令精简为 4 个：

| 指令                | 英文功能描述                          | 用法示例                                                                 | 参数说明                                                                 |
|---------------------|---------------------------------------|--------------------------------------------------------------------------|--------------------------------------------------------------------------|
| `lcard init`        | Initialize lumancard root directory   | `lcard init`                                                             | 无参数，初始化根目录+0号卡，重复执行仅提示已初始化                       |
| `lcard new`         | Create a new luman card               | `lcard new 1.1 "AI Agent" -b "Research on AI Agent application scenarios" -l "0: Global index" -l "2: Impact on job market"` | `id`（必选）、`title`（必选，空格分隔需用引号包裹）、`-b`（可选，卡片核心内容）、`-l`（可选，自定义关联，支持多组，格式为 `"id: desc"`） |
| `lcard get`         | Get full content of a specific card   | `lcard get 1.1`                                                          | `id`（必选），输出卡片完整 MD 内容（含所有用户自定义内容）                |
| `lcard ls`          | List cards (1st-level by default)     | `lcard ls` / `lcard ls 0`                                                | 无参数：列出所有 1 级卡片（纯数字 id 的卡片，格式 `id: title`）；带 `id`：列出该卡片的元数据（仅 id 和 title），无额外解析 |
| `lcard append`      | Append content/links to a card        | `lcard append 1.1 -b "Add new findings: AI Agent boosts efficiency" -l "3: Related to LLM"` | `id`（必选）、`-b`（可选，追加到卡片 body 末尾）、`-l`（可选，追加到卡片末尾的关联部分） |

### 3.1 关键参数说明
- `new`/`append` 的 `-l` 参数：支持多组自定义关联，每组格式为 `"linked_id: description"`，工具仅将其作为纯文本追加到卡片末尾，不做任何解析；
- `ls` 指令逻辑：
  - 无参数：遍历 `lumancard_data/` 下所有纯数字命名的目录（如 1、2、3），读取对应目录下的卡片 id 和 title 并输出；
  - 带参数：仅读取指定 id 卡片的第一行，提取并输出 `id: title`，不解析任何关联或自定义内容。

## 4. 核心指令执行示例（用户视角）
```bash
# 1. 初始化工具
lcard init
# 输出：Successfully initialized lumancard root directory

# 2. 创建1级主话题卡（带内容和关联）
lcard new 1 "AI Research" -b "Core research on AI technology and its applications" -l "0: Global index"
# 输出：Successfully created card 1 at lumancard_data/1/1.md

# 3. 列出所有1级卡片（无参数ls）
lcard ls
# 输出：
# 1: AI Research

# 4. 查看0号卡内容
lcard get 0
# 输出完整MD内容：
# # 0 Global Index
# Global index for all core luman cards, entry point of thinking system.
# 
# # Custom links
# [1]: Core AI research
# [2]: Job market analysis

# 5. 追加内容和关联到1号卡
lcard append 1 -b "Add: Focus on AI Agent sub-topic" -l "1.1: AI Agent detailed research"
# 输出：Successfully appended to card 1
```

## 5. 异常处理规则（英文提示，简洁明确）
| 异常场景                     | 工具输出提示（英文）| 处理逻辑                                                                 |
|------------------------------|---------------------------------------------|--------------------------------------------------------------------------|
| 未初始化执行其他指令         | Error: Not initialized. Please run 'lcard init' first. | 终止指令执行，无文件修改                                                 |
| 创建重复ID卡片               | Error: Card [id] already exists.            | 终止创建，不覆盖已有文件                                                 |
| 操作不存在的ID卡片           | Error: Card [id] not found.                 | 终止指令执行，无文件修改                                                 |
| ls无参数时无1级卡片          | Info: No 1st-level cards found.             | 输出提示，正常退出                                                       |
| `-l` 参数格式错误（无冒号）| Error: Invalid link format for -l. Use "id: description". | 终止指令执行，提示正确格式                                               |
| `new` 指令缺少id/title       | Error: Missing required arguments: id, title. Use 'lcard new --help' for details. | 终止指令执行，提示查看帮助                                               |
