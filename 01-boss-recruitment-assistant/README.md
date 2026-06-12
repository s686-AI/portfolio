# Boss招聘助手 - Chrome浏览器扩展

一个智能招聘辅助工具，帮助求职者在Boss直聘平台上识别虚假招聘风险，生成面试话术。

## 功能特性

### 虚假招聘风险检测
- 基于规则引擎实时分析职位风险
- 黑名单公司检测
- 关键词风险识别
- 薪资异常分析
- 自定义过滤规则

### AI智能回复生成
- 集成MiMo/Anthropic API
- 生成三种风格回复：正式、简洁、主动
- 流式响应支持
- 面试问题建议

### 职位信息提取
- 自动解析职位详情
- 提取薪资范围、公司信息
- 职位历史记录

### 风险高亮标记
- 在页面上直接标记高风险职位
- 颜色编码：红色（高风险）、橙色（可疑）

## 技术栈

- **前端框架：** React 18 + TypeScript
- **构建工具：** Vite
- **样式方案：** Tailwind CSS
- **浏览器扩展：** Chrome Extension Manifest V3
- **测试框架：** Vitest

## 项目结构

```
src/
├── background/          # Background Service Worker
│   ├── background.ts    # 主入口
│   ├── message-router.ts # 消息路由
│   ├── storage.ts       # 存储管理
│   ├── heartbeat.ts     # 心跳检测
│   ├── event-bus.ts     # 事件总线
│   ├── rules-engine/    # 规则引擎
│   │   ├── engine.ts    # 引擎核心
│   │   ├── blacklist.ts # 黑名单检测
│   │   ├── keyword-detector.ts # 关键词检测
│   │   ├── salary-analyzer.ts # 薪资分析
│   │   └── custom-rules.ts # 自定义规则
│   └── mimo/            # AI集成
│       ├── client.ts    # API客户端
│       ├── prompt.ts    # 提示词模板
│       ├── chat-prompt.ts # 聊天提示词
│       ├── retry.ts     # 重试机制
│       └── queue.ts     # 任务队列
├── content/             # Content Script
│   ├── content.ts       # 主入口
│   ├── job-extractor.ts # 职位信息提取
│   ├── chat-extractor.ts # 聊天内容提取
│   ├── dom-observer.ts  # DOM变化监听
│   ├── chat-observer.ts # 聊天页面监听
│   ├── dom-highlighter.ts # DOM高亮标记
│   └── text-cleaner.ts  # 文本清理
├── shared/              # 共享模块
│   ├── types.ts         # 类型定义
│   ├── constants.ts     # 常量定义
│   ├── utils.ts         # 工具函数
│   └── message-validator.ts # 消息验证
└── sidepanel/           # Side Panel UI
    ├── sidepanel.tsx    # 主入口
    ├── sidepanel.html   # HTML模板
    ├── sidepanel.css    # 样式
    └── components/      # React组件
        ├── EmptyState.tsx
        ├── JobCard.tsx
        ├── JobHistory.tsx
        ├── QuestionList.tsx
        ├── ReplyTemplate.tsx
        ├── RiskScore.tsx
        ├── RiskTags.tsx
        └── SettingsPanel.tsx
```

## 安装与使用

### 开发环境

```bash
# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build

# 运行测试
npm test
```

### 安装扩展

1. 运行 `npm run build` 生成生产版本
2. 打开 Chrome 浏览器，访问 `chrome://extensions/`
3. 开启「开发者模式」
4. 点击「加载已解压的扩展程序」
5. 选择 `dist` 目录

### 配置

1. 点击扩展图标打开 Side Panel
2. 进入设置页面
3. 配置 MiMo API Key（支持 MiMo 和 Anthropic API）
4. 可选：配置薪资期望、自定义过滤规则

## 使用场景

1. **浏览职位时** - 自动检测并标记高风险职位
2. **查看职位详情时** - 显示风险评分和风险点
3. **与HR聊天时** - 生成智能回复和面试问题
4. **职位历史** - 查看过往分析的职位记录

## 架构设计

### 消息流

```
Content Script → Background Service Worker → Side Panel
     ↓                    ↓                      ↓
职位数据提取         规则引擎分析           UI展示
聊天内容提取         AI API调用            历史记录
DOM高亮标记          数据存储              设置管理
```

### 核心模块

1. **RulesEngine** - 本地规则引擎，快速检测常见风险
2. **MimoClient** - AI API客户端，深度分析职位风险
3. **StorageManager** - 数据存储管理，支持职位历史和配置
4. **MessageRouter** - 消息路由，协调各模块通信

## 许可证

MIT License
