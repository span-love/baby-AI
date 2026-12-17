import hmac
import os
import streamlit as st
from bailian_client import ask_workflow, BailianError

st.set_page_config(page_title="BabyCare AI | 智能育儿助手", page_icon="🌱", layout="centered")

def setting(name):
    value = os.environ.get(name)
    if value:
        return value
    try:
        return str(st.secrets.get(name, ""))
    except (FileNotFoundError, KeyError):
        return ""

APP_ID = setting("APP_ID")
API_KEY = setting("DASHSCOPE_API_KEY")
ACCESS_CODE = setting("DEMO_ACCESS_CODE")
MAX_CALLS = 20

for key, default in (("messages", []), ("session_id", None), ("calls", 0), ("authorized", False), ("pending", None)):
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown("### 🌱 BabyCare AI")
st.title("陪伴宝宝，科学成长")
st.caption("母婴育儿知识助手 · 工作流与知识库增强问答")

with st.sidebar:
    st.header("BabyCare AI")
    st.caption("智能育儿 · 面试演示版")
    st.markdown("**支持场景**\n\n- 科学喂养\n- 医疗风险识别与知识参考\n- 教育启蒙\n- 其他日常育儿问题")
    st.divider()
    st.caption("请使用虚构案例，避免输入儿童姓名、身份证号、病历等敏感信息。")
    st.caption("内容仅提供一般知识参考，不替代医疗诊断或治疗。紧急情况请联系当地急救服务。")

if not all((APP_ID, API_KEY, ACCESS_CODE)):
    st.info("应用尚未连接百炼。请管理员在部署平台 Secrets 中设置 APP_ID、DASHSCOPE_API_KEY 和 DEMO_ACCESS_CODE。")
    st.stop()

if not st.session_state.authorized:
    st.write("请输入项目演示访问码，开始体验智能育儿助手。")
    with st.form("access"):
        code = st.text_input("演示访问码", type="password")
        submitted = st.form_submit_button("进入体验", type="primary")
    if submitted:
        if hmac.compare_digest(code.encode(), ACCESS_CODE.encode()):
            st.session_state.authorized = True
            st.rerun()
        else:
            st.error("访问码不正确。")
    st.stop()

with st.sidebar:
    if st.button("＋ 新建对话", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.session_state.pending = None
        st.rerun()
    st.caption(f"本浏览器会话已调用 {st.session_state.calls}/{MAX_CALLS} 次")
    if st.button("退出演示", use_container_width=True):
        st.session_state.authorized = False
        st.session_state.messages = []
        st.session_state.session_id = None
        st.session_state.pending = None
        st.rerun()

st.info("AI 回答仅供一般育儿知识参考。请勿上传真实儿童个人信息或病历。")
limit_reached = st.session_state.calls >= MAX_CALLS
if not st.session_state.messages:
    st.subheader("今天想了解什么？")
    prompts = [
        ("🍼 科学喂养", "如何记录宝宝的日常喂养情况？"),
        ("🧸 教育启蒙", "有什么适合宝宝的亲子互动活动？"),
        ("🌙 日常护理", "怎样记录宝宝的日常睡眠习惯？"),
        ("🛡️ 安全育儿", "选择婴儿玩具时有哪些安全考虑？"),
    ]
    cols = st.columns(2)
    for i, (label, prompt) in enumerate(prompts):
        if cols[i % 2].button(label, key=f"sample_{i}", use_container_width=True, disabled=limit_reached):
            st.session_state.pending = prompt

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("error"):
            st.warning(message["content"])
        else:
            st.markdown(message["content"])

if limit_reached:
    st.warning("本演示会话已达到调用次数上限。")
question = st.chat_input("请输入育儿问题", max_chars=1000, disabled=limit_reached)
pending = st.session_state.pop("pending", None)
if not limit_reached and (question or pending):
    question = (question or pending).strip()
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        st.session_state.calls += 1
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("正在调用百炼工作流……"):
                try:
                    answer, sid = ask_workflow(APP_ID, API_KEY, question, st.session_state.session_id)
                except BailianError as exc:
                    st.session_state.messages.append({"role": "assistant", "content": str(exc), "error": True})
                else:
                    st.session_state.session_id = sid
                    st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()
