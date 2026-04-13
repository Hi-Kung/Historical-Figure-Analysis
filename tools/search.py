import os
from langchain.tools import tool
from langchain_community.tools import TavilySearchResults

# 去 tavily.com 注册，免费额度 1000 次/月
_tavily = TavilySearchResults(max_results=3)

@tool
def search_person(name: str) -> str:
    """搜索历史人物的相关资料。输入人物姓名，返回搜索结果文本。"""
    query = f"{name} 历史人物生平简介"
    try:
        # 修复：使用 invoke 而不是 run
        results = _tavily.invoke(query)
        
        # results 是列表，每项有 content 和 url
        if isinstance(results, list):
            texts = [r.get("content", "") for r in results[:3]]
            return "\n\n".join(texts) if texts else f"未找到关于 {name} 的信息"
        return str(results)
    except Exception as e:
        return f"搜索失败：{e}"
