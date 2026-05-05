<!--
  MemoryVault README - Multilingual Edition
  Languages: 简体中文 | 繁體中文 | English
  Each section is separated by HTML comments.
-->

<p align="center">
  <strong>简体中文</strong> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>

<h1 align="center">🧠 MemoryVault</h1>

<p align="center">
  <strong>轻量级 AI Agent 记忆与上下文管理 CLI 引擎</strong><br/>
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Dependencies-0-green.svg" alt="Zero Dependencies"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="v1.0.0"/>
</p>

<p align="center">
  🚀 零外部依赖 &nbsp;|&nbsp; 🇨🇳 内置中文分词 &nbsp;|&nbsp; 🧩 多层记忆架构 &nbsp;|&nbsp; 🔍 TF-IDF 语义搜索
</p>

---

## 📖 项目介绍

**MemoryVault** 是一款为 AI Agent 量身打造的**轻量级记忆与上下文管理引擎**。它以纯 Python 实现，**零外部依赖**，开箱即用，让你的 AI Agent 拥有持久化、可检索、智能衰减的记忆能力。

无论是构建个人助手、对话机器人，还是复杂的 Multi-Agent 系统，MemoryVault 都能为你提供一套完整的记忆生命周期管理方案——从记忆的创建、存储、检索，到衰减、整合与归档。

### 🎯 为什么选择 MemoryVault？

| 特性 | MemoryVault | 其他方案 |
|------|-------------|----------|
| 外部依赖 | **零依赖** | 通常需要 Redis/PostgreSQL/向量数据库 |
| 中文支持 | **内置中文分词** | 需额外安装 jieba/hanlp |
| 部署复杂度 | **pip install 即用** | 需要额外服务 |
| 记忆管理 | **多层架构 + 智能衰减** | 简单 KV 存储 |

---

## ✨ 核心特性

### 🏗️ 多层记忆架构

```
┌─────────────────────────────────────────────────┐
│                  MemoryVault                     │
├─────────┬──────────┬──────────┬────────────────┤
│ 工作记忆 │ 短期记忆  │ 长期记忆  │     归档       │
│ Working  │  Short   │   Long   │   Archive     │
│  Memory  │  Term    │   Term   │               │
│  (实时)  │ (会话级) │ (持久化) │  (冷存储)      │
└─────────┴──────────┴──────────┴────────────────┘
```

- **工作记忆（Working Memory）**：当前会话的即时上下文，容量有限，快速读写
- **短期记忆（Short-term Memory）**：会话级别的临时记忆，会话结束后自动评估是否晋升
- **长期记忆（Long-term Memory）**：经过验证的重要记忆，持久化存储
- **归档（Archive）**：低活跃度的历史记忆，保留但不参与日常检索

### 🔍 TF-IDF 语义搜索

- **内置中文分词**：无需安装 jieba 等第三方库，开箱即用
- **TF-IDF 加权**：基于词频-逆文档频率的智能相关性排序
- **模糊匹配**：支持相似度阈值调节，精准控制搜索结果

### 📉 智能记忆衰减与重要性评分

- **时间衰减**：记忆随时间自然衰减，近期记忆权重更高
- **访问频率**：频繁被检索的记忆保持活跃
- **重要性评分**：手动标记 + 自动计算的双重评分机制
- **自动晋升/降级**：根据综合评分自动在记忆层级间流转

### 💬 会话管理

- 创建、切换、关闭多个独立会话
- 每个会话拥有独立的上下文空间
- 支持会话间的记忆共享与隔离

### 📸 记忆快照与状态追踪

- 一键生成记忆状态快照
- 追踪记忆在不同时间点的状态变化
- 支持快照对比与回滚

### 📤 多格式导出

- **JSON**：结构化数据，便于程序处理
- **Markdown**：可读性强的文档格式
- **HTML 报告**：可视化分析报告，含图表展示

### 🔄 记忆整合

- **去重**：自动识别并合并重复记忆
- **相似记忆合并**：将语义相近的记忆整合为一条
- **保留元数据**：合并过程中保留所有重要的标签和关联信息

### 🤖 上下文检索

为 AI Agent 提供精准的上下文注入：
- 根据查询自动检索最相关的记忆
- 支持最大 Token 数限制，适配不同模型
- 按相关性排序，确保最重要的信息优先呈现

---

## 🚀 快速开始

### 安装

```bash
# 从源码安装
pip install memoryvault

# 或以开发模式安装（推荐开发者使用）
pip install -e .
```

### 五分钟上手

