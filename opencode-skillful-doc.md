# OpenCode Skills Plugin 技术文档

> 来源: https://github.com/zenobi-us/opencode-skillful

## 概述

OpenCode Skills Plugin 是 [Anthropic Agent Skills 规范](https://github.com/anthropics/skills) 的一个实现，专门为 OpenCode 设计。它提供**懒加载的技能发现和注入**功能，让 AI 编码助手能够按需加载预定义的提示词和资源。

---

## 核心特性

### 1. 按需加载 (On-Demand Skill Injection)

与内置技能自动加载不同，opencode-skillful 采用**懒加载**模式：

| 特点 | 说明 |
|------|------|
| 延迟注入 | 技能在初始化时被发现，但只有在明确请求时才会被注入 |
| 节省 Tokens | 只有实际使用的技能才会消耗 tokens |
| 减少上下文膨胀 | 避免不必要的信息占用上下文窗口 |
| 适合大规模技能库 | 非常适合有 50+ 技能但每次对话只用 2-3 个的场景 |

### 2. 多模型格式支持

可以为不同的 LLM 提供商配置不同的输出格式：

```json
{
  "promptRenderer": "xml",
  "modelRenderers": {
    "claude-3-5-sonnet": "xml",
    "gpt-4": "json",
    "gpt-4-turbo": "json",
    "llama-2-70b": "md"
  }
}
```

### 3. 脚本执行能力

技能可以包含可执行脚本（在 `scripts/` 目录下），Agent 加载技能后可以运行这些脚本来完成特定任务。

---

## 三个核心工具

插件提供三个简单但强大的工具：

### `skill_find` - 技能搜索

```
skill_find words, words words
```

通过关键词搜索发现可用的技能。

### `skill_use` - 技能加载

```
skill_use "skill_name"
```

将特定技能加载到当前对话中。

### `skill_resource` - 资源读取

```
skill_resource skill_relative/resource/path
```

读取技能的参考资料和文档。

---

## 安装配置

### 安装

在 OpenCode 配置文件中添加插件：

**配置文件路径**: `~/.config/opencode/config.json`

```json
{
  "plugins": ["@zenobius/opencode-skillful"]
}
```

---

## 使用流程示例

### 场景：编写更好的 Git Commits

1. **搜索技能**
   ```
   skill_find git commit message
   ```

2. **加载技能**
   ```
   skill_use "git-commits"
   ```

3. **使用技能资源**（如需要）
   ```
   skill_resource git-commits/examples/conventional-commits.md
   ```

### 场景：发现和探索技能

1. 使用 `skill_find` 浏览可用技能
2. 使用 `skill_use` 加载感兴趣的技能
3. 使用 `skill_resource` 深入了解技能的参考资料

---

## 技能结构

创建自定义技能时，需要遵循以下结构：

```
my-skill/
├── SKILL.md          # 必需：技能主文档（包含 YAML frontmatter）
├── scripts/          # 可选：辅助脚本
├── examples/         # 可选：示例和参考实现
└── resources/        # 可选：其他资源文件
```

### SKILL.md 格式

```markdown
---
name: my-skill
description: 技能的简短描述
---

# 技能标题

详细的技能说明和使用指南...
```

---

## 与内置 OpenCode 的区别

| 特性 | 内置 OpenCode | opencode-skillful |
|------|--------------|-------------------|
| 加载方式 | 自动加载所有技能 | 按需懒加载 |
| Token 消耗 | 固定消耗 | 仅使用的技能消耗 |
| 适用场景 | 少量技能 | 大规模技能库 |
| 格式配置 | 统一格式 | 支持多模型多格式 |

---

## 总结

OpenCode Skills Plugin 是一个强大的工具，它通过懒加载机制让 AI 编码助手更高效地使用各种专业能力。对于拥有大量技能但每次只需使用少数几个的工作流程，这个插件可以显著减少 token 消耗并提高效率。

---

*文档生成时间: 2026-01-28*
