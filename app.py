import os
import streamlit as st
from agent import research_person, StreamlitCallback

st.set_page_config(
    page_title="历史人物研究 Agent",
    page_icon="🏛️",
    layout="wide"
)

# ── 侧边栏 ────────────────────────────────────────
with st.sidebar:
    st.title("🏛️ 历史人物研究")
    st.caption("由 AI Agent 自动搜集整理")
    st.markdown("---")

    presets = ["诸葛亮", "武则天", "苏轼", "拿破仑", "达芬奇", "自定义"]
    selected = st.selectbox("历史人物", presets)

    if selected == "自定义":
        person_name = st.text_input("输入人物姓名", placeholder="如：岳飞、曹操...")
    else:
        person_name = selected

    st.markdown("---")
    research_btn = st.button(
        "🔍 开始研究",
        use_container_width=True,
        type="primary",
        disabled=not person_name
    )

    st.markdown("---")
    output_dir = "./output"
    if os.path.exists(output_dir):
        files = [f for f in os.listdir(output_dir) if f.endswith(".md")]
        if files:
            st.markdown("**已有档案**")
            for f in sorted(files):
                st.caption(f"📄 {f}")

# ── 主区域 ────────────────────────────────────────
st.title("🏛️ 历史人物研究 Agent")

if "result" not in st.session_state:
    st.session_state.result = None

if st.session_state.result is None:
    st.info("👈 在左侧选择或输入历史人物，点击「开始研究」")
    st.markdown("""
**这个 Agent 会自动完成：**
1. 🔍 搜索该历史人物的相关资料
2. 📝 提取关键结构化信息
3. 📋 生成完整的人物档案
4. 💾 保存为 Markdown 文件
""")

# ── 执行研究（修复版）────────────────────────────
if research_btn and person_name:
    st.session_state.result = None

    with st.status(f"正在研究 {person_name}...", expanded=True) as status:
        # 在 status 内创建独立 container，专门放步骤条目
        # StreamlitCallback 往这里写，不依赖 st.status 的内部渲染时序
        steps_live = st.container()
        cb = StreamlitCallback(steps_live)

        result = research_person(person_name, callbacks=[cb])

        if result["success"]:
            status.update(
                label=f"✅ {person_name} 档案研究完成！",
                state="complete"
            )
            st.session_state.result = result
        else:
            status.update(label="❌ 研究失败", state="error")
            st.error(f"错误：{result.get('error', '未知错误')}")
    # ↑ status 块在这里自然结束，所有步骤已完整渲染
    # 不在这里调用 st.rerun()，避免截断最后一步

# ── 展示结果 ──────────────────────────────────────
if st.session_state.result and st.session_state.result.get("success"):
    result = st.session_state.result
    profile = result.get("profile", "")

    col_main, col_side = st.columns([2, 1])

    with col_main:
        st.markdown("### 📋 人物档案")
        if profile:
            st.markdown(profile)
        else:
            st.info("档案内容将显示在这里")

    with col_side:
        st.markdown("### 🔍 执行过程")
        steps = result.get("steps", [])
        tool_names_cn = {
            "search_person":    "搜索资料",
            "extract_key_info": "提取关键信息",
            "generate_profile": "生成档案",
            "save_to_file":     "保存文件",
        }
        for i, (action, observation) in enumerate(steps, 1):
            name_cn = tool_names_cn.get(action.tool, action.tool)
            with st.expander(f"步骤 {i}：{name_cn}"):
                st.caption("**调用参数：**")
                st.code(str(action.tool_input)[:300], language=None)
                st.caption("**返回结果：**")
                st.caption(str(observation)[:300] + ("..." if len(str(observation)) > 300 else ""))

        st.markdown("---")
        if profile:
            st.download_button(
                "📥 下载档案",
                data=profile,
                file_name=f"{person_name}.md",
                mime="text/markdown",
                use_container_width=True
            )