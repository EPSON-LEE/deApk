# oh-my-opencode 工作流模式指南

本文档说明 deApk 项目中 oh-my-opencode 的各种工作流模式及其使用场景。

## 配置概览

当前配置文件：`.opencode/oh-my-opencode.json`

### 底层 Agents（执行者）

基于 [oh-my-opencode 官方文档](https://github.com/code-yeongyu/oh-my-opencode)

| Agent | 描述 | 默认用途 |
|-------|------|---------|
| **sisyphus** | 主协调 Agent | 完整开发工作流，持续迭代直到完成 |
| **hephaestus** | 自主深度工作者 | 目标导向执行，无需分步指令 |
| **prometheus** | 规划 Agent | 制定计划和策略 |
| **oracle** | 设计与调试 Agent | 架构设计、问题诊断 |
| **librarian** | 知识检索 Agent | 官方文档、代码库搜索 |
| **explore** | 快速探索 Agent | 代码库 grep、快速分析 |

> [!NOTE]
> **工作流模式 vs Agents**
> - **工作流**（sisyphus、hephaestus、atlas）是顶层入口，用户通过 Tab 选择
> - **Agents** 是底层执行者，被工作流自动调用
> - 配置文件定义 Agents 使用的模型，工作流会自动选择合适的 Agents

---

## 工作流模式（顶层）

### 1️⃣ Sisyphus - 主协调工作流

**神话隐喻**：西西弗斯不断推石上山，象征持续迭代直到完成

**核心特性**：
- ✅ 主协调者，保持主 Agent 上下文精简
- ✅ 并行调度多个子 Agents 进行探索
- ✅ 强制任务完成（Todo Enforcer），不会中途放弃
- ✅ 利用 LSP 进行重构，更安全和精确

**适用场景**：
- 从零开始的新功能开发
- 需要规划→实现→测试→优化的完整流程
- **复杂的 APK 批量扫描任务**

**执行流程**：
```
分析任务 → 并行派遣探索 Agents → 收集上下文 → 执行实现 → 验证 → 强制完成
```

**调用的 Agents**：自动选择 `prometheus`（规划）、`librarian`（搜索）、`explore`（快速分析）、`oracle`（实现）

**使用方式**：
```bash
# 方式 1: 直接使用（自动选择工作流）
"扫描 OPPO 所有系统应用，查找 Deep Link 注入漏洞"

# 方式 2: 强制使用 sisyphus（使用 uw 前缀）
uw sisyphus "扫描 OPPO 所有系统应用"

# 方式 3: 魔法关键词（启用所有特性）
ultrawork 扫描 OPPO 系统应用
# 或简写
ulw 扫描 OPPO 系统应用
```

---

### 2️⃣ Hephaestus - 自主深度工作流

**神话隐喻**：火神工匠，打造武器的神匠，象征精准和专注

**核心特性**（灵感来自 AmpCode deep mode）：
- ✅ **目标导向**：给他目标，不需要分步指令
- ✅ **先研究后行动**：并行启动 2-5 个探索 Agents 收集信息
- ✅ **端到端完成**：确保任务 100% 完成并提供验证证据
- ✅ **模式匹配**：搜索现有代码库，匹配项目风格（无 AI 痕迹）
- ✅ **精准执行**：像大师级工匠，手术级精确，恰到好处

**适用场景**：
- 代码重构和性能优化
- 架构改进
- 需要深度探索的复杂任务
- **优化扫描器性能、重构污点分析引擎**

**执行流程**：
```
理解目标 → 并行探索（2-5 agents）→ 模式匹配 → 精准执行 → 端到端验证
```

**调用的 Agents**：自动并行调用 `explore`、`librarian`，然后使用 `oracle` 执行

**使用方式**：
```bash
uw hephaestus "重构污点分析模块，提升扫描速度"
```

---

### 3️⃣ Atlas - 代码库理解工作流

**神话隐喻**：擎天神，承载世界，象征全局视野

**适用场景**：
- ✅ 理解大型代码库
- ✅ 绘制架构图
- ✅ 查找依赖关系
- ✅ **首次分析 APK 结构**

**执行流程**：
```
扫描项目结构 → 分析文件关系 → 构建知识图谱 → 生成总结报告
```

**调用的 Agents**：`librarian`, `explore`, `oracle`

**示例命令**：
```bash
# 使用 atlas 理解某个系统应用的架构
使用 atlas 模式，分析 APK 的 Manifest 和代码结构
```

---

### 4️⃣ Build - 快捷构建操作

**适用场景**：
- 快速构建项目
- 运行编译命令
- 生成构建脚本

**执行流程**：
```
识别构建系统 → 执行构建命令 → 报告结果
```

---

### 5️⃣ Plan - 快捷规划操作

**适用场景**：
- 只需要生成计划，不执行
- 快速评估工作量
- 设计技术方案

**执行流程**：
```
分析需求 → 生成 implementation_plan.md → 返回
```

---

## 针对 deApk 扫描项目的推荐

### 场景 1：批量扫描系统应用（推荐 Sisyphus）

**推荐工作流**：**Sisyphus** 主协调模式

```bash
# 方式 1: 让 sisyphus 自动处理
ulw 扫描 OPPO 所有系统应用，查找 Deep Link 注入漏洞

# 方式 2: 明确指定 sisyphus
uw sisyphus 扫描 OPPO 系统应用
```

**Sisyphus 会自动**：
1. 并行派遣 `explore` agents 快速扫描项目结构
2. 调用 `librarian` 查找 Deep Link 相关文档
3. 使用 `oracle` 执行扫描命令 `python cli/main.py scan oppo`
4. 监控扫描进度，强制任务完成（Todo Enforcer）
5. 生成报告和 PoC

---

### 场景 2：首次理解 APK 架构（推荐 Atlas）

**推荐工作流**：**Atlas** 代码库理解模式

```bash
uw atlas 分析 com.oppo.market 的架构和 Deep Link 配置
```

**Atlas 会自动**：
1. 并行调用 `explore` + `librarian` agents
2. 反编译 APK，解析 Manifest
3. 构建组件依赖图谱
4. 生成架构总结报告

---

### 场景 3：优化和重构扫描器（推荐 Hephaestus）

**推荐工作流**：**Hephaestus** 自主深度工作模式

```bash
uw hephaestus 重构污点分析模块，提升扫描速度 50%
```

**Hephaestus 会自动**：
1. 并行启动 2-5 个 `explore` agents 分析现有代码
2. 识别性能瓶颈和重构机会
3. 搜索项目中的模式，匹配代码风格
4. 执行精准重构
5. 端到端验证功能正确性和性能提升

---

## 配置说明

### Sisyphus Agent 配置

```json
"sisyphus_agent": {
    "disabled": false,        // 启用自动工作流选择
    "planner_enabled": true,  // 启用规划功能
    "replace_plan": true      // 允许替换计划
}
```

**当前配置**：Sisyphus 已启用，会自动根据任务选择合适的 agent。

### Categories 配置

```json
"categories": {
    "quick": {...},              // 快速模式
    "visual-engineering": {...}  // 可视化工程模式
}
```

---

## 常见问题

### Q1: 为什么 Tab 时看不到配置文件中的 agents？

**A**: Tab 显示的是**顶层工作流模式**（sisyphus、hephaestus、atlas、prometheus），而不是底层 agents（oracle、librarian、explore）。工作流会自动调用配置的 agents。

### Q2: `uw` 和 `ulw` 是什么？

**A**: 
- `uw` = "use workflow"，手动指定工作流，例如 `uw sisyphus "任务"`
- `ulw` / `ultrawork` = 魔法关键词，启用所有高级特性（并行 agents、后台任务、深度探索、强制完成）

### Q3: 如何强制使用某个工作流？

**A**: 使用 `uw` 前缀：
```bash
uw sisyphus "扫描 OPPO 应用"   # 强制用 sisyphus
uw hephaestus "重构代码"       # 强制用 hephaestus
uw atlas "理解架构"            # 强制用 atlas
```

### Q4: 扫包任务应该用哪个工作流？

**A**: 
- **批量扫描** → `ulw` 或 `uw sisyphus`（主协调，并行处理）
- **首次分析** → `uw atlas`（理解代码结构）
- **优化重构** → `uw hephaestus`（深度工作，精准执行）

### Q5: 配置文件中的 agents 有什么用？

**A**: 配置文件定义每个 agent 使用的**模型和参数**。工作流会自动选择合适的 agents，但使用您配置的模型（例如 `myprovider/ark-code-latest`）。

---

## 参考链接

- [oh-my-opencode 官方文档](https://github.com/code-yeongyu/oh-my-opencode)
- [Android DeepLink Scanner Skill](/.opencode/skills/android-deeplink-scanner/SKILL.md)
