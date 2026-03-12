"""
智能学习伴侣系统 - 主入口
基于RAG的个性化学习助手
"""

import streamlit as st
from html import escape
from pathlib import Path
import sys
from datetime import datetime

# 添加项目根目录到路径
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

from backend.config import settings
from backend.database.crud import DatabaseManager
from backend.auth.auth_service import AuthService
from app.auth_cookie import (
    ensure_auth_state_defaults,
    restore_user_from_cookie,
    save_login_cookie,
    clear_login_cookie,
)
from app.ui_theme import apply_minimal_theme, render_page_header, render_hero

# 页面配置
st.set_page_config(
    page_title="智能学习伴侣",
    page_icon=":material/school:",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_session_state():
    """初始化会话状态"""
    ensure_auth_state_defaults()
    if "db_manager" not in st.session_state:
        settings.ensure_directories()
        st.session_state.db_manager = DatabaseManager(str(settings.database_path))
    if "auth_service" not in st.session_state:
        st.session_state.auth_service = AuthService(st.session_state.db_manager)
    if "current_conversation" not in st.session_state:
        st.session_state.current_conversation = None
    if "messages" not in st.session_state:
        st.session_state.messages = []

    return restore_user_from_cookie(st.session_state.db_manager)


def login_page():
    """登录/注册页面"""
    render_page_header(
        "智能学习伴侣",
        "把学习资料整理成可提问、可练习、可复盘的空间。",
    )
    render_hero(
        "更贴近教学场景的极简界面",
        "保留原有业务流程，只收敛视觉噪音，让重点回到学习任务本身。",
    )

    col_form, col_guide = st.columns([1.15, 0.85])

    with col_form:
        tab1, tab2 = st.tabs(["登录", "注册"])

        with tab1:
            with st.form("login_form"):
                username = st.text_input("用户名", key="login_username")
                password = st.text_input("密码", type="password", key="login_password")
                submitted = st.form_submit_button("登录", use_container_width=True, type="primary")

                if submitted:
                    if username and password:
                        success, message, user = st.session_state.auth_service.login(username, password)
                        if success:
                            st.session_state.cookie_login_disabled = False
                            st.session_state.user = {
                                "id": user.id,
                                "username": user.username,
                                "display_name": user.display_name
                            }
                            save_login_cookie(user.id)
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                    else:
                        st.warning("请输入用户名和密码")

        with tab2:
            with st.form("register_form"):
                new_username = st.text_input("用户名", key="reg_username")
                new_password = st.text_input("密码", type="password", key="reg_password")
                confirm_password = st.text_input("确认密码", type="password", key="reg_confirm")
                display_name = st.text_input("显示名称（可选）", key="reg_display")
                submitted = st.form_submit_button("注册", use_container_width=True, type="primary")

                if submitted:
                    if new_password != confirm_password:
                        st.error("两次输入的密码不一致")
                    elif new_username and new_password:
                        success, message, user = st.session_state.auth_service.register(
                            new_username, new_password, display_name
                        )
                        if success:
                            st.success(message + "，请登录")
                        else:
                            st.error(message)
                    else:
                        st.warning("请填写用户名和密码")

    with col_guide:
        st.markdown(
            """
            <section class="proto-panel">
                <h3>使用流程</h3>
                <div class="proto-note accent">1. 上传课程资料，建立个人知识库。</div>
                <div class="proto-note">2. 用智能问答理解概念，用测验练习查漏补缺。</div>
                <div class="proto-note">3. 根据学习记录持续复习薄弱知识点。</div>
            </section>
            """,
            unsafe_allow_html=True,
        )


def get_dashboard_data(user_id: str) -> dict:
    """获取仪表盘所需的所有数据"""
    db = st.session_state.db_manager
    
    # 文档数
    docs = db.get_user_documents(user_id)
    docs_count = len(docs)
    
    # 对话数
    convs = db.get_user_conversations(user_id, active_only=False)
    conv_count = len(convs)
    
    # 测验统计
    quiz_stats = db.get_quiz_statistics(user_id)
    total_quiz = quiz_stats.get("total_answered", 0)
    correct_count = quiz_stats.get("correct_count", 0)
    
    # 错题数（待复习）
    wrong_questions = []
    if hasattr(db, 'get_recent_wrong_questions'):
        wrong_questions = db.get_recent_wrong_questions(user_id, limit=10)
    wrong_count = len(wrong_questions)
    
    # 知识点统计
    knowledge_states = db.get_user_knowledge_states(user_id)
    mastered_count = sum(1 for ks in knowledge_states if ks.mastery_rate >= 0.8)
    total_kp = len(knowledge_states)
    
    # 薄弱知识点
    weak_points = db.get_user_weak_points(user_id)
    top_weak = weak_points[0].knowledge_point if weak_points else None
    
    # 最近活动（从多个来源汇总）
    activities = []
    
    # 最近上传的文档
    for doc in docs[:3]:
        upload_time = doc.upload_time
        if upload_time:
            activities.append({
                "time": upload_time,
                "content": f"上传了文档 {doc.filename}",
                "type": "document"
            })
    
    # 最近的对话（convs 按 updated_at 倒序；展示也用 updated_at，更符合“最近互动”）
    for conv in convs[:3]:
        conv_time = getattr(conv, "updated_at", None) or getattr(conv, "created_at", None)
        if conv_time:
            is_socratic = getattr(conv, "mode", "") == "socratic"
            activities.append({
                "time": conv_time,
                "content": "进行了一次苏格拉底对话" if is_socratic else "进行了一次问答对话",
                "type": "conversation"
            })
    
    # 最近的错题
    for wq in wrong_questions[:3]:
        wq_time = getattr(wq, "answered_at", None) or getattr(wq, "created_at", None)
        if wq_time:
            # 获取知识点
            kps = wq.knowledge_points or []
            kp_text = kps[0] if kps else "未知知识点"
            activities.append({
                "time": wq_time,
                "content": f"在 {kp_text} 相关题目中答错",
                "type": "wrong"
            })
    
    # 按时间排序，取最近5条
    activities.sort(key=lambda x: x["time"] if x["time"] else datetime.min, reverse=True)
    activities = activities[:5]
    
    # 格式化时间显示
    # 数据库时间使用 UTC（models 默认 datetime.utcnow），这里也用 UTC，避免出现“刚发生却显示几小时前”
    now = datetime.utcnow()
    for act in activities:
        t = act["time"]
        if t:
            delta = now - t
            if delta.days == 0:
                if delta.seconds < 3600:
                    act["time_str"] = f"{delta.seconds // 60} 分钟前"
                else:
                    act["time_str"] = f"{delta.seconds // 3600} 小时前"
            elif delta.days == 1:
                act["time_str"] = "昨天"
            elif delta.days < 7:
                act["time_str"] = f"{delta.days} 天前"
            else:
                act["time_str"] = t.strftime("%m-%d")
        else:
            act["time_str"] = ""
    
    return {
        "docs_count": docs_count,
        "completed_docs_count": len([d for d in docs if d.process_status == "completed"]),
        "conv_count": conv_count,
        "total_quiz": total_quiz,
        "correct_count": correct_count,
        "quiz_accuracy": (correct_count / total_quiz * 100.0) if total_quiz > 0 else 0.0,
        "wrong_count": wrong_count,
        "mastered_count": mastered_count,
        "total_kp": total_kp,
        "top_weak": top_weak,
        "activities": activities,
    }


def sidebar():
    """侧边栏"""
    with st.sidebar:
        st.markdown(
            f"### {st.session_state.user['display_name']}",
        )
        st.caption("学习空间已就绪。")
        
        st.markdown("---")
        
        if st.button("退出登录", use_container_width=True):
            st.session_state.cookie_login_disabled = True
            clear_login_cookie()
            st.session_state.user = None
            st.session_state.messages = []
            st.session_state.current_conversation = None
            st.rerun()


def dashboard_page():
    """仪表盘主页面"""
    sidebar()
    
    user_id = st.session_state.user["id"]
    display_name = st.session_state.user["display_name"]
    
    hour = datetime.now().hour
    if 5 <= hour < 12:
        greeting = "早上好"
    elif 12 <= hour < 18:
        greeting = "下午好"
    else:
        greeting = "晚上好"
    
    data = get_dashboard_data(user_id)
    render_page_header(
        f"{greeting}，{display_name}",
        "这是你的学习概览与建议，优先处理待复习内容会更高效。",
    )

    if data["wrong_count"] > 0 and data["top_weak"]:
        hero_text = f"检测到你在「{data['top_weak']}」相关题目中有待复习内容，建议优先做专项训练。"
    elif data["docs_count"] == 0:
        hero_text = "你还没有上传学习资料，先补齐文档后，问答、测验和图谱才能联动发挥作用。"
    else:
        hero_text = "当前学习状态稳定，可以继续做综合练习，并用问答功能梳理关键概念。"

    render_hero("今日建议", hero_text)

    cards = [
        (
            "知识库文档数",
            str(data["docs_count"]),
            f"已处理完成 {data['completed_docs_count']} 份",
        ),
        (
            "已掌握知识点",
            str(data["mastered_count"]),
            f"共 {data['total_kp']} 个知识点",
        ),
        (
            "累计答题数",
            str(data["total_quiz"]),
            f"正确率 {data['quiz_accuracy']:.0f}%",
        ),
        (
            "待复习错题数",
            str(data["wrong_count"]),
            "建议优先专项练习" if data["wrong_count"] > 0 else "当前无待复习错题",
        ),
    ]

    metric_cols = st.columns(4)
    for col, (label, value, foot) in zip(metric_cols, cards):
        with col:
            st.markdown(
                f"""
                <article class="proto-metric-card">
                    <div class="proto-metric-label">{escape(label)}</div>
                    <div class="proto-metric-value">{escape(value)}</div>
                    <div class="proto-metric-foot">{escape(foot)}</div>
                </article>
                """,
                unsafe_allow_html=True,
            )

    st.subheader("最近足迹")
    if data["activities"]:
        for item in data["activities"]:
            st.markdown(
                f"""
                <div class="timeline-item">
                    <div class="timeline-left">
                        <div class="timeline-content">{escape(item['content'])}</div>
                    </div>
                    <span class="timeline-time">{escape(item['time_str'])}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("暂无学习记录，开始你的第一步吧。")
        if st.button("上传第一份文档", use_container_width=True):
            st.switch_page("pages/2_文档管理.py")


def main():
    """主函数"""
    apply_minimal_theme()
    restore_status = init_session_state()

    # CookieManager 首次挂载时，先等待组件完成 cookie 读取并自动 rerun。
    if restore_status == "pending":
        st.info("正在恢复登录状态...")
        st.stop()
    
    if st.session_state.user is None:
        login_page()
    else:
        dashboard_page()


if __name__ == "__main__":
    main()