```bash
# 1️⃣ 存储一条记忆
mvault remember "User prefers dark mode" --type preference --importance 0.9 --tags "ui,theme"

# 2️⃣ 搜索记忆
mvault search "user preferences"

# 3️⃣ 为 AI Agent 获取上下文
mvault context "what does the user like" --max-tokens 2000

# 4️⃣ 查看记忆库统计
mvault stats

# 5️⃣ 导出为 Markdown 报告
mvault stats --format markdown
```

---

## 📚 详细使用指南

### 记忆操作

#### 📝 存储记忆 `remember`

```bash
# 基础用法
mvault remember "今天学习了 Python 装饰器"

# 指定类型和重要性
mvault remember "用户喜欢简洁的界面设计" --type preference --importance 0.9

# 添加标签
mvault remember "项目使用 FastAPI 框架" --type fact --importance 0.8 --tags "tech,backend,python"

# 可用类型：fact, preference, event, instruction, context
```

#### 🔍 检索记忆 `recall`

```bash
# 通过 ID 精确检索
mvault recall mem_abc123

# 查看完整详情（包括元数据）
mvault recall mem_abc123 --verbose
```

#### 🗑️ 删除记忆 `forget`

```bash
# 删除指定记忆
mvault forget mem_abc123

# 批量删除（配合 list 使用）
mvault forget mem_abc123 mem_def456 mem_ghi789
```

### 搜索与上下文

#### 🔎 语义搜索 `search`

```bash
# 基础搜索
mvault search "用户偏好"

# 限制结果数量
mvault search "Python 相关技术" --limit 5

# 设置相似度阈值（0-1）
mvault search "机器学习" --threshold 0.3

# 组合使用
mvault search "项目架构" --limit 10 --threshold 0.2
```

#### 🤖 上下文检索 `context`

```bash
# 获取 AI Agent 上下文
mvault context "用户喜欢什么风格的界面"

# 限制 Token 数量（适配不同模型）
mvault context "项目技术栈" --max-tokens 1000

# 适用于 GPT-4 / Claude 等大模型
mvault context "对话历史摘要" --max-tokens 4000
```

### 会话管理

```bash
# 创建新会话
mvault session create --name "project-alpha"

# 切换会话
mvault session switch "project-alpha"

# 列出所有会话
mvault session list

# 关闭会话
mvault session close "project-alpha"
```

### 记忆层级管理

#### ⬆️ 晋升记忆 `promote`

```bash
# 将记忆提升到更高层级
mvault promote mem_abc123
# 工作记忆 → 短期记忆 → 长期记忆
```

#### ⬇️ 降级记忆 `demote`

```bash
# 将记忆降低到更低层级
mvault demote mem_abc123
# 长期记忆 → 短期记忆 → 工作记忆 → 归档
```

### 记忆维护

#### 📉 触发衰减 `decay`

```bash
# 执行记忆衰减计算
mvault decay

# 查看衰减预览（不实际执行）
mvault decay --dry-run
```

#### 🔄 记忆整合 `consolidate`

```bash
# 整合相似记忆
mvault consolidate

# 仅去重，不合并相似项
mvault consolidate --dedup-only

# 设置相似度阈值
mvault consolidate --threshold 0.8
```

#### 📸 创建快照 `snapshot`

```bash
# 创建当前状态快照
mvault snapshot

# 创建带备注的快照
mvault snapshot --note "v1.0 发布前状态"
```

### 列表与统计

#### 📋 列出记忆 `list` / `ls`

```bash
# 列出所有记忆
mvault list

# 按层级筛选
mvault list --tier long-term
mvault ls --tier working

# 按类型筛选
mvault list --type preference

# 限制数量
mvault list --limit 20
```

#### 📊 统计信息 `stats`

```bash
# 终端输出统计
mvault stats

# 导出为 Markdown
mvault stats --format markdown

# 导出为 JSON
mvault stats --format json

# 导出为 HTML 报告
mvault stats --format html
```

### 导入导出

#### 📤 导出 `export`

```bash
# 导出为 JSON
mvault export --format json --output backup.json

# 导出为 Markdown
mvault export --format markdown --output memories.md
```

#### 📥 导入 `import`

```bash
# 从 JSON 导入
mvault import --input backup.json
```

### 其他工具

#### 🔗 查找相似记忆 `similar`

```bash
# 查找与指定记忆相似的其他记忆
mvault similar mem_abc123
```

#### ℹ️ 系统信息 `info`

```bash
# 查看系统信息与版本
mvault info
```

---

