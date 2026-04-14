# 📚 历史人物研究智能体

> 基于 LangChain ReAct Agent 的历史人物自动研究工具，输入人名即可自动搜索、整理、生成完整人物档案。

🔗 **在线体验**：https://huggingface.co/spaces/Hi-Kung/Historical-Figure-Analysis

---

## ✨ 功能特性

- 📌 **多工具协作**：Agent 会自主决定先搜索、再摘要、最后写档案
- 🔍 **联网搜索**：使用Tavily搜索人物相关资料
- 💬 **实时进度展示**：实时展示Agent工具调用过程
- 📚 **结构化文档**：生成结构化markdown文档，可下载

## 🖥️ 界面截图

![](./screenshot/working.png)

![](./screenshot/finished.png)

### 整体架构

```
用户输入（人物名）
     │
     ▼
┌─────────────────────────────────┐
│         Streamlit 前端 (app.py)  │
│  - 侧边栏选择 / 自定义输入        │
│  - 实时步骤展示（StreamlitCallback）│
│  - 档案渲染 & Markdown 下载      │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│       ReAct Agent (agent.py)    │
│  LangChain AgentExecutor        │
│  + create_react_agent           │
└──┬──────────┬──────────┬────────┘
   │          │          │
   ▼          ▼          ▼
Tool 1     Tool 2     Tool 3 & 4
search_   extract_   generate_profile
person    key_info   save_to_file
```

- ### 技术栈

  | 层级       | 技术 / 框架                                   |
  | ---------- | --------------------------------------------- |
  | 前端 UI    | Streamlit                                     |
  | Agent 框架 | LangChain（`langchain-classic`）              |
  | Agent 模式 | ReAct（Reasoning + Acting）                   |
  | LLM        | DeepSeek-V3（通过 SiliconFlow API 调用）      |
  | LLM 接入   | `langchain-openai`（兼容 OpenAI 接口）        |
  | 工具链     | 自定义 Python Tools（搜索、提取、生成、存储） |
  | 输出格式   | Markdown 文件（`.md`）                        |

  ### Agent 工作流

  Agent 严格按照以下顺序自动调用 4 个工具：

  ```
  1. search_person      → 搜索历史人物相关资料
  2. extract_key_info   → 从搜索结果中提取结构化关键信息
  3. generate_profile   → 根据关键信息生成完整人物档案
  4. save_to_file       → 将档案保存为 Markdown 文件
  ```

  工具调用由 LLM 依据 ReAct Prompt 自主决策，支持失败重试（`max_iterations=10`，`handle_parsing_errors=True`）。

  ### 前端实时反馈机制

  通过 `StreamlitCallback`（继承自 `BaseCallbackHandler`）实现工具执行状态的实时展示：

  - `on_tool_start` → 显示 `⏳ 进行中...`
  - `on_tool_end` → 更新为 `✅ 完成`
  - `on_tool_error` → 更新为 `❌ 出错`

  内部子工具（如 Tavily 搜索）通过栈结构（`_stack`）与顶层工具隔离，避免 UI 噪声。

  ---

  ## 项目结构

  ```
  .
  ├── app.py              # Streamlit 前端入口
  ├── agent.py            # LangChain Agent 定义与执行逻辑
  ├── tools/
  │   ├── search.py       # search_person：搜索工具
  │   ├── summarize.py    # extract_key_info：信息提取工具
  │   ├── profile.py      # generate_profile：档案生成工具
  │   └── file_writer.py  # save_to_file：文件保存工具
  └── output/             # 生成的人物档案（.md 文件）
  ```

  ---

  ## 快速开始

  ### 环境变量

  ```bash
  export SILICONFLOW_API_KEY=your_api_key_here
  ```

  ### 安装依赖

  ```bash
  pip install streamlit langchain langchain-openai langchain-classic
  ```

  ### 运行

  ```bash
  # Web UI
  streamlit run app.py
  
  # 命令行
  python agent.py 诸葛亮
  ```

  ---

  ## 示例输出

  输入「诸葛亮」后，Agent 自动完成研究并生成 `output/诸葛亮.md`，内容包含生平、成就、历史评价等结构化档案。

