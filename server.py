#!/usr/bin/env python3
"""
MCP Python Demo Server
使用官方 MCP SDK 实现的示例服务器
包含3个工具和2个资源
"""

import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    Resource,
    ErrorData,
    INTERNAL_ERROR,
    INVALID_PARAMS,
)

# 创建 MCP 服务器实例
app = Server("mcp-python-demo-zyt")


# ==================== 工具实现 ====================

@app.call_tool()
async def calculator(params: Dict[str, Any]) -> List[TextContent]:
    """
    计算器工具 - 支持基础四则运算
    
    Args:
        operation: 操作类型 (add/subtract/multiply/divide)
        a: 第一个数字
        b: 第二个数字
    """
    try:
        operation = params.get("operation", "")
        a = float(params.get("a", 0))
        b = float(params.get("b", 0))
        
        if operation == "add":
            result = a + b
            symbol = "+"
        elif operation == "subtract":
            result = a - b
            symbol = "-"
        elif operation == "multiply":
            result = a * b
            symbol = "*"
        elif operation == "divide":
            if b == 0:
                raise ValueError("Cannot divide by zero")
            result = a / b
            symbol = "/"
        else:
            raise ValueError(f"Unknown operation: {operation}")
        
        return [TextContent(
            type="text",
            text=f"计算结果: {a} {symbol} {b} = {result}"
        )]
    except Exception as e:
        return [TextContent(
            type="text", 
            text=f"计算错误: {str(e)}"
        )]


@app.call_tool()
async def weather(params: Dict[str, Any]) -> List[TextContent]:
    """
    天气查询工具 - 模拟天气数据
    
    Args:
        city: 城市名称 (支持 Beijing, Shanghai, Guangzhou, Shenzhen, Hangzhou)
    """
    try:
        city = params.get("city", "Beijing")
        
        # 模拟天气数据库
        weather_db = {
            "beijing": {"temp": 22, "condition": "晴朗", "humidity": 45},
            "shanghai": {"temp": 25, "condition": "多云", "humidity": 65},
            "guangzhou": {"temp": 28, "condition": "雷阵雨", "humidity": 80},
            "shenzhen": {"temp": 29, "condition": "阴", "humidity": 75},
            "hangzhou": {"temp": 24, "condition": "小雨", "humidity": 70},
        }
        
        city_key = city.lower().replace(" ", "")
        
        if city_key not in weather_db:
            available = ", ".join(weather_db.keys())
            return [TextContent(
                type="text",
                text=f"抱歉，暂不支持城市 '{city}'。可用城市: {available}"
            )]
        
        data = weather_db[city_key]
        return [TextContent(
            type="text",
            text=f"🌤️ {city} 天气:\n"
                 f"温度: {data['temp']}°C\n"
                 f"天气: {data['condition']}\n"
                 f"湿度: {data['humidity']}%"
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"查询失败: {str(e)}"
        )]


@app.call_tool()
async def text_analysis(params: Dict[str, Any]) -> List[TextContent]:
    """
    文本分析工具 - 统计文本信息
    
    Args:
        text: 待分析的文本内容
    """
    try:
        text = params.get("text", "")
        
        if not text:
            return [TextContent(type="text", text="请输入需要分析的文本")]
        
        # 基础统计
        char_count = len(text)
        char_no_space = len(text.replace(" ", "").replace("\n", ""))
        
        # 英文单词数（简单统计）
        words = re.findall(r'\b[a-zA-Z]+\b', text)
        word_count = len(words)
        
        # 中文字符数
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        
        # 行数
        line_count = len(text.split('\n'))
        
        # 简单情感分析（基于关键词）
        positive_words = ['good', 'great', 'excellent', 'awesome', 'love', '喜欢', '好', '棒', '优秀']
        negative_words = ['bad', 'terrible', 'awful', 'hate', '讨厌', '差', '糟', '坏']
        
        text_lower = text.lower()
        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)
        
        if pos_count > neg_count:
            sentiment = "😊 积极"
        elif neg_count > pos_count:
            sentiment = "😞 消极"
        else:
            sentiment = "😐 中性"
        
        result = f"📊 文本分析报告:\n\n"
        result += f"总字符数: {char_count}\n"
        result += f"非空字符: {char_no_space}\n"
        result += f"英文单词: {word_count}\n"
        result += f"中文字符: {chinese_chars}\n"
        result += f"行数: {line_count}\n"
        result += f"情感倾向: {sentiment}"
        
        return [TextContent(type="text", text=result)]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"分析错误: {str(e)}"
        )]


# ==================== 资源实现 ====================

@app.read_resource()
async def read_resource(uri: str) -> str:
    """
    读取资源内容
    
    支持:
    - config://app - 应用配置
    - greeting://{name} - 动态问候
    """
    try:
        if uri == "config://app":
            config = {
                "name": "MCP Python Demo",
                "version": "1.0.0",
                "author": "YaBoom",
                "features": {
                    "tools": ["calculator", "weather", "text_analysis"],
                    "resources": ["config://app", "greeting://{name}"]
                },
                "server_time": datetime.now().isoformat()
            }
            return json.dumps(config, indent=2, ensure_ascii=False)
        
        elif uri.startswith("greeting://"):
            name = uri.replace("greeting://", "")
            if not name:
                name = "Guest"
            
            hour = datetime.now().hour
            if 5 <= hour < 12:
                time_greeting = "早上好"
            elif 12 <= hour < 18:
                time_greeting = "下午好"
            else:
                time_greeting = "晚上好"
            
            greetings = [
                f"{time_greeting}，{name}！欢迎使用 MCP Python Demo！",
                f"嗨，{name}！今天也是充满代码的一天！",
                f"欢迎回来，{name}！准备好构建精彩应用了吗？"
            ]
            
            import random
            return random.choice(greetings)
        
        else:
            raise ValueError(f"Unknown resource URI: {uri}")
    
    except Exception as e:
        raise Exception(f"Resource error: {str(e)}")


@app.list_resources()
async def list_resources() -> List[Resource]:
    """列出所有可用资源"""
    return [
        Resource(
            uri="config://app",
            name="Application Configuration",
            mimeType="application/json",
            description="应用配置信息，包含版本、功能列表等"
        ),
        Resource(
            uri="greeting://{name}",
            name="Dynamic Greeting",
            mimeType="text/plain",
            description="个性化动态问候语，替换 {name} 为你的名字"
        )
    ]


# ==================== 工具列表 ====================

@app.list_tools()
async def list_tools() -> List[Tool]:
    """列出所有可用工具"""
    return [
        Tool(
            name="calculator",
            description="基础计算器，支持加减乘除运算",
            inputSchema={
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "运算类型: add(加), subtract(减), multiply(乘), divide(除)"
                    },
                    "a": {
                        "type": "number",
                        "description": "第一个操作数"
                    },
                    "b": {
                        "type": "number",
                        "description": "第二个操作数"
                    }
                },
                "required": ["operation", "a", "b"]
            }
        ),
        Tool(
            name="weather",
            description="查询指定城市的天气信息",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称 (如: Beijing, Shanghai, Guangzhou)"
                    }
                },
                "required": ["city"]
            }
        ),
        Tool(
            name="text_analysis",
            description="分析文本内容，统计字数、词数、情感倾向等",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "需要分析的文本内容"
                    }
                },
                "required": ["text"]
            }
        )
    ]


# ==================== 主入口 ====================

async def main():
    """服务器主入口"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
