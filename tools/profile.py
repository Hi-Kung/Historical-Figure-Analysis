import json
import os
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from datetime import datetime

@tool
def generate_profile(input_str: str) -> str:
    """生成人物档案 Markdown。输入应为 JSON 字符串，包含 person 和 key_info 字段。"""
    try:
        data = json.loads(input_str)
        person = data.get("person", "")
        key_info = data.get("key_info", "")
    except json.JSONDecodeError:
        return f"错误：generate_profile 需要接收 JSON 对象，包含 'person' 和 'key_info'，但收到: {input_str}"
    
    if not person or not key_info:
        return f"错误：JSON 必须包含 'person' 和 'key_info' 字段。收到: {data}"

    llm = ChatOpenAI(
        model="deepseek-ai/DeepSeek-V3",
        openai_api_key=os.environ.get("SILICONFLOW_API_KEY"),
        openai_api_base="https://api.siliconflow.cn/v1",
        temperature=0.3
    )
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prompt = f"""请根据以下关于{person}的关键信息，生成一份完整的人物档案 Markdown 文档。

关键信息：
{key_info}

档案结构要求：
# {person} 人物档案
## 基本信息（表格或列表）
## 主要成就（编号列表，每条简洁有力）
## 性格标签（横排，用·分隔）
## 名言金句（引用格式，注明出处）
## 自媒体创作建议（反差点、现代对标、适合辩题）
---
*档案由 AI Agent 自动生成，生成时间：{now}*

要求：语言简洁有力，适合直接用于内容创作参考。"""

    response = llm.invoke(prompt)
    return response.content