import os
from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.callbacks.base import BaseCallbackHandler  # ← 正确导入路径

from tools.search import search_person
from tools.summarize import extract_key_info
from tools.file_writer import save_to_file
from tools.profile import generate_profile

# ── LLM ─────────────────────────────────────────
llm = ChatOpenAI(
    model="deepseek-ai/DeepSeek-V3",
    openai_api_key=os.environ.get("SILICONFLOW_API_KEY"),
    openai_api_base="https://api.siliconflow.cn/v1",
    temperature=0
)

# ── 工具列表 ──────────────────────────────────────
tools = [search_person, extract_key_info, generate_profile, save_to_file]

# ── Agent Prompt ──────────────────────────────────
AGENT_PROMPT = """你是一个专业的历史人物研究助手，能够自动搜集整理历史人物档案。

你有以下工具可以使用：
{tools}

工作流程（请按此顺序执行）：
1. 使用 search_person 搜索该历史人物的资料
2. 使用 extract_key_info 从搜索结果中提取关键结构化信息
3. 使用 generate_profile 根据关键信息生成完整的人物档案
4. 使用 save_to_file 将档案保存为 Markdown 文件（文件名格式：人物名.md）
5. 告知用户任务完成，并说明档案保存的位置

执行格式：
Question: 需要研究的历史人物
Thought: 分析当前步骤，决定下一步操作
Action: 工具名称
Action Input: 工具参数
Observation: 工具返回结果
（重复 Thought/Action/Action Input/Observation 直到完成）
Thought: 所有步骤完成
Final Answer: 任务完成说明

可用工具名称：[{tool_names}]

注意：
- 每个工具只调用一次即可，不要重复调用同一工具
- save_to_file 的 filename 参数使用"人物名.md"格式

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(AGENT_PROMPT)

# ── 组装 Agent ────────────────────────────────────
agent = create_react_agent(llm, tools, prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=10,
    handle_parsing_errors=True,
    return_intermediate_steps=True  # 必须开启，才能拿到执行步骤
)

# ── StreamlitCallback ─────────────────────────────
class StreamlitCallback(BaseCallbackHandler):
    def __init__(self, steps_container):
        self.container = steps_container
        self.tool_icons = {
            "search_person":    "🔍 搜索资料",
            "extract_key_info": "📝 提取关键信息",
            "generate_profile": "📋 生成档案",
            "save_to_file":     "💾 保存文件",
        }
        # 用栈代替单变量，支持嵌套调用
        self._stack = []  # 每个元素: {"placeholder": ..., "label": ..., "is_internal": bool}

    def on_tool_start(self, serialized, input_str, **kwargs):
        tool_name = serialized.get("name", "")
        
        # 判断是否是我们定义的顶层工具
        is_our_tool = tool_name in self.tool_icons
        label = self.tool_icons.get(tool_name, f"🔧 {tool_name}")
        
        if is_our_tool:
            # 顶层工具：创建占位符，显示进行中
            placeholder = self.container.empty()
            placeholder.markdown(f"⏳ {label}...")
            self._stack.append({
                "placeholder": placeholder,
                "label": label,
                "is_internal": False
            })
        else:
            # 内部工具（如 tavily_search_results_json）：压栈但不创建界面元素
            self._stack.append({
                "placeholder": None,
                "label": label,
                "is_internal": True
            })

    def on_tool_end(self, output, **kwargs):
        if not self._stack:
            return
        current = self._stack.pop()
        
        if not current["is_internal"] and current["placeholder"]:
            # 顶层工具完成：更新占位符
            current["placeholder"].markdown(f"✅ {current['label']}")

    def on_tool_error(self, error, **kwargs):
        if not self._stack:
            return
        current = self._stack.pop()
        
        if not current["is_internal"] and current["placeholder"]:
            current["placeholder"].markdown(f"❌ {current['label']} 出错")
            
# ── research_person ───────────────────────────────
def research_person(person_name: str, callbacks=None) -> dict:
    """
    研究一个历史人物，返回结果字典。
    callbacks: 传入 StreamlitCallback 实例列表，可选。
    """
    try:
        result = agent_executor.invoke(
            {"input": f"请帮我研究历史人物：{person_name}，整理成完整的人物档案并保存。"},
            {"callbacks": callbacks}  # 把 callback 传给 executor
        )
        profile_content = ""
        for action, observation in result.get("intermediate_steps", []):
            if action.tool == "generate_profile":
                is_error = (
                    not isinstance(observation, str)
                    or observation.startswith("错误")
                    or observation.startswith("Error")
                    or observation.startswith("Exception")
                )
                if not is_error:
                    profile_content = observation
                    break
        return {
            "success": True,
            "output": result["output"],
            "steps": result.get("intermediate_steps", []),
            "profile": profile_content
        }
    except Exception as e:
        return {"success": False, "error": str(e), "steps": [], "profile": ""}


if __name__ == "__main__":
    import sys
    person = sys.argv[1] if len(sys.argv) > 1 else "诸葛亮"
    print(f"\n开始研究：{person}\n{'='*50}")
    result = research_person(person)
    if result["success"]:
        print(f"\n✅ 完成！")
        print(f"\n档案预览：\n{result['profile'][:500]}...")
    else:
        print(f"\n❌ 出错：{result['error']}")