"""Visual theme and reusable CSS for the Streamlit frontend."""
import streamlit as st


def inject_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --navy-950: #061426;
            --navy-900: #0a1b31;
            --navy-850: #10243d;
            --navy-800: #142b49;
            --gold-500: #d9b65f;
            --gold-300: #f1cf79;
            --text-main: #f8fafc;
            --text-muted: #cbd5e1;
            --line: rgba(255,255,255,.18);
            --surface: rgba(8,24,44,.97);
        }
        html, body, [class*="css"] { font-family: Inter, Segoe UI, sans-serif; }
        .stApp {
            background:
              linear-gradient(120deg, rgba(5,17,33,.95), rgba(9,28,50,.91)),
              url("https://images.unsplash.com/photo-1562774053-701939374585?w=1920")
              center / cover fixed;
            color: var(--text-main);
        }

        /* Streamlit top header: remove the opaque white band. */
        [data-testid="stHeader"] {
            background: rgba(6,20,38,.96) !important;
            height: 2.75rem !important;
        }
        [data-testid="stHeader"] *,
        [data-testid="stToolbar"],
        [data-testid="stDecoration"] {
            color: #f8fafc !important;
        }
        [data-testid="stToolbar"] {
            background: transparent !important;
        }
        [data-testid="stStatusWidget"] { color: #f8fafc !important; }

        /* Keep the app content close to the top header. */
        .stAppViewBlockContainer,
        .main .block-container {
            max-width: 1380px !important;
            padding-top: .8rem !important;
            padding-bottom: 3rem !important;
        }

        /* Give the expanded navigation enough room for its labels. */
        section[data-testid="stSidebar"][aria-expanded="true"] {
            min-width: 285px !important;
            width: 285px !important;
        }
        section[data-testid="stSidebar"] > div {
            width: 100% !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
            padding-top: 1rem !important;
        }
        .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2,
        .stApp h3, .stApp h4, .stApp strong, .stMarkdown, .stMarkdown p,
        .stMarkdown li { color: var(--text-main); }
        section[data-testid="stSidebar"] {
            background: rgba(4,16,31,.99);
            border-right: 1px solid var(--line);
        }
        section[data-testid="stSidebar"] * { color: #f8fafc !important; }

        /* Sidebar toggle remains visible and accessible. */
        [data-testid="collapsedControl"] {
            background: #0a1b31 !important;
            color: #f1cf79 !important;
            border: 1px solid rgba(255,255,255,.25) !important;
            border-radius: 0 9px 9px 0 !important;
            top: 4.2rem !important;
        }
        [data-testid="collapsedControl"] svg {
            fill: #f1cf79 !important;
            color: #f1cf79 !important;
        }
        .brand-mark {
            display:flex; align-items:center; gap:12px; padding:8px 4px 14px;
        }
        .brand-icon {
            display:flex; align-items:center; justify-content:center;
            width:48px; height:48px; border-radius:14px;
            background:linear-gradient(135deg,#f1cf79,#bd963c);
            color:#10243d; font-size:25px; font-weight:900;
        }
        .brand-title { color:#f1cf79; font-weight:850; font-size:19px; line-height:1.2; }
        .brand-subtitle { color:#cbd5e1; font-size:11px; margin-top:4px; }
        .hero {
            text-align:center; padding:24px 16px 18px; margin-bottom:12px;
        }
        .hero-icon { font-size:48px; line-height:1.1; }
        .hero h1 {
            color:var(--gold-300) !important; font-size:clamp(25px,4vw,42px);
            font-weight:900; letter-spacing:.7px; margin:12px 0 8px;
        }
        .hero p { color:#e2e8f0 !important; font-size:15px; line-height:1.7; }
        .eyebrow {
            color:var(--gold-300); text-transform:uppercase; font-size:11px;
            letter-spacing:1.5px; font-weight:800;
        }
        .section-intro {
            background:var(--surface); border:1px solid var(--line);
            border-radius:15px; padding:17px 19px; margin:8px 0 18px;
        }
        .section-intro-title { color:var(--gold-300); font-size:18px; font-weight:800; }
        .section-intro-copy { color:#e2e8f0; font-size:13px; margin-top:5px; line-height:1.6; }
        .metric-card, .feature-card, .panel-card {
            background:var(--surface); border:1px solid var(--line);
            border-radius:15px; padding:17px; min-height:110px;
        }
        .metric-label { color:#cbd5e1; font-size:12px; }
        .metric-value { color:#f1cf79; font-size:27px; font-weight:850; margin-top:7px; }
        .metric-note { color:#cbd5e1; font-size:11px; margin-top:4px; }
        .feature-card { min-height:140px; }
        .feature-icon { font-size:25px; }
        .feature-title { color:#f1cf79; font-size:16px; font-weight:800; margin:7px 0; }
        .feature-copy { color:#e2e8f0; font-size:12px; line-height:1.55; }
        .status-pill {
            display:inline-block; padding:5px 10px; border-radius:999px;
            font-size:11px; font-weight:800; border:1px solid var(--line);
        }
        .status-good { background:rgba(22,101,52,.25); color:#bbf7d0; }
        .status-bad { background:rgba(153,27,27,.25); color:#fecaca; }
        .status-warn { background:rgba(161,98,7,.25); color:#fde68a; }
        [data-testid="stChatMessage"] {
            background:rgba(8,24,44,.98) !important;
            border:1px solid rgba(255,255,255,.2);
            border-radius:16px; padding:16px; margin-bottom:12px;
        }
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] em,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h1,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h2,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h3 {
            color:#f8fafc !important;
        }
        [data-testid="stChatMessage"] a { color:#f1cf79 !important; }
        [data-testid="stExpander"] {
            background:#0a1b31 !important; border:1px solid var(--line) !important;
            border-radius:12px !important; overflow:hidden;
        }
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] details summary {
            background:#0a1b31 !important; color:#fff !important;
        }
        [data-testid="stExpander"] details summary,
        [data-testid="stExpander"] details summary * {
            color:#fff !important; -webkit-text-fill-color:#fff !important;
            font-weight:700 !important;
        }
        [data-testid="stExpander"] [data-testid="stMarkdownContainer"],
        [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
            color:#e8eef7 !important;
        }
        [data-testid="stChatInput"] {
            background:#fff !important; border:1px solid #d7dee8;
            border-radius:14px;
        }
        [data-testid="stChatInput"] textarea {
            color:#142b4a !important; background:#fff !important;
            -webkit-text-fill-color:#142b4a !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color:#64748b !important; -webkit-text-fill-color:#64748b !important;
        }
        .stButton button {
            background:#d9b65f !important; color:#142b4a !important;
            border:0 !important; border-radius:10px !important;
            font-weight:750 !important; min-height:40px;
            transition:all .15s ease-in-out;
        }
        .stButton button p { color:#142b4a !important; }
        .stButton button:hover { background:#f1cf79 !important; transform:translateY(-1px); }
        .stDownloadButton button {
            background:#183451 !important; color:#fff !important;
            border:1px solid var(--line) !important; border-radius:10px;
        }
        .stDownloadButton button p { color:#fff !important; }
        div[data-testid="stTextInput"] input,
        div[data-testid="stSelectbox"] div,
        div[data-testid="stTextArea"] textarea {
            border-radius:9px;
        }
        .prompt-hint { color:#cbd5e1; font-size:12px; margin:2px 0 10px; }
        .source-note {
            background:rgba(30,64,100,.35); border-left:3px solid #d9b65f;
            border-radius:7px; padding:9px 12px; color:#dbeafe;
            font-size:11px; line-height:1.5;
        }
        .footer {
            text-align:center; color:#cbd5e1 !important; font-size:11px;
            line-height:1.8; padding:26px 10px 8px;
        }
        .footer strong { color:#f1cf79 !important; }
        hr { border-color:rgba(255,255,255,.2); }
        [data-testid="stMetric"] {
            background:rgba(8,24,44,.97); padding:12px 14px;
            border:1px solid var(--line); border-radius:12px;
        }
        [data-testid="stMetricLabel"] p { color:#cbd5e1 !important; }
        [data-testid="stMetricValue"] { color:#f1cf79 !important; }
        @media (max-width: 700px) {
            .block-container { padding-left:1rem; padding-right:1rem; }
            .hero { padding-top:12px; }
            .hero-icon { font-size:38px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
