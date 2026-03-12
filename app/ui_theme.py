"""
Streamlit 页面公共主题（极简原型风）。
"""

from html import escape

import streamlit as st


def apply_minimal_theme() -> None:
    """注入全站统一的极简风主题样式。"""
    st.markdown(
        """
        <style>
        :root {
            --bg: #f7f7f5;
            --panel: #ffffff;
            --soft: #fbfbfa;
            --text: #202124;
            --muted: #6b7280;
            --line: #e5e7eb;
            --accent: #2f5d50;
            --accent-soft: #edf4f1;
            --warn: #8b5e34;
            --warn-soft: #faf4ec;
            --danger: #9b4d4d;
            --danger-soft: #fbf1f1;
            --radius: 16px;
            --shadow: 0 10px 30px rgba(17, 24, 39, 0.05);
        }

        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }
        header[data-testid="stHeader"] { display: none; }
        div[data-testid="stToolbar"] { display: none; }

        html, body, [data-testid="stAppViewContainer"] {
            background: var(--bg);
            color: var(--text);
        }

        [data-testid="stAppViewContainer"] > .main {
            background: var(--bg);
        }

        [data-testid="stSidebar"] {
            background: #fcfcfb;
            border-right: 1px solid var(--line);
        }

        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 1.6rem;
            max-width: 1280px;
        }

        h1, h2, h3, h4, h5 {
            color: var(--text);
            letter-spacing: -0.01em;
        }

        p, li, .stCaption {
            color: var(--muted);
        }

        hr {
            border: none;
            border-top: 1px solid var(--line);
        }

        div[data-testid="stMetric"] {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 14px 16px;
        }

        div[data-testid="stMetric"] label {
            color: var(--muted) !important;
        }

        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: var(--text) !important;
            letter-spacing: -0.02em;
        }

        .stButton > button,
        .stForm button {
            border-radius: 999px;
            border: 1px solid var(--line);
            background: #ffffff;
            color: var(--text);
            transition: all 0.18s ease;
        }

        .stButton > button:hover,
        .stForm button:hover {
            border-color: #d7dbdf;
            background: #f8faf9;
            color: var(--accent);
        }

        .stButton > button p,
        .stButton > button span,
        .stForm button p,
        .stForm button span {
            color: inherit !important;
        }

        .stButton > button[kind="primary"],
        .stForm button[kind="primary"] {
            background: #e8f1ee;
            border-color: #cfe0d9;
            color: var(--accent);
        }

        .stButton > button[kind="primary"]:hover,
        .stForm button[kind="primary"]:hover {
            background: #dcebe5;
            border-color: #bfd6cd;
            color: #234c41;
        }

        .stButton > button:disabled,
        .stForm button:disabled {
            background: #f2f4f6 !important;
            border-color: #e3e7eb !important;
            color: #9aa3ad !important;
            cursor: not-allowed;
            opacity: 1;
        }

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        div[data-baseweb="select"] > div,
        div[data-baseweb="base-input"] > div {
            border-radius: 12px !important;
            border-color: var(--line) !important;
            background: #ffffff !important;
            color: var(--text) !important;
        }

        div[data-baseweb="tag"] {
            border-radius: 999px !important;
            border: 1px solid #d6e2dd !important;
            background: #eef3f1 !important;
            color: var(--accent) !important;
        }

        [data-testid="stTabs"] button {
            border-radius: 999px;
            border: 1px solid var(--line);
            background: #ffffff;
            color: var(--text);
            padding: 8px 14px;
        }

        [data-testid="stTabs"] button[aria-selected="true"] {
            background: #eef3f1;
            border-color: #d6e2dd;
            color: var(--accent);
        }

        [data-testid="stExpander"] details {
            border: 1px solid var(--line);
            border-radius: 14px;
            background: var(--panel);
        }

        [data-testid="stAlert"] {
            border-radius: 14px;
            border: 1px solid var(--line);
        }

        [data-testid="stChatMessage"] {
            border: 1px solid var(--line);
            border-radius: 14px;
            background: var(--panel);
            box-shadow: var(--shadow);
            padding: 0.15rem 0.2rem;
        }

        [data-testid="stChatMessage"] [data-testid^="stChatMessageAvatar"] {
            display: none !important;
        }

        [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
            margin-left: 0 !important;
        }

        .proto-page-header {
            margin-bottom: 1rem;
        }

        .proto-page-header h1 {
            margin: 0 0 0.35rem 0;
            font-size: 2rem;
            letter-spacing: -0.02em;
        }

        .proto-page-header p {
            margin: 0;
            line-height: 1.75;
        }

        .proto-hero {
            background: linear-gradient(180deg, #ffffff, #fbfbfa);
            border: 1px solid var(--line);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
        }

        .proto-hero h2 {
            margin: 0 0 0.4rem 0;
            font-size: 1.65rem;
            letter-spacing: -0.02em;
        }

        .proto-hero p {
            margin: 0;
            line-height: 1.75;
        }

        .proto-panel {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 1rem 1.1rem;
            margin-bottom: 0.9rem;
        }

        .proto-panel h3,
        .proto-panel h4 {
            margin: 0 0 0.55rem 0;
            letter-spacing: -0.01em;
        }

        .proto-note {
            padding: 0.75rem 0.9rem;
            border-radius: 12px;
            border: 1px solid var(--line);
            background: var(--soft);
            color: var(--text);
            line-height: 1.6;
            margin-bottom: 0.55rem;
            font-size: 0.95rem;
        }

        .proto-note.accent {
            border-color: #d8e6e0;
            background: var(--accent-soft);
            color: var(--accent);
        }

        .proto-note.warn {
            border-color: #efdfc9;
            background: var(--warn-soft);
            color: var(--warn);
        }

        .proto-note.danger {
            border-color: #efd7d7;
            background: var(--danger-soft);
            color: var(--danger);
        }

        .proto-metric-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin: 0.15rem 0 1.1rem;
        }

        .proto-metric-card {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 0.85rem 1rem;
        }

        .proto-metric-label {
            color: var(--muted);
            font-size: 0.82rem;
            margin-bottom: 0.35rem;
        }

        .proto-metric-value {
            color: var(--text);
            font-size: 2rem;
            line-height: 1.08;
            font-weight: 600;
            letter-spacing: -0.02em;
            margin-bottom: 0.35rem;
        }

        .proto-metric-foot {
            color: var(--muted);
            font-size: 0.82rem;
        }

        .timeline-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.8rem;
            padding: 0.75rem 0.9rem;
            border: 1px solid var(--line);
            border-radius: 12px;
            background: var(--soft);
            margin-bottom: 0.5rem;
        }

        .timeline-left {
            display: flex;
            align-items: center;
            gap: 0.55rem;
            min-width: 0;
        }

        .timeline-content {
            color: var(--text);
            line-height: 1.45;
        }

        .timeline-time {
            color: var(--muted);
            font-size: 0.8rem;
            white-space: nowrap;
        }

        @media (max-width: 1080px) {
            .proto-metric-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        @media (max-width: 720px) {
            .proto-metric-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, description: str) -> None:
    """渲染统一的页面头部。"""
    st.markdown(
        f"""
        <section class="proto-page-header">
            <h1>{escape(title)}</h1>
            <p>{escape(description)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, description: str) -> None:
    """渲染页面中的主视觉提示块。"""
    st.markdown(
        f"""
        <section class="proto-hero">
            <h2>{escape(title)}</h2>
            <p>{escape(description)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
