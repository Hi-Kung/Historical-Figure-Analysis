import json
import os
from langchain.tools import tool
from langchain_openai import ChatOpenAI

_llm = None
def get_llm():
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model="deepseek-ai/DeepSeek-V3",
            openai_api_key=os.environ.get("SILICONFLOW_API_KEY"),
            openai_api_base="https://api.siliconflow.cn/v1",
            temperature=0
        )
    return _llm

@tool
def extract_key_info(input_str: str) -> str:
    """从原始文本中提取关键信息。输入应为 JSON 字符串，包含 text 和 person 字段。"""
    # 手动解析 JSON
    try:
        data = json.loads(input_str)
        text = data.get("text", "")
        person = data.get("person", "")
    except json.JSONDecodeError:
        return f"错误：extract_key_info 需要接收 JSON 对象，包含 'text' 和 'person'，但收到: {input_str}"
    
    if not text or not person:
        return f"错误：JSON 必须包含 'text' 和 'person' 字段。收到: {data}"

    prompt = f"""请从以下关于{person}的资料中提取关键信息，用结构化格式返回：

资料：
{text}

请提取并返回：
1. 基本信息（生卒年、字号、籍贯、朝代、官职）
2. 主要成就（3-5条）
3. 性格特点标签（3-5个词）
4. 著名名言（1-2句，注明出处）
5. 适合自媒体创作的反差点或故事核（1-2条）

格式要简洁，每项不超过2行。"""

    response = get_llm().invoke(prompt)
    return response.content