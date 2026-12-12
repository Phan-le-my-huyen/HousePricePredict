
import streamlit as st


def apply_ui_theme():

    st.markdown("""
    <style>

    /* =========================================
       1. BẢNG MÀU DÙNG CHUNG
    ========================================= */

    :root {
        --hp-primary: #168B73;
        --hp-primary-hover: #116D5B;
        --hp-primary-light: #E9F4F1;
        --hp-dark: #22363D;
        --hp-heading: #183D3D;
        --hp-text: #20383A;
        --hp-muted: #64748B;
        --hp-background: #F5F7F8;
        --hp-white: #FFFFFF;
        --hp-border: #E2E8E8;
        --hp-radius: 12px;
        --hp-shadow: 0 3px 12px rgba(24, 61, 61, 0.035);
    }


    /* =========================================
       2. GLOBAL LAYOUT
    ========================================= */

    .stApp {
        background-color: var(--hp-background);
        color: var(--hp-text);
    }

    header[data-testid="stHeader"] {
        background-color: var(--hp-background);
    }

    [data-testid="stMain"] .block-container {
        max-width: 1500px;
        padding-top: 3.5rem !important;
        padding-bottom: 2rem !important;
    }


    /* =========================================
       3. PAGE HEADINGS
    ========================================= */

    [data-testid="stMain"] .main-heading,
    [data-testid="stMain"] .page-title,
    [data-testid="stMain"] .analysis-title,
    [data-testid="stMain"] .prediction-title,
    [data-testid="stMain"] .history-title,
    [data-testid="stMain"] .management-title,
    [data-testid="stMain"] h1 {
        color: var(--hp-heading) !important;
        font-size: 30px !important;
        font-weight: 750 !important;
        line-height: 1.35;
        letter-spacing: -0.6px;
        margin-bottom: 8px !important;
    }

    [data-testid="stMain"] .sub-heading,
    [data-testid="stMain"] .page-description,
    [data-testid="stMain"] .analysis-description,
    [data-testid="stMain"] .prediction-description,
    [data-testid="stMain"] .history-description,
    [data-testid="stMain"] .management-description {
        color: var(--hp-muted) !important;
        font-size: 14px !important;
        line-height: 1.65;
        margin-bottom: 16px !important;
    }

    [data-testid="stMain"] h2 {
        color: var(--hp-heading) !important;
        font-size: 25px !important;
        font-weight: 700 !important;
        letter-spacing: -0.4px;
    }

    [data-testid="stMain"] h3 {
        color: var(--hp-heading) !important;
        font-size: 20px !important;
        font-weight: 650 !important;
    }

    [data-testid="stMain"] .section-heading {
        color: var(--hp-heading);
        font-size: 20px;
        font-weight: 700;
        margin-top: 12px;
        margin-bottom: 8px;
    }


    /* =========================================
       4. METRIC CARDS
    ========================================= */

    [data-testid="stMain"] [data-testid="stMetric"] {
        background-color: var(--hp-white) !important;
        border: 1px solid var(--hp-border) !important;
        border-radius: var(--hp-radius) !important;
        padding: 18px !important;
        min-height: 108px;
        box-shadow: var(--hp-shadow);
        transition:
            box-shadow 0.2s ease,
            border-color 0.2s ease;
    }

    [data-testid="stMain"]
    [data-testid="stMetric"]:hover {
        box-shadow: 0 5px 18px rgba(24, 61, 61, 0.08);
        border-color: #B9D9D0 !important;
    }

    [data-testid="stMain"]
    [data-testid="stMetricLabel"],

    [data-testid="stMain"]
    [data-testid="stMetricLabel"] p {
        color: var(--hp-muted) !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }

    [data-testid="stMain"]
    [data-testid="stMetricValue"] {
        color: var(--hp-heading) !important;
        font-size: 27px !important;
        font-weight: 750 !important;
        letter-spacing: -0.4px;
    }


    /* =========================================
       5. INPUT LABELS AND CAPTIONS
    ========================================= */

    [data-testid="stMain"]
    [data-testid="stWidgetLabel"] p {
        color: var(--hp-text) !important;
        font-size: 14px !important;
        font-weight: 550 !important;
    }

    [data-testid="stMain"]
    [data-testid="stCaptionContainer"] p {
        color: var(--hp-muted) !important;
        font-size: 12px;
        line-height: 1.6;
    }

    [data-testid="stMain"]
    [data-testid="stRadio"] label p,

    [data-testid="stMain"]
    [data-testid="stCheckbox"] label p {
        color: var(--hp-text) !important;
    }


    /* =========================================
       6. INPUTS AND FORMS
    ========================================= */

    [data-testid="stMain"]
    [data-testid="stForm"] {
        background-color: var(--hp-white) !important;
        border: 1px solid var(--hp-border) !important;
        border-radius: 14px !important;
        padding: 22px !important;
        box-shadow: var(--hp-shadow);
    }

    [data-testid="stMain"] [data-baseweb="input"],
    [data-testid="stMain"] [data-baseweb="textarea"],
    [data-testid="stMain"] [data-baseweb="select"] > div {
        border-radius: 8px !important;
    }

    [data-testid="stMain"]
    input::placeholder,

    [data-testid="stMain"]
    textarea::placeholder {
        color: var(--hp-muted);
        opacity: 0.9;
    }


    /* =========================================
       7. BUTTONS
    ========================================= */

    [data-testid="stMain"] .stButton > button,
    [data-testid="stMain"] .stDownloadButton > button,
    [data-testid="stMain"] .stFormSubmitButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        min-height: 42px;
        transition:
            background-color 0.2s ease,
            border-color 0.2s ease,
            box-shadow 0.2s ease;
    }

    /* Nút chính */

    [data-testid="stMain"]
    button[kind="primary"],

    [data-testid="stMain"]
    button[kind="primaryFormSubmit"] {
        background-color: var(--hp-primary) !important;
        color: var(--hp-white) !important;
        border-color: var(--hp-primary) !important;
    }

    [data-testid="stMain"]
    button[kind="primary"]:not(:disabled):hover,

    [data-testid="stMain"]
    button[kind="primaryFormSubmit"]:not(:disabled):hover {
        background-color: var(--hp-primary-hover) !important;
        border-color: var(--hp-primary-hover) !important;
        box-shadow: 0 3px 9px rgba(22, 139, 115, 0.15);
    }

    /* Nút phụ */

    [data-testid="stMain"]
    button[kind="secondary"],

    [data-testid="stMain"]
    button[kind="secondaryFormSubmit"] {
        background-color: var(--hp-white);
        color: var(--hp-text);
        border: 1px solid var(--hp-border);
    }

    [data-testid="stMain"]
    button[kind="secondary"]:not(:disabled):hover,

    [data-testid="stMain"]
    button[kind="secondaryFormSubmit"]:not(:disabled):hover {
        background-color: var(--hp-primary-light);
        color: var(--hp-primary-hover);
        border-color: var(--hp-primary);
    }

    /* Nút tải dữ liệu */

    [data-testid="stMain"]
    .stDownloadButton > button {
        background-color: var(--hp-primary-light);
        color: var(--hp-primary-hover);
        border: 1px solid #C7E3DA;
    }

    [data-testid="stMain"]
    .stDownloadButton > button:not(:disabled):hover {
        background-color: #D9EEE7;
        border-color: var(--hp-primary);
    }

    /* Nút bị vô hiệu hóa */

    [data-testid="stMain"]
    button:disabled {
        opacity: 0.55;
        cursor: not-allowed;
    }

    /* Giữ dấu hiệu focus khi dùng bàn phím */

    [data-testid="stMain"]
    button:focus-visible {
        outline: 2px solid var(--hp-primary);
        outline-offset: 3px;
    }


    /* =========================================
       8. CHART CONTAINERS
    ========================================= */

    [data-testid="stMain"]
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--hp-white);
        border-color: var(--hp-border) !important;
        border-radius: var(--hp-radius) !important;
    }

    [data-testid="stMain"]
    [data-testid="stPlotlyChart"] {
        border-radius: 10px;
    }


    /* =========================================
       9. EXPANDER AND FILTERS
    ========================================= */

    [data-testid="stMain"]
    [data-testid="stExpander"] {
        background-color: var(--hp-white);
        border-radius: 10px;
    }

    [data-testid="stMain"]
    [data-testid="stExpander"] details {
        border-color: var(--hp-border) !important;
        border-radius: 10px;
    }

    [data-testid="stMain"]
    [data-testid="stExpander"] summary {
        background-color: var(--hp-primary-light);
        color: var(--hp-text) !important;
        font-weight: 600;
        border-radius: 10px;
    }

    [data-testid="stMain"]
    [data-testid="stExpander"] summary p {
        color: var(--hp-text) !important;
    }


    /* =========================================
       10. DATA TABLES
    ========================================= */

    [data-testid="stMain"]
    [data-testid="stDataFrame"] {
        border: 1px solid var(--hp-border);
        border-radius: 10px;
    }


    /* =========================================
       11. TABS
    ========================================= */

    [data-testid="stMain"]
    button[role="tab"] {
        color: var(--hp-muted);
        font-weight: 500;
    }

    [data-testid="stMain"]
    button[role="tab"][aria-selected="true"] {
        color: var(--hp-primary) !important;
        font-weight: 700;
    }


    /* =========================================
       12. DIVIDERS
    ========================================= */

    [data-testid="stMain"] hr {
        border-color: var(--hp-border) !important;
        margin-top: 1.2rem;
        margin-bottom: 1.2rem;
    }


    /* =========================================
       13. ALERTS
    ========================================= */

    [data-testid="stMain"]
    [data-testid="stAlert"] {
        border-radius: 10px;
    }


    /* =========================================
       14. SIDEBAR
    ========================================= */

    [data-testid="stSidebar"] {
        background-color: var(--hp-dark) !important;
    }

    [data-testid="stSidebar"]
    [role="radiogroup"] label p {
        color: #F1F5F4 !important;
        font-size: 14px;
        font-weight: 500;
    }

    [data-testid="stSidebar"] hr {
        border-color: #45615D !important;
    }


    /* =========================================
       15. CUSTOM COMPONENTS
       Dùng cho các trang nâng cấp tiếp theo
    ========================================= */

    .hp-card {
        background-color: var(--hp-white);
        border: 1px solid var(--hp-border);
        border-radius: var(--hp-radius);
        padding: 20px;
        box-shadow: var(--hp-shadow);
    }

    .hp-section-title {
        color: var(--hp-heading);
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .hp-description {
        color: var(--hp-muted);
        font-size: 13px;
        line-height: 1.6;
    }

    .hp-information {
        background-color: var(--hp-primary-light);
        color: #24534D;
        border: 1px solid #D6EBE4;
        border-radius: 10px;
        padding: 16px 20px;
        line-height: 1.6;
    }

    .hp-result-card {
        background: linear-gradient(
            135deg,
            #183D3D,
            #168B73
        );
        color: #FFFFFF;
        padding: 26px;
        border-radius: 14px;
        box-shadow: 0 5px 18px rgba(24, 61, 61, 0.12);
    }

    .hp-result-label {
        color: #E0F2EC;
        font-size: 14px;
        margin-bottom: 8px;
    }

    .hp-result-value {
        color: #FFFFFF;
        font-size: clamp(28px, 4vw, 38px);
        font-weight: 800;
        line-height: 1.3;
        overflow-wrap: anywhere;
    }

    .hp-result-caption {
        color: #E0F2EC;
        font-size: 12px;
        line-height: 1.6;
        margin-top: 10px;
    }


    /* =========================================
       16. RESPONSIVE
    ========================================= */

    @media (max-width: 900px) {

        [data-testid="stMain"] .block-container {
            padding-top: 3rem !important;
        }

        [data-testid="stMain"] .main-heading,
        [data-testid="stMain"] .page-title,
        [data-testid="stMain"] .analysis-title,
        [data-testid="stMain"] .prediction-title,
        [data-testid="stMain"] .history-title,
        [data-testid="stMain"] .management-title,
        [data-testid="stMain"] h1 {
            font-size: 25px !important;
        }

        [data-testid="stMain"] h2 {
            font-size: 22px !important;
        }

        [data-testid="stMain"]
        [data-testid="stMetricValue"] {
            font-size: 23px !important;
        }

        [data-testid="stMain"]
        [data-testid="stForm"] {
            padding: 16px !important;
        }

        .hp-card {
            padding: 16px;
        }

        .hp-result-card {
            padding: 20px;
        }
    }

    @media (prefers-reduced-motion: reduce) {

        [data-testid="stMain"] button,
        [data-testid="stMain"] [data-testid="stMetric"] {
            transition: none !important;
        }
    }

    </style>
    """, unsafe_allow_html=True)