## 🏛️ 设计思路与迭代规划

### 设计哲学

MemoryVault 的设计遵循以下核心原则：

1. **零依赖原则**：纯 Python 标准库实现，不引入任何第三方依赖，确保最大兼容性
2. **渐进式复杂度**：简单场景开箱即用，复杂场景按需扩展
3. **Agent 优先**：所有设计决策以服务 AI Agent 为第一优先级
4. **可观测性**：提供丰富的统计与导出能力，方便调试与监控

### 记忆生命周期

```
创建 → 工作记忆 → [衰减评估] → 短期记忆 → [重要性筛选] → 长期记忆
                                                    ↓
                                               [活跃度下降]
                                                    ↓
                                                 归档
```

### 迭代规划

| 阶段 | 内容 | 状态 |
|------|------|------|
| v1.0 | 核心记忆管理 + TF-IDF 搜索 + CLI | ✅ 已完成 |
| v1.1 | 多会话支持 + 记忆快照 | ✅ 已完成 |
| v1.2 | HTML 报告导出 + 记忆整合 | ✅ 已完成 |
| v2.0 | 插件系统 + Web Dashboard | 🔜 规划中 |
| v2.1 | 分布式记忆同步 | 🔜 规划中 |
| v2.2 | 向量搜索后端（可选依赖） | 🔜 规划中 |

---

## 📦 打包与部署指南

### 从源码安装

```bash
# 克隆仓库
git clone https://github.com/your-username/memoryvault.git
cd memoryvault

# 安装
pip install .

# 开发模式安装
pip install -e .
```

### 构建发布包

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 产物在 dist/ 目录下
ls dist/
# memoryvault-1.0.0.tar.gz
# memoryvault-1.0.0-py3-none-any.whl
```

### 发布到 PyPI

```bash
# 安装 Twine
pip install twine

