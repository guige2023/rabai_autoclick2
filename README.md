# RabAI AutoClick

<div align="center">

![Version](https://img.shields.io/badge/version-1.4.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.8+-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**智能桌面自动化工具 | OCR文字识别 | 浏览器自动化 | AI脚本生成**

</div>

---

## 📖 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [详细文档](#详细文档)
- [AI脚本生成](#ai脚本生成)
- [浏览器自动化](#浏览器自动化)
- [打包部署](#打包部署)
- [常见问题](#常见问题)

---

## 功能特性

### 🎯 核心功能

| 功能模块 | 描述 |
|---------|------|
| **可视化编辑器** | PyQt5 拖拽式界面，无需编程即可创建自动化流程 |
| **OCR文字识别** | 支持中英文识别，智能点击指定文字位置 |
| **浏览器自动化** | 基于 Playwright，支持页面操作、数据采集 |
| **AI脚本生成** | 火山引擎/OpenAI/DeepSeek，自然语言生成代码 |
| **录制回放** | 录制鼠标键盘操作，自动生成工作流 |
| **循环执行** | 支持设置循环次数和间隔时间 |
| **内存优化** | 智能缓存管理，自动清理释放内存 |

### 🖱️ 鼠标操作

| 动作类型 | 功能描述 | 参数说明 |
|---------|---------|---------|
| **鼠标点击** | 在指定坐标执行点击操作 | `x`, `y`: 坐标位置<br>`button`: 左键/右键/中键 |
| **鼠标移动** | 移动鼠标到指定位置 | `x`, `y`: 目标坐标 |
| **鼠标拖拽** | 从起点拖拽到终点 | `start_x`, `start_y`, `end_x`, `end_y` |
| **鼠标滚轮** | 模拟滚轮滚动 | `clicks`: 滚动格数<br>`direction`: 向上/向下 |

### ⌨️ 键盘操作

| 动作类型 | 功能描述 |
|---------|---------|
| **键盘输入** | 模拟键盘输入文本（支持中文） |
| **按键操作** | 按下特定按键或组合键 |

### 🔍 图像与文字识别

| 动作类型 | 功能描述 |
|---------|---------|
| **图像识别点击** | 通过模板匹配定位并点击 |
| **OCR文字识别** | 识别屏幕文字并点击指定文本 |

### 🌐 浏览器自动化

| 动作类型 | 功能描述 |
|---------|---------|
| **浏览器打开** | 启动浏览器访问网址 |
| **浏览器点击** | 点击页面元素 |
| **浏览器输入** | 输入文本内容 |
| **获取URL** | 获取当前页面真实URL |
| **获取链接** | 批量获取页面链接 |
| **点击链接** | 点击指定索引的链接 |

---

## 快速开始

### 环境要求

- Python 3.8+
- Windows 10/11 或 macOS 10.14+

### 安装依赖

```bash
# 克隆仓库
git clone https://github.com/guige2023/rabai_autoclick2.git
cd rabai_autoclick2

# 安装核心依赖
pip install -r requirements.txt

# 安装浏览器自动化（可选）
pip install playwright
playwright install chromium
```

### 启动程序

```bash
python main.py
```

---

## 详细文档

### OCR文字识别

#### 参数说明

| 参数 | 说明 |
|------|------|
| `click_text` | 点击包含此文字的区域 |
| `exact_match` | 是否精确匹配 |
| `click_index` | 多个匹配时点击第几个 |
| `preprocess_mode` | 预处理模式：auto(快速)/all(准确) |

#### OCR引擎状态

点击 **"💾 内存" → "📝 OCR引擎状态"** 查看：
- 当前使用的引擎
- 已安装的引擎列表
- 安装指南

### 窗口与区域选择

- **窗口选择**：点击"🪟 窗口"从列表选择目标窗口
- **区域框选**：点击"📐 区域"拖动选择识别区域
- 两者互斥，选择一个会清除另一个

### 循环执行

点击"🔄 循环"设置：
- 循环次数
- 间隔时间（秒）

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `F6` | 开始运行 |
| `F9` | 停止运行 |

---

## AI脚本生成

### 配置AI

1. 点击 **"脚本开发" → "⚙️ AI配置"**
2. 选择AI提供商（火山引擎/OpenAI/DeepSeek）
3. 输入API密钥
4. 点击"测试连接"验证

### 使用AI生成脚本

1. 点击 **"🤖 AI生成"**
2. 用自然语言描述需求，例如：
   - "将变量count乘以2再加10"
   - "判断score是否及格（60分及格）"
   - "将文本按逗号分割成列表"
3. AI自动生成安全代码
4. 点击"运行测试"验证
5. 点击"添加到工作流"

### 支持的AI提供商

| 提供商 | 模型 | 获取API密钥 |
|--------|------|-------------|
| 火山引擎 | doubao-pro-32k | https://console.volcengine.com/ark |
| OpenAI | gpt-4, gpt-3.5-turbo | https://platform.openai.com/api-keys |
| DeepSeek | deepseek-coder | https://platform.deepseek.com/ |

---

## 浏览器自动化

### 使用流程

```
1. 浏览器打开 → 访问目标网站
2. 浏览器输入 → 输入搜索关键词
3. 获取链接 → 获取搜索结果链接
4. 循环点击 → 逐个点击链接获取数据
5. 关闭浏览器 → 释放资源
```

### 示例工作流

项目包含示例工作流：
- `workflows/simple_loop_click.json` - 循环点击示例
- `workflows/example_browser_crawl.json` - 完整爬虫示例

---

## 打包部署

### Windows EXE

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "RabAI AutoClick" main.py
```

### macOS DMG

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "RabAI AutoClick" main.py
hdiutil create -volname "RabAI AutoClick" -srcfolder dist/ -ov -format UDZO "RabAI AutoClick.dmg"
```

---

## 项目结构

```
rabai_autoclick/
├── main.py                 # 程序入口
├── core/                   # 核心逻辑
│   ├── engine.py           # 流程引擎
│   ├── base_action.py      # 动作基类
│   └── context.py          # 上下文管理
├── actions/                # 动作插件
│   ├── browser.py          # 浏览器自动化
│   ├── ocr.py              # OCR识别
│   ├── click.py            # 鼠标点击
│   └── ...
├── ui/                     # 界面
│   └── main_window.py      # 主窗口
├── utils/                  # 工具函数
│   ├── ai_generator.py     # AI脚本生成
│   ├── config.py           # 配置管理
│   ├── validator.py        # 参数校验
│   └── ...
└── workflows/              # 工作流示例
```

---

## 常见问题

### Q: OCR识别不准确？

A: 尝试以下方法：
- 缩小识别区域
- 使用 `all` 预处理模式
- 安装 PaddleOCR 提高准确率

### Q: AI生成失败？

A: 检查：
- API密钥是否正确
- 网络是否正常
- 账户余额是否充足

### Q: 浏览器自动化不工作？

A: 确保：
- 已安装 playwright
- 已运行 `playwright install chromium`

---

## 更新日志

### v1.4.0 (2025-02)
- ✨ 新增AI脚本生成功能（火山引擎/OpenAI/DeepSeek）
- ✨ 新增浏览器自动化模块
- ✨ 新增脚本开发模块
- 🔒 增强代码执行安全性（AST解析）
- 🐛 修复多个已知问题

### v1.3.0 (2025-02)
- ✨ 新增窗口选择和区域框选功能
- ✨ 新增循环执行配置
- ✨ 新增内存优化功能
- ⚡ 优化OCR识别速度

---

## 许可证

[MIT License](LICENSE)

---

<div align="center">

**Made with ❤️ by RabAI Team**

</div>
