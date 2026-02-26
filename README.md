# MCP Python Demo

基于官方 MCP SDK 的 Python 服务器实现，包含计算器、天气查询、文本分析三个工具，以及配置文件和动态问候两个资源。

## 功能特性

### 工具 (Tools)
1. **calculator** - 支持加减乘除的基础计算器
2. **weather** - 模拟天气查询（支持多个城市）
3. **text_analysis** - 文本统计分析（字数、词数、 sentiment）

### 资源 (Resources)
1. **config://app** - 应用配置信息
2. **greeting://{name}** - 动态个性化问候

## 安装运行

```bash
# 安装依赖
pip install mcp>=1.0.0

# 运行服务器
python server.py

# 或使用 MCP CLI
mcp run server.py
```

## 项目结构

```
.
├── server.py          # MCP 服务器主文件
├── requirements.txt   # 依赖列表
└── README.md         # 项目说明
```

## 协议支持

- stdio (标准输入输出)
- SSE (服务器发送事件) - 可扩展

## License

MIT
