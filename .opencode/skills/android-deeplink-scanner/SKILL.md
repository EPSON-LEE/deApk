---
name: android-deeplink-scanner
description: Automated Android Security Research - Deep Link Injection Vulnerability Scanner for System Apps
---

# Android Deep Link Scanner

自动化扫描 Android 系统预装应用中的 **Deep Link 注入导致 WebView 任意 URL 跳转** 漏洞。

## 快速开始

```bash
# 扫描 OPPO 系统应用
python3 .opencode/skills/android-deeplink-scanner/cli/main.py scan oppo

# 或使用快捷脚本
./scan.sh scan oppo
```

## 环境要求

- **Python 3.8+**
- **ADB** (Android SDK Platform Tools)
- **JADX** (APK 反编译工具)
- **USB 连接的 Android 设备**（已启用 ADB 调试）

## 使用方式

### 1. 检查环境

```bash
python3 .opencode/skills/android-deeplink-scanner/cli/main.py check-env
```

### 2. 查看可用厂商

```bash
python3 .opencode/skills/android-deeplink-scanner/cli/main.py list-vendors
```

支持厂商：**huawei, oppo, xiaomi, honor, vivo**

### 3. 开始扫描

```bash
# 基础扫描
python3 .opencode/skills/android-deeplink-scanner/cli/main.py scan [VENDOR]

# 恢复扫描
python3 .opencode/skills/android-deeplink-scanner/cli/main.py scan [VENDOR] --resume
```

## 漏洞判定标准

一个有效的漏洞必须同时满足以下三个条件：

### 1. 入口暴露 (Entry)

- `AndroidManifest.xml` 中存在 `android:scheme` 且 `android:exported="true"` 的 Activity
- 必须包含 `android.intent.category.BROWSABLE` Category

### 2. 危险调用 (Sink)

- Activity 代码中调用了 `webView.loadUrl(variable)` 或 `loadURI()`

### 3. 污点通路 (Taint Flow)

- 变量值直接源自 Intent 的 Deep Link 参数
- 例如：`getIntent().getData().getQueryParameter("url")`
- **关键**: 传递给 `loadUrl` 之前**没有**经过有效的域名白名单校验

## 执行流程

### Phase 0: 目标枚举

```bash
adb shell pm list packages -s
```

获取系统应用列表，根据厂商配置过滤包名。

### Phase 1: 提取与预处理 (Per App)

```bash
# 定位 APK
adb shell pm path [PACKAGE_NAME]

# 拉取 APK
adb pull [REMOTE_PATH] [LOCAL_PATH]

# 反编译（跳过资源文件加速）
jadx -d [OUTPUT_DIR] --no-assets [APK_PATH]
```

### Phase 2: 静态分析

#### Step A: Manifest 解析

- 读取 `AndroidManifest.xml`
- 查找所有 `<data android:scheme="..." />` 且具备 `BROWSABLE` 的 Activity
- 记录 `Scheme`、`Host`、`Activity`

#### Step B: 污点分析

- **Source 追踪**: 提取 `getIntent().getData()`, `getQueryParameter()` 调用
- **变量追踪**: 记录污点变量赋值
- **Sink 检测**: 检查 `loadUrl(变量)` 是否使用污点变量
- **校校验检查**: 识别白名单校验模式

### Phase 3: 批处理模式

- 每批 **5 个应用**
- 扫描完一批后输出汇总报告
- 等待用户确认后继续下一批
- 支持中断和恢复 (`--resume`)

### Phase 4: 报告与 PoC 生成

- **JSON 报告**: `scan_report.json`
- **Markdown 报告**: `scan_report.md`
- **PoC HTML**: `[PACKAGE_NAME]_poc.html`

## 输出格式

### 批次报告

```
==================================================
📦 Batch 1 (5 packages)
==================================================
🔴 [VULNERABLE] com.example.vulnerable
  - Scheme: myapp
  - Host: webview
  - Param: url
  - PoC: ./oppo/reports/com.example.vulnerable_poc.html
✅ [SAFE] com.example.safe
--------------------------------------------------
```

### JSON 报告

```json
{
  "scan_time": "2026-01-29T18:00:00",
  "vendor": "oppo",
  "summary": {
    "vulnerable": 2,
    "potential": 5,
    "safe": 43
  },
  "vulnerabilities": [...]
}
```

## 配置系统

### 厂商配置 (`config/vendors.json`)

每个厂商可配置：
- **filter_patterns**: 包名匹配模式
- **exclude_patterns**: 排除模式（系统框架包）

```json
{
  "oppo": {
    "filter_patterns": ["^com\\.oppo\\.", "^com\\.heytap\\."],
    "exclude_patterns": ["^android\\.", "^com\\.google\\."]
  }
}
```

### 扫描器配置 (`config/scanner_config.json`)

```json
{
  "scanner": {
    "batch_size": 5,
    "timeout_per_app": 300
  },
  "analysis": {
    "enable_cross_file_tracking": true,
    "skip_odex_apps": true
  }
}
```

## 常用命令

```bash
# 检查环境
./scan.sh check-env

# 列出厂商
./scan.sh list-vendors

# 扫描指定厂商
./scan.sh scan oppo
./scan.sh scan huawei
./scan.sh scan xiaomi

# 恢复扫描
./scan[.sh scan oppo --resume
```

## 核心特性

| 特性 | 说明 |
|------|------|
| **统一架构** | 纯 Python 模块化设计 |
| **配置系统** | JSON 配置文件，支持自定义 |
| **污点分析** | 变量追踪 + 作用域分析 |
| **批处理** | 可配置批次，实时汇总 |
| **状态恢复** | 支持增量扫描 (`--resume`) |
| **多格式报告** | JSON + HTML + Markdown |
| **增强 PoC** | 多 Payload + 实时日志 |
| **厂商隔离** | 完整的配置管理系统 |

## 目录结构

```
./[VENDOR]/
├── temp/      # 临时文件（APK、反编译源码）
├── reports/   # 扫描报告和 PoC 文件
├── apks/      # APK 备份
└── [VENDOR]_scan_state.json  # 扫描状态（用于恢复）
```

## PoC 使用

生成的 HTML PoC 支持：
- **多种 Payload**: Google, Baidu, JavaScript, Data URI, 自定义
- **实时日志**: 显示操作状态
- **URL 预览**: 生成前预览 Deep Link
- **状态检测**: 尝试检测是否成功触发

打开生成的 HTML 文件，选择 Payload，点击 "Execute Exploit"。

## 限制和注意事项

### 当前限制

1. **污点分析**: 基于文件级分析，不支持完整的 CFG/DFG
2. **跨方法追踪**: 仅支持同文件变量追踪
3. **误判可能**: 静态分析局限，建议人工验证高危漏洞

### 建议改进方向

1. 集成 **FlowDroid** 进行专业污点分析
2. 添加 **Semgrep** 规则进行模式匹配
3. 实现 **动态验证**（实际触发 PoC 并检测）
