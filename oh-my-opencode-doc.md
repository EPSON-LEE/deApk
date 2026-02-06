# Oh My OpenCode 技术文档

> 来源: https://github.com/code-yeongyu/oh-my-opencode

## 概述

**Oh My OpenCode** 是一个 OpenCode 的增强插件，号称 "最好的 Agent Harness"。它的核心理念借用希腊神话中西西弗斯（Sisyphus）永不停歇推巨石的故事——让 AI Agent 像西西弗斯一样**永不放弃，持续工作直到任务完成**。

---

## 核心概念

### 🪄 魔法关键词: `ultrawork`

只需在 prompt 中加入 `ultrawork`（或简写 `ulw`），所有功能自动激活：

- ⚡ 并行 Agent 执行
- 🔄 后台任务处理
- 🔍 深度代码探索
- ✅ 持续执行直到任务完成

```
// 示例：只需要加上 ulw 关键词
ulw 帮我重构这个模块的代码
```

---

## Agent 团队架构

Oh My OpenCode 采用多 Agent 协作模式，每个 Agent 专注不同领域：

| Agent 名称 | 角色定位 | 使用模型 |
|-----------|---------|---------|
| **Sisyphus** | 主 Agent，总指挥 | Opus 4.5 High |
| **Prometheus** | 规划者 | - |
| **Oracle** | 设计与调试 | GPT 5.2 Medium |
| **Frontend UI/UX Engineer** | 前端开发 | Gemini 3 Pro |
| **Librarian** | 文档/开源代码探索 | Claude Sonnet 4.5 |
| **Explore** | 快速代码库搜索 | Grok Code |
| **Multimodal Looker** | 多模态分析 | - |

---

## 核心功能

### 开发工具集成

| 功能 | 说明 |
|------|------|
| **Full LSP 支持** | 语言服务器协议，支持重构、重命名、诊断 |
| **AST-aware 搜索** | 基于抽象语法树的代码搜索 |
| **AstGrep 支持** | 语法感知的代码模式匹配 |

### 任务管理

| 功能 | 说明 |
|------|------|
| **Todo Continuation Enforcer** | 强制 Agent 完成未完成的任务 |
| **Ralph Loop** | 循环执行直到任务完成 |
| **Auto-Resume** | 自动恢复中断的任务 |

### 代码质量

| 功能 | 说明 |
|------|------|
| **Comment Checker** | 防止 AI 添加过多注释 |
| **Think Mode** | 深度思考模式 |

### 兼容性

- **Claude Code 完全兼容**
  - Command
  - Agent
  - Skill
  - MCP
  - Hook (PreToolUse, PostToolUse, UserPromptSubmit, Stop)

---

## 内置 MCP 服务

| MCP 名称 | 功能 |
|---------|------|
| **Exa** | 网络搜索 |
| **Context7** | 官方文档查询 |
| **Grep.app** | GitHub 代码搜索 |

---

## 工作流程示例

Sisyphus Agent 的典型工作方式：

1. **并行探索** - 不浪费时间自己找文件，派出后台任务让更快更便宜的模型并行探索
2. **LSP 重构** - 使用 LSP 进行重构，更确定性、更安全、更精准
3. **专业委托** - 需要 UI 时委托给 Gemini 3 Pro，卡住时调用 GPT 5.2 获得战略支援
4. **实时研究** - 复杂框架？生成子 Agent 实时消化源码和文档
5. **代码整洁** - 清理无用注释，保持代码库整洁
6. **任务强制** - 如果没完成就强制继续 "推石头"，确保任务完成

---

## 配置

### 配置文件位置

- **项目级配置**: `.opencode/oh-my-opencode.json`
- **用户级配置**: `~/.config/opencode/oh-my-opencode.json`

### 配置特性

- ✅ JSONC 支持（允许注释和尾逗号）
- ✅ Agent 模型/温度/提示词自定义
- ✅ 内置 Skills: `playwright`（浏览器自动化）、`git-master`（原子提交）
- ✅ 后台任务并发限制配置
- ✅ 25+ 内置 Hooks，可通过 `disabled_hooks` 禁用
- ✅ 领域分类任务委托（visual, business-logic, custom）

### 使用自己的 API 配置 Sisyphus

如果你想使用自己的 API Key 而不是默认配置，可以在配置文件中指定每个 Agent 使用的模型：

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/code-yeongyu/oh-my-opencode/master/assets/oh-my-opencode.schema.json",
  
  // 配置各个 Agent 使用的模型
  "agents": {
    // Sisyphus 主 Agent
    "Sisyphus": {
      "model": "anthropic/claude-opus-4",
      "temperature": 0.3
    },
    
    // Oracle - 调试助手
    "oracle": {
      "model": "openai/gpt-4"
    },
    
    // Librarian - 文档研究
    "librarian": {
      "model": "anthropic/claude-sonnet-4-5"
    },
    
    // Explore - 代码探索（使用便宜快速的模型）
    "explore": {
      "model": "anthropic/claude-haiku-4-5"
    },
    
    // Planner - 规划器
    "Prometheus (Planner)": {
      "model": "openai/gpt-5.2"
    }
  }
}
```

### 快捷安装（推荐）

运行交互式安装器，它会询问你的 API 提供商并自动生成配置：

```bash
bunx oh-my-opencode install
```

### 查看可用模型

```bash
opencode models
```

### Sisyphus Agent 配置选项

```jsonc
{
  "sisyphus_agent": {
    "disabled": false,           // 是否禁用 Sisyphus 编排
    "default_builder_enabled": false,  // 是否启用 OpenCode-Builder
    "planner_enabled": true,     // 是否启用 Prometheus 规划器
    "replace_plan": true         // 是否替换默认 plan agent
  }
}
```

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `disabled` | `false` | 禁用所有 Sisyphus 编排 |
| `default_builder_enabled` | `false` | 启用 OpenCode-Builder agent |
| `planner_enabled` | `true` | 启用 Prometheus 规划器 |
| `replace_plan` | `true` | 替换默认 plan agent |

---

## 安装

### 方式一：让 AI Agent 安装（推荐）

将以下内容粘贴给你的 AI Agent：

```
Install and configure oh-my-opencode by following the instructions here: https://raw.githubusercontent.com/code-yeongyu/oh-my-opencode/refs/heads/master/docs/guide/installation.md
```

### 方式二：Agent 自行获取

```bash
curl -s https://raw.githubusercontent.com/code-yeongyu/oh-my-opencode/refs/heads/master/docs/guide/installation.md
```

---

## 卸载

```bash
# 使用 jq 移除用户配置
jq 'del(.plugins[] | select(. == "@code-yeongyu/oh-my-opencode"))' ~/.config/opencode/config.json

# 移除项目配置（如果存在）
rm -rf .opencode/oh-my-opencode.json
```

---

## 与其他工具的关系

作者声称：
> "如果 OpenCode 是 Debian/Arch，那么 Oh My OpenCode 就是 Ubuntu/Omarchy"

该项目深受 [AmpCode](https://ampcode.com) 和 [Claude Code](https://code.claude.com/docs/overview) 的影响，移植并改进了它们的功能。

---

## 总结

**Oh My OpenCode** 是一个功能强大的"开箱即用"OpenCode 插件：

- 🤖 **多模型协作** - 不同任务使用最适合的模型
- 🔧 **丰富的开发工具** - LSP、AST、重构支持
- ✅ **任务强制完成** - Todo Enforcer 确保工作完成
- 🚀 **后台并行执行** - 像真正的开发团队一样工作
- 📦 **开箱即用** - 安装即可使用，无需复杂配置

---

*文档生成时间: 2026-01-28*