# 检查包
twine check dist/*

# 上传到 PyPI
twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.8-slim

WORKDIR /app
COPY . .
RUN pip install .

ENTRYPOINT ["mvault"]
```

```bash
# 构建镜像
docker build -t memoryvault:1.0.0 .

# 使用
docker run -v ~/.memoryvault:/root/.memoryvault memoryvault:1.0.0 remember "Hello from Docker"
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug 报告、改进文档，还是提交代码 PR。

### 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add some amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

### 开发环境搭建

```bash
git clone https://github.com/your-username/memoryvault.git
cd memoryvault
pip install -e .
```

### 代码规范

- 遵循 **PEP 8** 编码规范
- 使用 **类型注解**（Type Hints）
- 编写单元测试，确保覆盖新增功能
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

### 提交 Issue

- 使用清晰的标题描述问题
- 附上复现步骤和期望行为
- 附上运行环境信息（`mvault info` 输出）

---

## 📄 开源协议

本项目基于 **MIT License** 开源。

```
MIT License

Copyright (c) 2024 MemoryVault Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by the MemoryVault Team &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

<!--
  ========================================
  繁體中文版本
  ========================================
-->

<div id="繁體中文"></div>

---

<p align="center">
  <a href="#top">簡體中文</a> | <strong>繁體中文</strong> | <a href="#english">English</a>
</p>

<h1 align="center">🧠 MemoryVault</h1>

<p align="center">
  <strong>輕量級 AI Agent 記憶與上下文管理 CLI 引擎</strong><br/>
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Dependencies-0-green.svg" alt="Zero Dependencies"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="v1.0.0"/>
</p>

<p align="center">
  🚀 零外部依賴 &nbsp;|&nbsp; 🇨🇳 內建中文分詞 &nbsp;|&nbsp; 🧩 多層記憶架構 &nbsp;|&nbsp; 🔍 TF-IDF 語意搜尋
</p>

---

## 📖 專案介紹

**MemoryVault** 是一款為 AI Agent 量身打造的**輕量級記憶與上下文管理引擎**。它以純 Python 實現，**零外部依賴**，開箱即用，讓你的 AI Agent 擁有持久化、可檢索、智慧衰減的記憶能力。

無論是建構個人助手、對話機器人，還是複雜的 Multi-Agent 系統，MemoryVault 都能為你提供一套完整的記憶生命週期管理方案——從記憶的建立、儲存、檢索，到衰減、整合與歸檔。

### 🎯 為什麼選擇 MemoryVault？

| 特性 | MemoryVault | 其他方案 |
|------|-------------|----------|
| 外部依賴 | **零依賴** | 通常需要 Redis/PostgreSQL/向量資料庫 |
| 中文支援 | **內建中文分詞** | 需額外安裝 jieba/hanlp |
| 部署複雜度 | **pip install 即用** | 需要額外服務 |
| 記憶管理 | **多層架構 + 智慧衰減** | 簡單 KV 儲存 |

---

## ✨ 核心特性

### 🏗️ 多層記憶架構

```
┌─────────────────────────────────────────────────┐
│                  MemoryVault                     │
├─────────┬──────────┬──────────┬────────────────┤
│ 工作記憶 │ 短期記憶  │ 長期記憶  │     歸檔       │
│ Working  │  Short   │   Long   │   Archive     │
│  Memory  │  Term    │   Term   │               │
│  (即時)  │ (會話級) │ (持久化) │  (冷儲存)      │
└─────────┴──────────┴──────────┴────────────────┘
```

- **工作記憶（Working Memory）**：當前會話的即時上下文，容量有限，快速讀寫
- **短期記憶（Short-term Memory）**：會話級別的暫時記憶，會話結束後自動評估是否晉升
- **長期記憶（Long-term Memory）**：經過驗證的重要記憶，持久化儲存
- **歸檔（Archive）**：低活躍度的歷史記憶，保留但不參與日常檢索

### 🔍 TF-IDF 語意搜尋

- **內建中文分詞**：無需安裝 jieba 等第三方函式庫，開箱即用
- **TF-IDF 加權**：基於詞頻-逆文件頻率的智慧相關性排序
- **模糊比對**：支援相似度閾值調節，精準控制搜尋結果

### 📉 智慧記憶衰減與重要性評分

- **時間衰減**：記憶隨時間自然衰減，近期記憶權重更高
- **存取頻率**：頻繁被檢索的記憶保持活躍
- **重要性評分**：手動標記 + 自動計算的雙重評分機制
- **自動晉升/降級**：根據綜合評分自動在記憶層級間流轉

### 💬 會話管理

- 建立、切換、關閉多個獨立會話
- 每個會話擁有獨立的上下文空間
- 支援會話間的記憶共享與隔離

### 📸 記憶快照與狀態追蹤

- 一鍵生成記憶狀態快照
- 追蹤記憶在不同時間點的狀態變化
- 支援快照對比與回滾

### 📤 多格式匯出

- **JSON**：結構化資料，便於程式處理
- **Markdown**：可讀性強的文件格式
- **HTML 報告**：視覺化分析報告，含圖表展示

### 🔄 記憶整合

- **去重**：自動識別並合併重複記憶
- **相似記憶合併**：將語意相近的記憶整合為一條
- **保留元資料**：合併過程中保留所有重要的標籤和關聯資訊

### 🤖 上下文檢索

為 AI Agent 提供精準的上下文注入：
- 根據查詢自動檢索最相關的記憶
- 支援最大 Token 數限制，適配不同模型
- 按相關性排序，確保最重要的資訊優先呈現

---

## 🚀 快速開始

### 安裝

```bash
# 從原始碼安裝
pip install memoryvault

# 或以開發模式安裝（推薦開發者使用）
pip install -e .
```

### 五分鐘上手

```bash
# 1️⃣ 儲存一條記憶
mvault remember "User prefers dark mode" --type preference --importance 0.9 --tags "ui,theme"

# 2️⃣ 搜尋記憶
mvault search "user preferences"

# 3️⃣ 為 AI Agent 取得上下文
mvault context "what does the user like" --max-tokens 2000

# 4️⃣ 查看記憶庫統計
mvault stats

# 5️⃣ 匯出為 Markdown 報告
mvault stats --format markdown
```

---

## 📚 詳細使用指南

### 記憶操作

#### 📝 儲存記憶 `remember`

```bash
# 基礎用法
mvault remember "今天學習了 Python 裝飾器"

# 指定類型和重要性
mvault remember "使用者喜歡簡潔的介面設計" --type preference --importance 0.9

# 新增標籤
mvault remember "專案使用 FastAPI 框架" --type fact --importance 0.8 --tags "tech,backend,python"

# 可用類型：fact, preference, event, instruction, context
```

#### 🔍 檢索記憶 `recall`

```bash
# 透過 ID 精確檢索
mvault recall mem_abc123

# 查看完整詳情（包含元資料）
mvault recall mem_abc123 --verbose
```

#### 🗑️ 刪除記憶 `forget`

```bash
# 刪除指定記憶
mvault forget mem_abc123

# 批次刪除（配合 list 使用）
mvault forget mem_abc123 mem_def456 mem_ghi789
```

### 搜尋與上下文

#### 🔎 語意搜尋 `search`

```bash
# 基礎搜尋
mvault search "使用者偏好"

# 限制結果數量
mvault search "Python 相關技術" --limit 5

# 設定相似度閾值（0-1）
mvault search "機器學習" --threshold 0.3

# 組合使用
mvault search "專案架構" --limit 10 --threshold 0.2
```

#### 🤖 上下文檢索 `context`

```bash
# 取得 AI Agent 上下文
mvault context "使用者喜歡什麼風格的介面"

# 限制 Token 數量（適配不同模型）
mvault context "專案技術棧" --max-tokens 1000

# 適用於 GPT-4 / Claude 等大型模型
mvault context "對話歷史摘要" --max-tokens 4000
```

### 會話管理

```bash
# 建立新會話
mvault session create --name "project-alpha"

# 切換會話
mvault session switch "project-alpha"

# 列出所有會話
mvault session list

# 關閉會話
mvault session close "project-alpha"
```

### 記憶層級管理

#### ⬆️ 晉升記憶 `promote`

```bash
# 將記憶提升到更高層級
mvault promote mem_abc123
# 工作記憶 → 短期記憶 → 長期記憶
```

#### ⬇️ 降級記憶 `demote`

```bash
# 將記憶降低到更低層級
mvault demote mem_abc123
# 長期記憶 → 短期記憶 → 工作記憶 → 歸檔
```

### 記憶維護

#### 📉 觸發衰減 `decay`

```bash
# 執行記憶衰減計算
mvault decay

# 查看衰減預覽（不實際執行）
mvault decay --dry-run
```

#### 🔄 記憶整合 `consolidate`

```bash
# 整合相似記憶
mvault consolidate

# 僅去重，不合併相似項
mvault consolidate --dedup-only

# 設定相似度閾值
mvault consolidate --threshold 0.8
```

#### 📸 建立快照 `snapshot`

```bash
# 建立當前狀態快照
mvault snapshot

# 建立帶備註的快照
mvault snapshot --note "v1.0 發布前狀態"
```

### 列表與統計

#### 📋 列出記憶 `list` / `ls`

```bash
# 列出所有記憶
mvault list

# 按層級篩選
mvault list --tier long-term
mvault ls --tier working

# 按類型篩選
mvault list --type preference

# 限制數量
mvault list --limit 20
```

#### 📊 統計資訊 `stats`

```bash
# 終端輸出統計
mvault stats

# 匯出為 Markdown
mvault stats --format markdown

# 匯出為 JSON
mvault stats --format json

# 匯出為 HTML 報告
mvault stats --format html
```

### 匯入匯出

#### 📤 匯出 `export`

```bash
# 匯出為 JSON
mvault export --format json --output backup.json

# 匯出為 Markdown
mvault export --format markdown --output memories.md
```

#### 📥 匯入 `import`

```bash
# 從 JSON 匯入
mvault import --input backup.json
```

### 其他工具

#### 🔗 尋找相似記憶 `similar`

```bash
# 尋找與指定記憶相似的其他記憶
mvault similar mem_abc123
```

#### ℹ️ 系統資訊 `info`

```bash
# 查看系統資訊與版本
mvault info
```

---

## 🏛️ 設計思路與迭代規劃

### 設計哲學

MemoryVault 的設計遵循以下核心原則：

1. **零依賴原則**：純 Python 標準函式庫實現，不引入任何第三方依賴，確保最大相容性
2. **漸進式複雜度**：簡單場景開箱即用，複雜場景按需擴展
3. **Agent 優先**：所有設計決策以服務 AI Agent 為第一優先級
4. **可觀測性**：提供豐富的統計與匯出能力，方便除錯與監控

### 記憶生命週期

```
建立 → 工作記憶 → [衰減評估] → 短期記憶 → [重要性篩選] → 長期記憶
                                                    ↓
                                               [活躍度下降]
                                                    ↓
                                                 歸檔
```

### 迭代規劃

| 階段 | 內容 | 狀態 |
|------|------|------|
| v1.0 | 核心記憶管理 + TF-IDF 搜尋 + CLI | ✅ 已完成 |
| v1.1 | 多會話支援 + 記憶快照 | ✅ 已完成 |
| v1.2 | HTML 報告匯出 + 記憶整合 | ✅ 已完成 |
| v2.0 | 外掛系統 + Web Dashboard | 🔜 規劃中 |
| v2.1 | 分散式記憶同步 | 🔜 規劃中 |
| v2.2 | 向量搜尋後端（可選依賴） | 🔜 規劃中 |

---

## 📦 打包與部署指南

### 從原始碼安裝

```bash
# 複製仓库
git clone https://github.com/your-username/memoryvault.git
cd memoryvault

# 安裝
pip install .

# 開發模式安裝
pip install -e .
```

### 建構發布包

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 產物在 dist/ 目錄下
ls dist/
# memoryvault-1.0.0.tar.gz
# memoryvault-1.0.0-py3-none-any.whl
```

### 發布到 PyPI

```bash
# 安裝 Twine
pip install twine

# 檢查套件
twine check dist/*

# 上傳到 PyPI
twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.8-slim

WORKDIR /app
COPY . .
RUN pip install .

ENTRYPOINT ["mvault"]
```

```bash
# 建構映像
docker build -t memoryvault:1.0.0 .

# 使用
docker run -v ~/.memoryvault:/root/.memoryvault memoryvault:1.0.0 remember "Hello from Docker"
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug 回報、改進文件，還是提交程式碼 PR。

### 貢獻流程

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'Add some amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

### 開發環境建置

```bash
git clone https://github.com/your-username/memoryvault.git
cd memoryvault
pip install -e .
```

### 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 使用 **型別註解**（Type Hints）
- 編寫單元測試，確保涵蓋新增功能
- 提交資訊遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範

### 提交 Issue

- 使用清晰的標題描述問題
- 附上重現步驟和期望行為
- 附上執行環境資訊（`mvault info` 輸出）

---

## 📄 開源協議

本專案基於 **MIT License** 開源。

```
MIT License

Copyright (c) 2024 MemoryVault Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by the MemoryVault Team &nbsp;|&nbsp;
  <a href="#top">簡體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

<!--
  ========================================
  English Version
  ========================================
-->

<div id="english"></div>

---

<p align="center">
  <a href="#top">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <strong>English</strong>
</p>

<h1 align="center">🧠 MemoryVault</h1>

<p align="center">
  <strong>A Lightweight AI Agent Memory & Context Management CLI Engine</strong><br/>
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Dependencies-0-green.svg" alt="Zero Dependencies"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="v1.0.0"/>
</p>

<p align="center">
  🚀 Zero External Dependencies &nbsp;|&nbsp; 🇨🇳 Built-in Chinese Tokenization &nbsp;|&nbsp; 🧩 Multi-tier Memory Architecture &nbsp;|&nbsp; 🔍 TF-IDF Semantic Search
</p>

---

## 📖 About

**MemoryVault** is a **lightweight memory and context management engine** tailor-made for AI Agents. Built entirely in pure Python with **zero external dependencies**, it works right out of the box, empowering your AI Agents with persistent, searchable, and intelligently decaying memory capabilities.

Whether you're building personal assistants, conversational bots, or complex Multi-Agent systems, MemoryVault provides a complete memory lifecycle management solution — from creation, storage, and retrieval, to decay, consolidation, and archival.

### 🎯 Why MemoryVault?

| Feature | MemoryVault | Other Solutions |
|---------|-------------|-----------------|
| External Dependencies | **Zero** | Typically requires Redis/PostgreSQL/Vector DB |
| Chinese Support | **Built-in tokenization** | Requires installing jieba/hanlp |
| Deployment Complexity | **pip install and go** | Requires additional services |
| Memory Management | **Multi-tier architecture + Smart decay** | Simple KV storage |

---

## ✨ Core Features

### 🏗️ Multi-tier Memory Architecture

```
┌─────────────────────────────────────────────────┐
│                  MemoryVault                     │
├─────────┬──────────┬──────────┬────────────────┤
│ Working │  Short   │   Long   │   Archive      │
│ Memory  │  Term    │   Term   │                │
│         │ Memory   │ Memory   │                │
│ (Real-  │ (Session │ (Persis- │  (Cold         │
│  time)  │  level)  │  tent)   │   Storage)     │
└─────────┴──────────┴──────────┴────────────────┘
```

- **Working Memory**: Instant context for the current session — limited capacity, fast read/write
- **Short-term Memory**: Session-level temporary memories, automatically evaluated for promotion after sessions end
- **Long-term Memory**: Verified important memories, persistently stored
- **Archive**: Low-activity historical memories, preserved but excluded from daily retrieval

### 🔍 TF-IDF Semantic Search

- **Built-in Chinese tokenization**: No need to install jieba or any third-party library — works out of the box
- **TF-IDF weighting**: Intelligent relevance ranking based on Term Frequency-Inverse Document Frequency
- **Fuzzy matching**: Adjustable similarity thresholds for precise control over search results

### 📉 Smart Memory Decay & Importance Scoring

- **Time decay**: Memories naturally decay over time, with recent memories weighted higher
- **Access frequency**: Frequently retrieved memories stay active
- **Importance scoring**: Dual scoring mechanism combining manual tagging with automatic calculation
- **Auto promotion/demotion**: Memories automatically flow between tiers based on composite scores

### 💬 Session Management

- Create, switch between, and close multiple independent sessions
- Each session has its own isolated context space
- Supports memory sharing and isolation across sessions

### 📸 Memory Snapshots & State Tracking

- One-click memory state snapshots
- Track memory state changes across different points in time
- Supports snapshot comparison and rollback

### 📤 Multi-format Export

- **JSON**: Structured data for programmatic processing
- **Markdown**: Human-readable document format
- **HTML Reports**: Visual analysis reports with charts and graphs

### 🔄 Memory Consolidation

- **Deduplication**: Automatically identify and merge duplicate memories
- **Similar memory merging**: Consolidate semantically similar memories into a single entry
- **Metadata preservation**: Retain all important tags and associations during merging

### 🤖 Context Retrieval

Provides precise context injection for AI Agents:
- Automatically retrieves the most relevant memories based on queries
- Supports maximum token limits to adapt to different models
- Results ranked by relevance, ensuring the most important information comes first

---

## 🚀 Quick Start

### Installation

```bash
# Install from source
pip install memoryvault

# Or install in development mode (recommended for developers)
pip install -e .
```

### Five-Minute Tour

```bash
# 1️⃣ Store a memory
mvault remember "User prefers dark mode" --type preference --importance 0.9 --tags "ui,theme"

# 2️⃣ Search memories
mvault search "user preferences"

# 3️⃣ Get context for an AI Agent
mvault context "what does the user like" --max-tokens 2000

# 4️⃣ View memory stats
mvault stats

# 5️⃣ Export as a Markdown report
mvault stats --format markdown
```

---

## 📚 Detailed Usage Guide

### Memory Operations

#### 📝 Store a Memory `remember`

```bash
# Basic usage
mvault remember "Learned Python decorators today"

# Specify type and importance
mvault remember "User prefers clean UI design" --type preference --importance 0.9

# Add tags
mvault remember "Project uses FastAPI framework" --type fact --importance 0.8 --tags "tech,backend,python"

# Available types: fact, preference, event, instruction, context
```

#### 🔍 Recall a Memory `recall`

```bash
# Retrieve by exact ID
mvault recall mem_abc123

# View full details (including metadata)
mvault recall mem_abc123 --verbose
```

#### 🗑️ Delete a Memory `forget`

```bash
# Delete a specific memory
mvault forget mem_abc123

# Batch delete (use with list)
mvault forget mem_abc123 mem_def456 mem_ghi789
```

### Search & Context

#### 🔎 Semantic Search `search`

```bash
# Basic search
mvault search "user preferences"

# Limit result count
mvault search "Python related technologies" --limit 5

# Set similarity threshold (0-1)
mvault search "machine learning" --threshold 0.3

# Combined usage
mvault search "project architecture" --limit 10 --threshold 0.2
```

#### 🤖 Context Retrieval `context`

```bash
# Get AI Agent context
mvault context "what style of interface does the user like"

# Limit token count (adapt to different models)
mvault context "project tech stack" --max-tokens 1000

# For large models like GPT-4 / Claude
mvault context "conversation history summary" --max-tokens 4000
```

### Session Management

```bash
# Create a new session
mvault session create --name "project-alpha"

# Switch sessions
mvault session switch "project-alpha"

# List all sessions
mvault session list

# Close a session
mvault session close "project-alpha"
```

### Memory Tier Management

#### ⬆️ Promote a Memory `promote`

```bash
# Move a memory to a higher tier
mvault promote mem_abc123
# Working Memory → Short-term Memory → Long-term Memory
```

#### ⬇️ Demote a Memory `demote`

```bash
# Move a memory to a lower tier
mvault demote mem_abc123
# Long-term Memory → Short-term Memory → Working Memory → Archive
```

### Memory Maintenance

#### 📉 Trigger Decay `decay`

```bash
# Execute memory decay calculation
mvault decay

# Preview decay without executing
mvault decay --dry-run
```

#### 🔄 Consolidate Memories `consolidate`

```bash
# Consolidate similar memories
mvault consolidate

# Deduplicate only, don't merge similar items
mvault consolidate --dedup-only

# Set similarity threshold
mvault consolidate --threshold 0.8
```

#### 📸 Create a Snapshot `snapshot`

```bash
# Snapshot current state
mvault snapshot

# Create an annotated snapshot
mvault snapshot --note "Pre-v1.0 release state"
```

### Listing & Statistics

#### 📋 List Memories `list` / `ls`

```bash
# List all memories
mvault list

# Filter by tier
mvault list --tier long-term
mvault ls --tier working

# Filter by type
mvault list --type preference

# Limit count
mvault list --limit 20
```

#### 📊 Statistics `stats`

```bash
# Terminal output
mvault stats

# Export as Markdown
mvault stats --format markdown

# Export as JSON
mvault stats --format json

# Export as HTML report
mvault stats --format html
```

### Import & Export

#### 📤 Export `export`

```bash
# Export as JSON
mvault export --format json --output backup.json

# Export as Markdown
mvault export --format markdown --output memories.md
```

#### 📥 Import `import`

```bash
# Import from JSON
mvault import --input backup.json
```

### Other Utilities

#### 🔗 Find Similar Memories `similar`

```bash
# Find memories similar to a given one
mvault similar mem_abc123
```

#### ℹ️ System Info `info`

```bash
# View system information and version
mvault info
```

---

## 🏛️ Design Philosophy & Roadmap

### Design Principles

MemoryVault is built on the following core principles:

1. **Zero Dependency Principle**: Implemented using only the Python standard library — no third-party dependencies, ensuring maximum compatibility
2. **Progressive Complexity**: Simple use cases work out of the box; complex scenarios scale on demand
3. **Agent-First**: All design decisions prioritize serving AI Agents above all else
4. **Observability**: Rich statistics and export capabilities for easy debugging and monitoring

### Memory Lifecycle

```
Create → Working Memory → [Decay Evaluation] → Short-term Memory → [Importance Filter] → Long-term Memory
                                                                                    ↓
                                                                               [Activity Decline]
                                                                                    ↓
                                                                                 Archive
```

### Roadmap

| Phase | Content | Status |
|-------|---------|--------|
| v1.0 | Core memory management + TF-IDF search + CLI | ✅ Done |
| v1.1 | Multi-session support + Memory snapshots | ✅ Done |
| v1.2 | HTML report export + Memory consolidation | ✅ Done |
| v2.0 | Plugin system + Web Dashboard | 🔜 Planned |
| v2.1 | Distributed memory sync | 🔜 Planned |
| v2.2 | Vector search backend (optional dependency) | 🔜 Planned |

---

## 📦 Packaging & Deployment Guide

### Install from Source

```bash
# Clone the repository
git clone https://github.com/your-username/memoryvault.git
cd memoryvault

# Install
pip install .

# Development mode install
pip install -e .
```

### Build Release Packages

```bash
# Install build tools
pip install build

# Build sdist and wheel
python -m build

# Artifacts are in the dist/ directory
ls dist/
# memoryvault-1.0.0.tar.gz
# memoryvault-1.0.0-py3-none-any.whl
```

### Publish to PyPI

```bash
# Install Twine
pip install twine

# Check packages
twine check dist/*

# Upload to PyPI
twine upload dist/*
```

### Docker Deployment

```dockerfile
FROM python:3.8-slim

WORKDIR /app
COPY . .
RUN pip install .

ENTRYPOINT ["mvault"]
```

```bash
# Build the image
docker build -t memoryvault:1.0.0 .

# Use it
docker run -v ~/.memoryvault:/root/.memoryvault memoryvault:1.0.0 remember "Hello from Docker"
```

---

## 🤝 Contributing

We welcome and appreciate contributions of all kinds — whether it's filing bug reports, improving documentation, or submitting code PRs.

### Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add some amazing feature'`
4. Push the branch: `git push origin feature/amazing-feature`
5. Submit a **Pull Request**

### Development Setup

```bash
git clone https://github.com/your-username/memoryvault.git
cd memoryvault
pip install -e .
```

### Code Standards

- Follow **PEP 8** coding conventions
- Use **Type Hints** throughout
- Write unit tests to cover new functionality
- Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages

### Filing Issues

- Use a clear, descriptive title
- Include reproduction steps and expected behavior
- Attach environment info (`mvault info` output)

---

## 📄 License

This project is released under the **MIT License**.

```
MIT License

Copyright (c) 2024 MemoryVault Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by the MemoryVault Team &nbsp;|&nbsp;
  <a href="#top">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a>
</p>
