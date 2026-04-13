import json
import os
from langchain.tools import tool

OUTPUT_DIR = "./output"

@tool
def save_to_file(input_str: str) -> str:
    """保存 Markdown 文件。输入应为 JSON 字符串，包含 filename 和 content 字段。"""
    try:
        data = json.loads(input_str)
        filename = data.get("filename", "")
        content = data.get("content", "")
    except json.JSONDecodeError:
        return f"错误：save_to_file 需要接收 JSON 对象，包含 'filename' 和 'content'，但收到: {input_str}"
    
    if not filename or not content:
        return f"错误：JSON 必须包含 'filename' 和 'content' 字段。收到: {data}"

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    safe_name = filename.replace("/", "_").replace("\\", "_")
    if not safe_name.endswith(".md"):
        safe_name += ".md"
    filepath = os.path.join(OUTPUT_DIR, safe_name)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return f"文件已保存：{filepath}（{len(content)} 字符）"