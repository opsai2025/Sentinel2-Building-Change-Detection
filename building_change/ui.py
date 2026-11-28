"""Streamlit interface and maps."""
from .dependencies import *
from .constants import *
from .analysis import analyze_building_transition, generate_rgb_from_sentinel, get_classification_geotiff_wgs84, get_image_download_data
from .model import download_model_from_gdrive, initialize_earth_engine, load_model
from .patches import get_valid_patch_bounds
from .pipeline import process_timeseries
from .assets import WQ_VAZIRMATN_OFL, WQ_VAZIRMATN_WOFF2_BASE64, BCD_BNAZANIN_REGULAR_TTF_BASE64, BCD_BNAZANIN_BOLD_TTF_BASE64
from . import raster, model, earth_engine, downloads, patches, pipeline, analysis

def _fa_font_css():
    """Self-contained B Nazanin regular/bold and the original OFL fallback."""
    return (
        "@font-face{font-family:'BCD B Nazanin';src:url(data:font/ttf;base64,"
        + BCD_BNAZANIN_REGULAR_TTF_BASE64
        + ") format('truetype');font-weight:400;font-style:normal;font-display:swap;}"
        "@font-face{font-family:'BCD B Nazanin';src:url(data:font/ttf;base64,"
        + BCD_BNAZANIN_BOLD_TTF_BASE64
        + ") format('truetype');font-weight:700;font-style:normal;font-display:swap;}"
        "@font-face{font-family:'Vazirmatn';src:url(data:font/woff2;base64,"
        + WQ_VAZIRMATN_WOFF2_BASE64
        + ") format('woff2');font-weight:100 900;font-style:normal;font-display:swap;}"
        ":root{--bcd-font:'BCD B Nazanin','B Nazanin','BNazanin','Vazirmatn',Tahoma,sans-serif;}"
    )


def _ui_styles():
    st.markdown("<style>" + _fa_font_css() + """
    :root{--bcd-navy:#16324F;--bcd-teal:#087F8C;--bcd-text:#243447;
      --bcd-muted:#526477;--bcd-border:#DCE5ED;--bcd-bg:#F5F7FA;}
    html,body,.stApp{font-family:var(--bcd-font);color:var(--bcd-text);}
    .stApp{background:var(--bcd-bg);color-scheme:light;}
    .block-container{max-width:1520px;padding:2.5rem 2.2rem 3.5rem;}
    [data-testid="stAppViewContainer"]{flex-direction:row-reverse;}
    [data-testid="stSidebar"]{left:auto;right:0;direction:rtl;
      background:#16324F;border-left:1px solid #294760;}
    [data-testid="stSidebar"][aria-expanded="false"]{transform:translateX(100%);}
    [data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding-top:1rem;}
    [data-testid="stSidebar"] [data-testid="stExpander"]{border-color:#53697F;}
    [data-testid="stSidebarCollapsedControl"]{left:auto;right:1rem;}
    .stMarkdown,.stText,.stCaption,label,h1,h2,h3,h4,h5,h6,summary,
    button,input,textarea,[data-baseweb="select"],[role="tab"],[role="option"],
    [data-testid="stMetric"],[data-testid="stAlert"],
    [data-testid="stCaptionContainer"]{font-family:var(--bcd-font)!important;}
    [data-testid="stMarkdownContainer"],[data-testid="stCaptionContainer"],
    [data-testid="stWidgetLabel"],[data-testid="stAlert"],
    [data-testid="stMetric"],h1,h2,h3,h4,h5,h6,summary{direction:rtl;text-align:right;}
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li{line-height:1.95;}
    [data-testid="stMarkdownContainer"] ul,[data-testid="stMarkdownContainer"] ol{
      padding-inline-start:1.4rem;padding-inline-end:0;}
    h1,h2,h3{color:var(--bcd-navy);line-height:1.7;}
    h2{font-size:1.65rem;}h3{font-size:1.4rem;}
    [data-testid="stCaptionContainer"]{color:var(--bcd-muted);line-height:1.9;}
    [data-testid="stHorizontalBlock"]{direction:rtl;gap:1rem;}
    [data-baseweb="tab-list"]{direction:rtl;gap:1.2rem;border-bottom:1px solid var(--bcd-border);}
    [data-baseweb="tab"]{font-size:1.55rem;font-weight:700;line-height:1.7;
      min-height:3.65rem;padding:.75rem 1rem;color:var(--bcd-muted);}
    [aria-selected="true"][data-baseweb="tab"]{color:var(--bcd-teal);font-weight:700;}
    [data-baseweb="tab-highlight"]{background:var(--bcd-teal);}
    .stTextInput input,.stTextArea textarea,[data-baseweb="select"],
    [role="listbox"],[role="option"],[data-testid="stRadio"]{direction:rtl;text-align:right;}
    .stDateInput input,.stNumberInput input,.stTextInput input{
      direction:ltr;text-align:right;font-variant-numeric:tabular-nums;}
    [data-testid="stMetricValue"]{direction:ltr;unicode-bidi:isolate;text-align:right;}
    [data-testid="stMetric"]{background:white;border:1px solid var(--bcd-border);
      border-radius:12px;padding:1rem 1.2rem;border-top:3px solid var(--bcd-teal);}
    .stButton button,.stDownloadButton button{direction:rtl;min-height:2.9rem;
      border-radius:9px;border:1px solid #B7C8D6;background:white;
      color:var(--bcd-navy);font-weight:700;padding:.5rem 1rem;font-size:1.15rem;}
    .stButton button[kind="primary"],.stButton button[data-testid="stBaseButton-primary"]{
      background:var(--bcd-teal);color:white;border-color:var(--bcd-teal);}
    button:focus-visible,input:focus-visible{outline:3px solid #26A6A1!important;outline-offset:3px;}
    button:disabled{opacity:.55;}
    [data-testid="stAlert"]{border-radius:10px;line-height:1.9;}
    [data-testid="stExpander"]{border:1px solid var(--bcd-border);border-radius:12px;}
    [data-testid="stProgressBar"] [role="progressbar"]{direction:ltr;}
    iframe,.folium-map,canvas,[data-testid="stImage"],
    [data-testid="stPyplot"]{direction:ltr;}
    iframe{border-radius:14px;}
    .bcd-hero{direction:rtl;background:linear-gradient(120deg,#16324F,#164A59);
      padding:1.55rem 1.8rem;border-radius:16px;color:white;margin-bottom:1.2rem;}
    .bcd-hero h1{color:white;font-size:clamp(1.8rem,2.5vw,2.35rem);
      display:flex;align-items:center;gap:.85rem;margin:0 0 .35rem;}
    .bcd-app-icon{display:inline-flex;align-items:center;justify-content:center;
      width:3.1rem;height:3.1rem;flex-shrink:0;border-radius:13px;
      background:rgba(255,255,255,.09);border:1px solid rgba(142,225,216,.3);
      color:#8EE1D8;}
    .bcd-app-icon svg{width:2.15rem;height:2.15rem;}
    .bcd-hero p{color:#D8E9F0;margin:0;line-height:1.9;font-size:1.15rem;}
    .bcd-kicker{color:#8EE1D8;font-size:1rem;letter-spacing:.01em;}
    .bcd-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));direction:rtl;
      gap:.8rem;margin:.8rem 0 1.8rem;}
    .bcd-step{background:white;border:1px solid var(--bcd-border);border-radius:10px;
      display:flex;align-items:center;gap:.65rem;min-width:0;
      padding:1rem 1.05rem;color:var(--bcd-text);font-size:1.35rem;
      font-weight:700;line-height:1.75;}
    .bcd-step b{display:inline-flex;align-items:center;justify-content:center;
      flex-shrink:0;width:2.25rem;height:2.25rem;border-radius:50%;
      color:#075D66;background:#E3F3F3;border:1px solid #CBE3E3;
      font-size:1.4rem;font-weight:700;line-height:1;}
    .bcd-step-label{font-family:var(--bcd-font);font-size:1.35rem;font-weight:700;}
    .bcd-figure-title{direction:rtl;text-align:right;font-weight:650;
      color:var(--bcd-navy);min-height:2.2rem;line-height:1.8;}
    .bcd-roi-card{background:#FFFFFF;border:1px solid var(--bcd-border);
      border-right:3px solid var(--bcd-teal);border-radius:10px;
      padding:.8rem 1rem;line-height:1.9;margin-bottom:.6rem;}
    .bcd-roi-card-title{display:flex;align-items:center;flex-wrap:wrap;gap:.65rem;
      font-size:1.15rem;font-weight:700;margin-bottom:.3rem;}
    .bcd-roi-selected{font-size:.85rem;font-weight:600;line-height:1.9;
      color:#075D66;background:#E3F3F3;border-radius:6px;padding:.1rem .55rem;}
    .bcd-roi-area{font-size:1.05rem;font-weight:500;}
    .bcd-roi-coordinates{color:#526477;font-size:.95rem;line-height:2;
      margin-top:.25rem;overflow-wrap:anywhere;}
    /* Explicit light surfaces and foregrounds also work when the viewer's
       Streamlit preference is dark. Native icon fonts are left untouched. */
    [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li, [data-testid="stWidgetLabel"] p,
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p,
    [data-testid="stMetricValue"], [data-testid="stText"],
    [data-testid="stRadio"] label, [data-testid="stSpinner"] p{
      color:#243447!important;}
    [data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"] p,[data-testid="stRadio"] label{
      font-size:1.15rem;line-height:1.9;font-family:var(--bcd-font)!important;}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p,
    [data-testid="stImageCaption"]{color:#526477!important;font-size:1.05rem;}
    [data-testid="stMetricValue"]{font-size:2rem;font-weight:700;font-family:var(--bcd-font)!important;}
    .st-key-ui_change_result_metrics [data-testid="stMetricLabel"],
    .st-key-ui_change_result_metrics [data-testid="stMetricLabel"] p{
      font-size:1.35rem!important;font-weight:700!important;line-height:1.8;
      white-space:normal!important;overflow:visible;text-overflow:clip;}
    .st-key-ui_change_result_metrics [data-testid="stMetricValue"]{
      font-size:2.25rem!important;letter-spacing:0;}
    .stApp h1,.stApp h2,.stApp h3,.stApp h4{color:#16324F!important;}
    [data-testid="stExpander"], [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary{
      background:#FFFFFF!important;color:#243447!important;}
    [data-testid="stExpander"] summary p{
      color:#16324F!important;font-size:1.15rem;}
    [data-testid="stAlert"]{background:#EDF5F8!important;
      color:#16324F!important;border:1px solid #C8DCE5;}
    [data-testid="stAlert"] p,[data-testid="stAlert"] a{
      color:#16324F!important;}
    [data-testid="stWidgetLabel"] label, .stTextInput input, .stTextArea textarea,
    .stDateInput input, .stNumberInput input, [data-baseweb="input"],
    [data-baseweb="base-input"], [data-baseweb="textarea"],
    [data-baseweb="select"] > div{
      background:#FFFFFF!important;color:#243447!important;}
    input,textarea{caret-color:#16324F;-webkit-text-fill-color:#243447;}
    input::placeholder,textarea::placeholder{color:#64748B!important;opacity:1;}
    input:disabled,textarea:disabled{-webkit-text-fill-color:#526477;color:#526477!important;}
    [data-baseweb="popover"], [role="listbox"], [role="option"],
    [data-baseweb="menu"], [data-baseweb="menu"] li,
    [data-baseweb="calendar"], [data-baseweb="calendar"] button{
      background:#FFFFFF!important;color:#243447!important;
      font-family:var(--bcd-font)!important;}
    [role="option"][aria-selected="true"]{background:#E1F2F2!important;color:#075D66!important;}
    [role="option"] div,[role="option"] span,
    [data-baseweb="select"] > div > div{
      color:#243447!important;font-family:var(--bcd-font)!important;}
    [data-baseweb="select"]{color:#243447!important;}
    [data-baseweb="select"] svg{fill:#526477!important;}
    [data-baseweb="tab"] p{color:#526477!important;font-size:1.55rem!important;
      font-weight:700!important;line-height:1.7;}
    [data-baseweb="tab"][aria-selected="true"] p{color:#087F8C!important;}
    .stButton button,.stDownloadButton button{
      background:#FFFFFF!important;color:#16324F!important;}
    .stButton button p,.stDownloadButton button p{
      color:#16324F!important;font-size:1.15rem;}
    .stButton button[kind="primary"],.stButton button[data-testid="stBaseButton-primary"]{
      background:#087F8C!important;border-color:#087F8C!important;color:#FFFFFF!important;}
    .stButton button[kind="primary"] p,
    .stButton button[data-testid="stBaseButton-primary"] p{color:#FFFFFF!important;}
    .stButton button:hover:not(:disabled),.stDownloadButton button:hover:not(:disabled){
      border-color:#087F8C!important;box-shadow:0 0 0 2px rgba(8,127,140,.12);}
    .stButton button:disabled,.stDownloadButton button:disabled{
      background:#E9EFF3!important;color:#526477!important;opacity:1;}
    .stButton button:disabled p,.stDownloadButton button:disabled p{color:#526477!important;}
    [data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,[data-testid="stSidebar"] > div > div > .stMarkdown,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{
      color:#F0F6FA!important;}
    /* Sidebar cards are white surfaces; never inherit the navy area's white text. */
    [data-testid="stSidebar"] [data-testid="stExpander"] p,
    [data-testid="stSidebar"] [data-testid="stExpander"] h1,
    [data-testid="stSidebar"] [data-testid="stExpander"] h2,
    [data-testid="stSidebar"] [data-testid="stExpander"] h3,
    [data-testid="stSidebar"] [data-testid="stAlert"] p{
      color:#243447!important;}
    [data-testid="stSidebar"] .stButton button p,
    [data-testid="stSidebar"] .stDownloadButton button p{color:#16324F!important;}
    [data-testid="stSidebar"] .stButton button[kind="primary"] p{
      color:#FFFFFF!important;}
    [data-testid="stSidebar"] .stButton button:disabled p{color:#526477!important;}
    .stApp .bcd-hero h1{color:#FFFFFF!important;}
    .stApp .bcd-hero p{color:#D8E9F0!important;}
    .bcd-roi-card{color:#243447!important;font-size:1.05rem;line-height:1.9;}
    .bcd-roi-card,.bcd-roi-card div,.bcd-roi-card span,.bcd-roi-card bdi{
      font-family:'Vazirmatn',Tahoma,sans-serif!important;}
    .stProgress [role="progressbar"]{direction:ltr;background:#DBE9ED;border-radius:8px;}
    .stProgress [role="progressbar"] > div{background:#087F8C!important;}
    .stProgress p{color:#16324F!important;font-size:1.15rem;}
    .bcd-progress-wait{direction:ltr;height:12px;background:#DBE9ED;
      border-radius:8px;overflow:hidden;margin:.45rem 0;}
    .bcd-progress-wait > span{display:block;height:100%;width:35%;
      border-radius:8px;background:#087F8C;animation:bcd-progress-wait 1.7s ease-in-out infinite;}
    @keyframes bcd-progress-wait{0%{transform:translateX(-100%);}100%{transform:translateX(390%);}}
    /* Streamlit's public container key supplies this CSS class. Hide only
       disposable backend output, independent of surrounding DOM nesting. */
    [class*="st-key-ui_private_output_"]{display:none!important;}
    bdi,code{unicode-bidi:isolate;direction:ltr;}
    hr{border-color:var(--bcd-border);margin:1.6rem 0;}
    @media(max-width:850px){.block-container{padding:2rem 1rem;}
      .bcd-steps{grid-template-columns:repeat(2,minmax(0,1fr));}.bcd-hero{padding:1.15rem;}
      [data-baseweb="tab"],[data-baseweb="tab"] p{font-size:1.35rem!important;}}
    @media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;}
      .bcd-progress-wait > span{animation:none;width:100%;opacity:.6;}}
    </style>""", unsafe_allow_html=True)


@contextmanager
def _ui_private_output():
    """Discard technical rendering only; execute every backend statement normally."""
    output = st.empty()
    sequence = st.session_state.get('ui_private_output_sequence', 0)
    st.session_state.ui_private_output_sequence = sequence + 1
    try:
        with output.container():
            with st.container(key=f'ui_private_output_{sequence}'):
                yield
    finally:
        output.empty()


class _UIStageProgress:
    """Forward only existing progress values to the visible UI slot."""

    def __init__(self, presentation):
        self.presentation = presentation

    def progress(self, value, *args, **kwargs):
        self.presentation.show_progress(value)
        return self

    def empty(self):
        self.presentation.waiting()


class _UIProcessingPresentation:
    """Script-local Streamlit view: every non-UI attribute delegates unchanged.

    The shared streamlit module is never monkey-patched. Only this script's
    `st` name is temporarily bound to this view while its unchanged, uncached
    pipeline executes. Session state, caching APIs and all other calls retain
    their original objects and behavior. Progress denominators come exclusively
    from the original pipeline, not estimates of elapsed processing time.
    """

    def __init__(self, original_streamlit, progress_slot, stage_slot):
        self.original = original_streamlit
        self.progress_slot = progress_slot
        self.stage_slot = stage_slot
        self.stage = 'آماده‌سازی پردازش'

    def __getattr__(self, name):
        return getattr(self.original, name)

    def waiting(self):
        self.progress_slot.markdown(
            '<div class="bcd-progress-wait" role="progressbar" '
            'aria-label="پردازش در حال انجام است" '
            'aria-valuetext="در انتظار تکمیل مرحلهٔ جاری"><span></span></div>',
            unsafe_allow_html=True,
        )

    def header(self, body, *args, **kwargs):
        stages = {
            'Phase 1: Cloud-Free Collection': 'مرحلهٔ ۱ از ۴ · آماده‌سازی تصاویر ماهواره‌ای',
            'Phase 2: Download & Gap-Fill': 'مرحلهٔ ۲ از ۴ · دریافت و آماده‌سازی تصاویر',
            'Phase 3: Patch Validity Analysis': 'مرحلهٔ ۳ از ۴ · بررسی کیفیت داده‌ها',
            'Phase 4: Classification': 'مرحلهٔ ۴ از ۴ · شناسایی ساختمان‌ها',
        }
        if body in stages:
            self.stage = stages[body]
            self.stage_slot.markdown('**' + self.stage + '**')
            self.waiting()
        return self.original.header(body, *args, **kwargs)

    def progress(self, value, *args, **kwargs):
        self.show_progress(value)
        return _UIStageProgress(self)

    def show_progress(self, value):
        # Preserve the original numeric progress input exactly. Its Persian
        # label describes the CURRENT stage, not a fabricated overall percent.
        percent = value if isinstance(value, int) else float(value) * 100
        self.progress_slot.progress(
            value, text=self.stage + ' · ' + _roi_number(percent, 0) + '٪'
        )

    def finish(self, success):
        if success:
            self.progress_slot.progress(1.0, text='پردازش با موفقیت انجام شد · ۱۰۰٪')
            self.stage_slot.success('تصاویر و نتایج آمادهٔ مشاهده هستند.')
        else:
            self.progress_slot.empty()
            self.stage_slot.warning('پردازش کامل نشد؛ تنظیمات و وضعیت اتصال را بررسی کنید.')


@contextmanager
def _ui_processing_feedback(progress_slot, stage_slot):
    """Temporarily route script-local Streamlit calls through the progress view."""
    modules = (raster, model, earth_engine, downloads, patches, pipeline, analysis)
    original_streamlit = globals()['st']
    previous = [(module, module.st) for module in modules]
    presentation = _UIProcessingPresentation(original_streamlit, progress_slot, stage_slot)
    presentation.waiting()
    stage_slot.markdown('**آماده‌سازی پردازش…**')
    globals()['st'] = presentation
    for module, _ in previous:
        module.st = presentation
    try:
        yield presentation
    finally:
        globals()['st'] = original_streamlit
        for module, original in previous:
            module.st = original


def _ui_header():
    st.markdown('''<header class="bcd-hero" dir="rtl">
      <span class="bcd-kicker">سنجش از دور · پایش توسعهٔ شهری</span>
      <h1><span class="bcd-app-icon" aria-hidden="true">
        <svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8"
             stroke-linecap="round" stroke-linejoin="round" focusable="false">
          <path d="M4 28h24M7 28V15h9v13M16 28V10h9v18"/>
          <path d="M10 19h3m-3 4h3m6-9h3m-3 5h3m-3 5h3"/>
          <path d="m5 10 7-6 5 3 10-5m-5 0h5v5"/>
        </svg></span><span>پایش تغییرات ساختمان‌ها</span></h1>
      <p>بررسی تصاویر ماهواره‌ای سنتینل‌ـ۲ در طول زمان و شناسایی ساخت‌وسازهای جدید</p>
      </header>
      <nav class="bcd-steps" aria-label="مراحل تحلیل">
      <div class="bcd-step"><b>۱</b><span class="bcd-step-label">انتخاب محدوده</span></div>
      <div class="bcd-step"><b>۲</b><span class="bcd-step-label">تنظیم بازهٔ زمانی</span></div>
      <div class="bcd-step"><b>۳</b><span class="bcd-step-label">اجرای پردازش</span></div>
      <div class="bcd-step"><b>۴</b><span class="bcd-step-label">مشاهده و دریافت نتایج</span></div></nav>''',
      unsafe_allow_html=True)
    st.sidebar.markdown('### 🛰️ وضعیت سامانه')
    st.sidebar.caption('محدوده و بازهٔ زمانی را انتخاب کنید؛ سپس پردازش را آغاز کنید.')


def _ui_classification_summary():
    config = st.session_state.processing_config or {}
    st.success('پردازش با موفقیت انجام شد. تصاویر آمادهٔ بررسی و دریافت هستند.')
    c1, c2, c3 = st.columns(3)
    c1.metric('🗓️ ماه‌های آماده', len(st.session_state.classification_thumbnails))
    c2.metric('📅 آغاز بازهٔ تحلیل', config.get('start_date', '—'))
    c3.metric('📅 پایان بازه (غیرشامل)', config.get('end_date', '—'))
    st.caption('تصویر رنگ طبیعی و نقشهٔ ساختمان‌ها برای هر ماه نمایش داده می‌شوند. '
               'دکمهٔ زیر هر تصویر، فایل همان ماه را دریافت می‌کند.')


def _ui_comparison_panel(first_rgb_cropped, last_rgb_cropped, change_mask_cropped,
                         first_class_cropped, last_class_cropped, first_month,
                         last_month, stats):
    """Browser-shaped Persian headings; original plot data/colormaps/orientation."""
    titles = [
        f'تصویر رنگ طبیعی آغاز دوره · {first_month}',
        f'تصویر رنگ طبیعی پایان دوره · {last_month}',
        f"ساخت‌وساز جدید · {stats['change_pixels']:,} پیکسل",
        f'ساختمان‌های آغاز دوره · {first_month}',
        f'ساختمان‌های پایان دوره · {last_month}',
        f"نقشهٔ تغییرات · {stats['change_percentage']:.2f}٪",
    ]
    # The same six views as the original figure. Persian text is rendered by
    # the browser, avoiding disconnected Matplotlib glyphs or new RTL packages.
    change_color = np.zeros((*change_mask_cropped.shape, 3), dtype=np.uint8)
    change_color[change_mask_cropped == 1] = [255, 0, 0]
    for row in range(2):
        cols = st.columns(3)
        for col in range(3):
            index = row * 3 + col
            with cols[col]:
                st.markdown('<div class="bcd-figure-title">' + html.escape(titles[index])
                            + '</div>', unsafe_allow_html=True)
                fig, ax = plt.subplots(figsize=(5, 4))
                if index == 0:
                    ax.imshow(first_rgb_cropped)
                elif index == 1:
                    ax.imshow(last_rgb_cropped)
                elif index == 2:
                    ax.imshow(last_rgb_cropped)
                    ax.imshow(change_color, alpha=0.6)
                elif index == 3 and first_class_cropped is not None:
                    ax.imshow(first_class_cropped, cmap='Greens')
                elif index == 4 and last_class_cropped is not None:
                    ax.imshow(last_class_cropped, cmap='Reds')
                elif index == 5:
                    ax.imshow(change_mask_cropped, cmap='hot')
                ax.axis('off')
                fig.tight_layout(pad=0)
                st.pyplot(fig)
                plt.close(fig)
    st.caption('در تصاویر مقایسه، قرمز نشان‌دهندهٔ ساخت‌وساز جدید است. '
               'در نقشهٔ تعاملی، لایهٔ تغییرات با آبی نمایش داده می‌شود.')


def _roi_number(value, decimals=2):
    return f'{value:,.{decimals}f}'.translate(str.maketrans('0123456789,.', '۰۱۲۳۴۵۶۷۸۹٬٫'))


def _roi_area_km2(polygon):
    """Approximate display-only area; never changes the pipeline geometry."""
    if polygon is None:
        return 0.0
    mean_lat = math.radians((polygon.bounds[1] + polygon.bounds[3]) / 2.0)
    return abs(polygon.area) * 110.574 * 111.320 * math.cos(mean_lat)


def _roi_format_area(polygon):
    area = _roi_area_km2(polygon)
    decimals = 0 if area >= 100 else 1 if area >= 10 else 2
    if 0 < area < 0.01:
        return _roi_number(area * 100, 2) + ' هکتار'
    return _roi_number(area, decimals) + ' کیلومتر مربع'


def _roi_map_compat(fmap, **kwargs):
    """Use only arguments supported by the installed streamlit-folium."""
    import inspect
    try:
        parameters = inspect.signature(st_folium).parameters
    except (TypeError, ValueError):
        parameters = {}
    if parameters and not any(p.kind == inspect.Parameter.VAR_KEYWORD for p in parameters.values()):
        kwargs = {key: value for key, value in kwargs.items() if key in parameters}
    return st_folium(fmap, **kwargs)


_ROI_INTERACTION_JS = r'''
{% macro script(this, kwargs) %}
(function () {
  var MAP = {{ this._parent.get_name() }};
  if (typeof L === 'undefined' || !MAP) { return; }
  if (L.drawLocal) {
    L.drawLocal.draw.toolbar.actions = {title: 'لغو ترسیم', text: 'لغو'};
    L.drawLocal.draw.toolbar.finish = {title: 'پایان ترسیم', text: 'پایان'};
    L.drawLocal.draw.toolbar.undo = {title: 'حذف آخرین نقطه', text: 'حذف آخرین نقطه'};
    Object.assign(L.drawLocal.draw.toolbar.buttons, {
      polygon: 'رسم چندضلعی', rectangle: 'رسم مستطیل',
      polyline: 'رسم خط', circle: 'رسم دایره', marker: 'نشانه‌گذاری', circlemarker: 'نشانه‌گذاری'
    });
    L.drawLocal.draw.handlers.polygon.tooltip = {
      start: 'برای شروع، روی نقشه کلیک کنید.',
      cont: 'برای افزودن نقطه کلیک کنید.',
      end: 'برای پایان، روی نقطه نخست کلیک کنید.'
    };
    L.drawLocal.draw.handlers.rectangle.tooltip = {start: 'برای رسم مستطیل، کلیک کنید و بکشید.'};
    L.drawLocal.draw.handlers.simpleshape.tooltip = {end: 'برای پایان ترسیم، دکمه ماوس را رها کنید.'};
    L.drawLocal.draw.handlers.polygon.error = 'خطا: ضلع‌ها نباید یکدیگر را قطع کنند.';
  }
  var mapContainer = MAP.getContainer();
  var label = L.DomUtil.create('div', 'roi-live-area', mapContainer);
  label.style.cssText = 'position:absolute;z-index:1000;display:none;pointer-events:none;white-space:nowrap;direction:rtl;transform:translateX(-50%);background:rgba(255,255,255,.97);color:#16324F;border:2px solid #087F8C;border-radius:12px;padding:6px 12px;font-family:var(--bcd-font);font-size:17px;font-weight:700;box-shadow:0 2px 8px rgba(22,50,79,.12)';
  var state = {active:false,type:null,anchor:null,known:null,pts:null};
  function fa(text) {
    return String(text).replace(/[0-9]/g, function (n) {return '۰۱۲۳۴۵۶۷۸۹'[Number(n)];}).replace(/\./g, '٫');
  }
  function geodesicArea(ring) {
    if (!ring || ring.length < 3) {return 0;}
    var sum = 0, d2r = Math.PI / 180;
    for (var i=0; i<ring.length; i++) {
      var p1=ring[i], p2=ring[(i+1)%ring.length];
      sum += (p2.lng-p1.lng)*d2r*(2+Math.sin(p1.lat*d2r)+Math.sin(p2.lat*d2r));
    }
    return Math.abs(sum*6378137*6378137/2);
  }
  function formatArea(m2) {
    var km2=m2/1000000;
    if (km2<0.01) {return fa((m2/10000).toFixed(2))+' هکتار';}
    return fa(km2.toFixed(km2>=100?0:km2>=10?1:2))+' کیلومتر مربع';
  }
  function hide() {label.style.display='none';}
  function reset() {state={active:false,type:null,anchor:null,known:null,pts:null};hide();}
  function draw(ring) {
    var area=geodesicArea(ring);
    if (!isFinite(area)||area<=0) {hide();return;}
    var south=ring[0].lat,west=ring[0].lng,east=ring[0].lng;
    for(var i=1;i<ring.length;i++) {south=Math.min(south,ring[i].lat);west=Math.min(west,ring[i].lng);east=Math.max(east,ring[i].lng);}
    var pt=MAP.latLngToContainerPoint(L.latLng(south,(west+east)/2));
    label.textContent='مساحت تقریبی: '+formatArea(area);
    label.style.left=pt.x+'px';label.style.top=(pt.y+12)+'px';label.style.display='block';state.pts=ring;
  }
  function flatten(latlngs) {
    while(latlngs&&latlngs.length&&latlngs[0]&&latlngs[0].length!==undefined) {latlngs=latlngs[0];}
    return latlngs||[];
  }
  function currentRing(cursor) {
    if(state.type==='rectangle'&&state.anchor&&cursor) {
      var a=state.anchor;
      if(Math.abs(a.lat-cursor.lat)>1e-12&&Math.abs(a.lng-cursor.lng)>1e-12) {
        return [L.latLng(a.lat,a.lng),L.latLng(a.lat,cursor.lng),L.latLng(cursor.lat,cursor.lng),L.latLng(cursor.lat,a.lng)];
      }
      return null;
    }
    var found=null;
    MAP.eachLayer(function(layer) {
      if(!found&&layer&&typeof layer.getLatLngs==='function'&&!(state.known&&state.known[L.Util.stamp(layer)])) {found=layer;}
    });
    if(!found) {return null;}
    var ring=flatten(found.getLatLngs()).slice();
    if(!(L.Rectangle&&found instanceof L.Rectangle)&&cursor) {ring.push(cursor);}
    return ring;
  }
  function move(cursor) {
    if(!state.active||!cursor) {return;}
    try {draw(currentRing(cursor));} catch(ignore) {hide();}
  }
  MAP.on('draw:drawstart',function(e) {
    state={active:true,type:e.layerType,anchor:null,known:{},pts:null};
    MAP.eachLayer(function(layer) {state.known[L.Util.stamp(layer)]=true;});hide();
  });
  MAP.on('draw:drawstop draw:created draw:canceled',reset);
  MAP.on('mousedown',function(e) {if(state.active&&!state.anchor&&e.latlng) {state.anchor=e.latlng;}});
  MAP.on('mousemove',function(e) {if(e.latlng) {move(e.latlng);}});
  mapContainer.addEventListener('mousedown',function(ev) {
    if(state.active&&!state.anchor) {try {state.anchor=MAP.mouseEventToLatLng(ev);} catch(ignore) {}}
  },true);
  mapContainer.addEventListener('mousemove',function(ev) {
    if(state.active) {try {move(MAP.mouseEventToLatLng(ev));} catch(ignore) {}}
  },true);
  MAP.on('move zoom',function() {if(state.active&&state.pts) {draw(state.pts);}});
  setTimeout(function() {
    var zoomIn=mapContainer.querySelector('.leaflet-control-zoom-in');
    var zoomOut=mapContainer.querySelector('.leaflet-control-zoom-out');
    var layers=mapContainer.querySelector('.leaflet-control-layers-toggle');
    var exportControl=document.getElementById('export');
    if(zoomIn) {zoomIn.title='بزرگ‌نمایی';zoomIn.setAttribute('aria-label','بزرگ‌نمایی');}
    if(zoomOut) {zoomOut.title='کوچک‌نمایی';zoomOut.setAttribute('aria-label','کوچک‌نمایی');}
    if(layers) {layers.title='انتخاب لایه نقشه';layers.setAttribute('aria-label','انتخاب لایه نقشه');}
    if(exportControl) {exportControl.textContent='دریافت محدوده';exportControl.title='دریافت محدوده‌های نقشه با قالب GeoJSON';}
  },0);
})();
{% endmacro %}
'''


def _roi_build_map(busy, selected_index):
    from branca.element import MacroElement
    from jinja2 import Template

    class _RoiInteraction(MacroElement):
        _template = Template(_ROI_INTERACTION_JS)

        def __init__(self):
            super().__init__()
            self._name = 'RoiInteraction'

    saved = st.session_state.drawn_polygons
    draft = st.session_state.last_drawn_polygon
    draft_is_saved = draft is not None and any(p.equals(draft) for p in saved)
    shapes = list(saved) + ([draft] if draft is not None and not draft_is_saved else [])
    if shapes:
        west = min(p.bounds[0] for p in shapes)
        south = min(p.bounds[1] for p in shapes)
        east = max(p.bounds[2] for p in shapes)
        north = max(p.bounds[3] for p in shapes)
        center = [(south + north) / 2, (west + east) / 2]
    else:
        center = [35.6892, 51.3890]
    fmap = folium.Map(location=center, zoom_start=8, control_scale=True, tiles=None)
    folium.TileLayer('OpenStreetMap', name='نقشه پایه').add_to(fmap)
    folium.TileLayer(
        tiles='https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
        attr='Google', name='تصویر ماهواره‌ای',
    ).add_to(fmap)
    # The map itself remains LTR; only text overlays and controls use RTL.
    fmap.get_root().header.add_child(folium.Element(
        '<style>' + _fa_font_css() + '.leaflet-container{direction:ltr;font-family:var(--bcd-font);}'
        '.leaflet-tooltip,.leaflet-popup-content,.leaflet-control-layers,.leaflet-draw-tooltip{direction:rtl;text-align:right;font-family:var(--bcd-font);font-size:17px;}'
        '.leaflet-draw-actions{font-family:var(--bcd-font);}'
        '#export{top:auto!important;bottom:30px;right:10px;font-family:var(--bcd-font)!important;font-size:17px!important;}</style>'
    ))
    # Add localization before Draw is initialized so button labels are Persian.
    fmap.add_child(_RoiInteraction())
    layers = folium.FeatureGroup(name='محدوده‌های مورد مطالعه', show=True)
    for i, polygon in enumerate(saved):
        selected = i == selected_index
        color = '#B36B15' if selected else '#087F8C'
        label = 'محدوده ' + _roi_number(i + 1, 0)
        if selected:
            label += '؛ انتخاب‌شده برای پردازش'
        folium.Polygon(
            locations=[(y, x) for x, y in polygon.exterior.coords],
            color=color, weight=4 if selected else 3, fill=True,
            fill_color=color, fill_opacity=0.19 if selected else 0.10,
            tooltip=label,
        ).add_to(layers)
    if draft is not None and not draft_is_saved:
        folium.Polygon(
            locations=[(y, x) for x, y in draft.exterior.coords],
            color='#C44747', weight=3, dash_array='8,6', fill=True,
            fill_color='#C44747', fill_opacity=0.10,
            tooltip='محدوده رسم‌شده؛ ذخیره‌نشده',
        ).add_to(layers)
    layers.add_to(fmap)
    if not busy:
        # Share the permanent ROI group so the original GeoJSON export keeps
        # working after Streamlit remounts the drawing widget.
        plugins.Draw(
            export=True, feature_group=layers, position='topright',
            show_geometry_on_click=False,
            draw_options={
                'polyline': False, 'rectangle': {'shapeOptions': {'color': '#087F8C'}},
                'polygon': {'allowIntersection': False, 'shapeOptions': {'color': '#087F8C'}},
                'circle': False, 'marker': False, 'circlemarker': False,
            },
            edit_options={'edit': False, 'remove': False},
        ).add_to(fmap)
    folium.LayerControl(position='topleft', collapsed=True).add_to(fmap)
    if shapes:
        fmap.fit_bounds([[south, west], [north, east]], padding=(30, 30))
    return fmap


def render_roi_selection():
    """Render editable ROI UI and return the original selected Polygon."""
    import html

    st.session_state.setdefault('ui_roi_map_version', 0)
    busy = st.session_state.processing_in_progress
    saved = st.session_state.drawn_polygons
    if saved:
        st.session_state.selected_region_index = min(max(0, st.session_state.selected_region_index), len(saved) - 1)
    else:
        st.session_state.selected_region_index = 0
    selected_index = st.session_state.selected_region_index
    st.caption('با ابزار مستطیل یا چندضلعی، محدوده را رسم کنید. مساحت تقریبی هنگام ترسیم روی نقشه نمایش داده می‌شود.')
    version = st.session_state.ui_roi_map_version
    map_data = _roi_map_compat(
        _roi_build_map(busy, selected_index),
        key=f'ui_roi_{"locked" if busy else "map"}_{version}',
        width=1400, height=650, use_container_width=True,
        returned_objects=[] if busy else ['last_active_drawing'],
    )
    if busy:
        st.caption('🔒 نقشه در زمان پردازش فقط برای مشاهده است.')
    if not busy and map_data and map_data.get('last_active_drawing'):
        geometry = (map_data['last_active_drawing'].get('geometry') or {})
        if geometry.get('type') == 'Polygon':
            try:
                candidate = Polygon(geometry['coordinates'][0])
                if candidate.is_empty or not candidate.is_valid or candidate.area <= 0:
                    st.warning('محدوده رسم‌شده معتبر نیست؛ لطفاً یک محدوده بدون تقاطع رسم کنید.')
                elif st.session_state.last_drawn_polygon is None or not st.session_state.last_drawn_polygon.equals(candidate):
                    # Preserve exact exterior coordinates and remount the widget
                    # to discard the temporary browser drawing after capture.
                    st.session_state.last_drawn_polygon = candidate
                    st.session_state.ui_roi_map_version += 1
                    st.rerun()
            except (KeyError, TypeError, ValueError, IndexError):
                st.warning('محدوده قابل خواندن نیست؛ لطفاً دوباره آن را رسم کنید.')
    draft = st.session_state.last_drawn_polygon
    has_draft = draft is not None and not any(p.equals(draft) for p in saved)
    if has_draft:
        st.info('مساحت محدودهٔ رسم‌شده: ' + _roi_format_area(draft))
    if has_draft and saved:
        st.caption('برای پردازش محدودهٔ جدید، ابتدا آن را ذخیره کنید. تا آن زمان، محدودهٔ انتخاب‌شده از فهرست پردازش می‌شود.')
    save_col, discard_col = st.columns([3, 1])
    if save_col.button('💾 ذخیره محدوده', key='ui_roi_save', type='primary',
                       use_container_width=True, disabled=busy or draft is None or not has_draft):
        if not any(p.equals(draft) for p in saved):
            saved.append(draft)
            st.session_state.selected_region_index = len(saved) - 1
            st.session_state.ui_roi_map_version += 1
            st.session_state.ui_roi_notice = 'محدوده ذخیره شد.'
            st.rerun()
    if discard_col.button('✕ حذف محدوده رسم‌شده', key='ui_roi_discard',
                          use_container_width=True, disabled=busy or not has_draft):
        st.session_state.last_drawn_polygon = None
        st.session_state.ui_roi_map_version += 1
        st.session_state.ui_roi_notice = 'محدوده رسم‌شده از نقشه حذف شد.'
        st.rerun()
    notice = st.session_state.pop('ui_roi_notice', None)
    if notice:
        st.success(notice)
    if saved:
        st.markdown('#### 📍 محدوده‌های ذخیره‌شده')
        for i, polygon in enumerate(list(saved)):
            info_col, delete_col = st.columns([5, 1])
            selected_badge = ('<span class="bcd-roi-selected">انتخاب‌شده</span>'
                              if i == st.session_state.selected_region_index else '')
            info_col.markdown(
                '<div class="bcd-roi-card" dir="rtl"><div class="bcd-roi-card-title">محدوده '
                + _roi_number(i + 1, 0) + selected_badge
                + '</div><div class="bcd-roi-area">مساحت: '
                + html.escape(_roi_format_area(polygon))
                + '</div><div class="bcd-roi-coordinates">مرکز محدوده (عرض، طول جغرافیایی): '
                + '<bdi dir="ltr">' + f'{polygon.centroid.y:.4f}, {polygon.centroid.x:.4f}'
                + '</bdi></div></div>',
                unsafe_allow_html=True,
            )
            if delete_col.button('🗑 حذف محدوده', key=f'ui_roi_delete_{version}_{i}',
                                 use_container_width=True, disabled=busy):
                removed = saved.pop(i)
                if draft is not None and draft.equals(removed):
                    st.session_state.last_drawn_polygon = None
                previous_index = st.session_state.selected_region_index
                if i < previous_index:
                    previous_index -= 1
                st.session_state.selected_region_index = min(previous_index, max(0, len(saved) - 1))
                st.session_state.ui_roi_map_version += 1
                st.session_state.ui_roi_notice = 'محدوده از فهرست و نقشه حذف شد.'
                st.rerun()
        selected = st.selectbox(
            '🎯 محدوده مورد استفاده در پردازش', range(len(saved)),
            index=st.session_state.selected_region_index,
            format_func=lambda i: 'محدوده ' + _roi_number(i + 1, 0),
            key=f'ui_roi_selector_{version}', disabled=busy,
        )
        if selected != st.session_state.selected_region_index:
            st.session_state.selected_region_index = selected
            st.session_state.ui_roi_map_version += 1
            st.rerun()
        selected_polygon = saved[selected]
    else:
        selected_polygon = draft
        if draft is not None:
            st.caption('محدوده رسم‌شده برای پردازش انتخاب شده است؛ برای نگه‌داشتن آن در فهرست، «ذخیره محدوده» را بزنید.')
    if selected_polygon is None:
        st.info('برای شروع، یک محدوده روی نقشه رسم کنید.')
    return selected_polygon


def display_thumbnails(thumbnails, valid_months=None):
    if not thumbnails:
        return
    
    mode = st.radio("شیوهٔ نمایش تصاویر", ["Side by Side", "Classification", "RGB"],
                    format_func=lambda value: {"Side by Side": "مقایسهٔ کنار هم",
                        "Classification": "نقشهٔ ساختمان‌ها", "RGB": "تصویر رنگ طبیعی"}[value],
                    horizontal=True)
    st.divider()
    
    if mode == "Side by Side":
        for i in range(0, len(thumbnails), 2):
            cols = st.columns(4)
            for j in range(2):
                idx = i + j
                if idx < len(thumbnails):
                    t = thumbnails[idx]
                    pct = (t['building_pixels'] / t['total_pixels']) * 100
                    suffix = " (تکمیل‌شده)" if t.get('gap_filled') else ""
                    cols[j*2].image(t['rgb_image'], caption=f"تصویر رنگ طبیعی · {t['month_name']}{suffix}")
                    # Add download button under RGB
                    if valid_months and t['month_name'] in valid_months:
                        image_path = valid_months[t['month_name']]
                        with _ui_private_output():
                            image_data = get_image_download_data(image_path, t['month_name'])
                        if image_data is None:
                            st.warning('فایل تصویر این ماه برای دریافت در دسترس نیست.')
                        if image_data:
                            cols[j*2].download_button(
                                label=f"⬇️ دریافت تصویر {t['month_name']}",
                                data=image_data,
                                file_name=f"sentinel2_{t['month_name']}_12bands.tif",
                                mime="image/tiff",
                                key=f"dl_sidebyside_{t['month_name']}"
                            )
                    cols[j*2+1].image(t['classification_image'], caption=f"ساختمان‌ها · {t['month_name']} · {pct:.1f}٪")
                    # Add download button under classification image (georeferenced, WGS84/EPSG:4326)
                    if valid_months and t['month_name'] in valid_months and t['month_name'] in st.session_state.probability_maps:
                        source_path = valid_months[t['month_name']]
                        prob_map = st.session_state.probability_maps[t['month_name']]
                        with _ui_private_output():
                            class_geotiff_data = get_classification_geotiff_wgs84(prob_map, source_path, t['month_name'])
                        if class_geotiff_data is None:
                            st.warning('آماده‌سازی فایل مکانی ساختمان‌های این ماه انجام نشد.')
                        if class_geotiff_data:
                            cols[j*2+1].download_button(
                                label=f"⬇️ دریافت تصویر {t['month_name']}",
                                data=class_geotiff_data,
                                file_name=f"classified_{t['month_name']}_wgs84.tif",
                                mime="image/tiff",
                                key=f"dl_class_sidebyside_{t['month_name']}"
                            )
    else:
        key = 'classification_image' if mode == "Classification" else 'rgb_image'
        for row in range((len(thumbnails) + 3) // 4):
            cols = st.columns(4)
            for c in range(4):
                idx = row * 4 + c
                if idx < len(thumbnails):
                    t = thumbnails[idx]
                    pct = (t['building_pixels'] / t['total_pixels']) * 100
                    cap = f"ساختمان‌ها · {t['month_name']} · {pct:.1f}٪" if mode == "Classification" else f"تصویر رنگ طبیعی · {t['month_name']}"
                    if t.get(key):
                        cols[c].image(t[key], caption=cap)
                        # Add download button under RGB images only
                        if mode == "RGB" and valid_months and t['month_name'] in valid_months:
                            image_path = valid_months[t['month_name']]
                            with _ui_private_output():
                                image_data = get_image_download_data(image_path, t['month_name'])
                            if image_data is None:
                                st.warning('فایل تصویر این ماه برای دریافت در دسترس نیست.')
                            if image_data:
                                cols[c].download_button(
                                    label="⬇️ دریافت تصویر",
                                    data=image_data,
                                    file_name=f"sentinel2_{t['month_name']}_12bands.tif",
                                    mime="image/tiff",
                                    key=f"dl_rgb_{t['month_name']}"
                                )
                        # Add download button under classification images only (georeferenced, WGS84/EPSG:4326)
                        if mode == "Classification" and valid_months and t['month_name'] in valid_months and t['month_name'] in st.session_state.probability_maps:
                            source_path = valid_months[t['month_name']]
                            prob_map = st.session_state.probability_maps[t['month_name']]
                            with _ui_private_output():
                                class_geotiff_data = get_classification_geotiff_wgs84(prob_map, source_path, t['month_name'])
                            if class_geotiff_data is None:
                                st.warning('آماده‌سازی فایل مکانی ساختمان‌های این ماه انجام نشد.')
                            if class_geotiff_data:
                                cols[c].download_button(
                                    label="⬇️ دریافت تصویر",
                                    data=class_geotiff_data,
                                    file_name=f"classified_{t['month_name']}_wgs84.tif",
                                    mime="image/tiff",
                                    key=f"dl_class_grid_{t['month_name']}"
                                )


def main():
    _ui_styles()
    _ui_header()
    tab1, tab2 = st.tabs(["🗺️ انتخاب محدوده و پردازش", "📊 شناسایی تغییرات و نتایج"])
    with tab1:
        main_classification_tab()
    with tab2:
        change_detection_tab()


def main_classification_tab():
       
    ee_ok, ee_msg = initialize_earth_engine()
    if not ee_ok:
        st.error("اتصال به سرویس تصاویر ماهواره‌ای برقرار نشد. تنظیمات موجود اتصال را بررسی کنید و دوباره تلاش کنید.")
        st.stop()
    st.sidebar.success("✓ سرویس تصاویر ماهواره‌ای آماده است")
    
    # Model
    model_path = "best_model_version_Unet++_v02_e8.pt"
    
    if not os.path.exists(model_path):
        with st.spinner("در حال آماده‌سازی مدل؛ لطفاً منتظر بمانید…"):
            with _ui_private_output():
                downloaded_model = download_model_from_gdrive("", model_path)
        if not downloaded_model:
            st.error("دریافت مدل انجام نشد. اتصال شبکه و دسترسی به فایل مدل را بررسی کنید.")
            st.stop()
    
    if not st.session_state.model_loaded:
        with st.spinner("در حال بارگذاری مدل…"):
            with _ui_private_output():
                model, device = load_model(model_path)
        if model:
            st.session_state.model = model
            st.session_state.device = device
            st.session_state.model_loaded = True
            st.sidebar.success("✓ مدل تحلیل آماده است")
        else:
            st.error("بارگذاری مدل انجام نشد. سازگاری فایل مدل و محیط اجرای اصلی را بررسی کنید.")
            st.stop()
    else:
        st.sidebar.success("✓ مدل تحلیل آماده است")

    nodata_pct = 0
    
    with st.sidebar.expander("🗂️ مدیریت داده‌های پردازش", expanded=False):
        st.caption("پاک‌کردن داده‌ها، نتایج و اطلاعات ادامهٔ پردازش جاری را از نشست حذف می‌کند.")
        # Cache Status
        st.header("🗂️ وضعیت ادامهٔ پردازش")
        
        cache_info = []
        if st.session_state.month_analysis_results:
            cache_info.append(f"📊 {len(st.session_state.month_analysis_results)} ماه بررسی شده")
        if st.session_state.downloaded_images:
            cache_info.append(f"📥 {len(st.session_state.downloaded_images)} تصویر دریافت شده")
        if st.session_state.processed_months:
            cache_info.append(f"🧠 {len(st.session_state.processed_months)} ماه پردازش شده")
        
        if cache_info:
            for info in cache_info:
                st.success(info)
        else:
            st.info("هنوز پردازشی ذخیره نشده است")
        
        if st.session_state.failed_downloads:
            st.warning(f"ماه‌های نیازمند بررسی دوباره: {', '.join(st.session_state.failed_downloads)}")
        
        # Processing status indicator
        if st.session_state.processing_in_progress:
            st.error("⏳ پردازش در حال انجام است")
        
        if st.button("🗑️ پاک‌کردن داده‌های پردازش", disabled=st.session_state.processing_in_progress):
            for key in ['processed_months', 'downloaded_images', 'classification_thumbnails', 
                        'valid_patches_mask', 'valid_months', 'current_temp_dir', 'month_analysis_results',
                        'failed_downloads', 'analysis_complete', 'download_complete',
                        'processing_params', 'processing_config', 'pdf_report',
                        'probability_maps', 'change_detection_result', 'change_timing_map']:
                if key in st.session_state:
                    if isinstance(st.session_state[key], dict):
                        st.session_state[key] = {}
                    elif isinstance(st.session_state[key], list):
                        st.session_state[key] = []
                    else:
                        st.session_state[key] = None
            st.session_state.processing_complete = False
            st.session_state.processing_in_progress = False
            st.rerun()

    # Stop processing button
    if st.session_state.processing_in_progress:
        if st.sidebar.button("⏹️ توقف پردازش", type="primary"):
            st.session_state.processing_in_progress = False
            st.session_state.processing_config = None
            st.warning("پردازش متوقف شد؛ امکان ادامه در فرصتی دیگر وجود دارد.")
            st.rerun()
    
    st.header("۱ · انتخاب محدودهٔ مورد مطالعه")
    selected_polygon = render_roi_selection()

    # Date
    st.header("۲ · تنظیم بازهٔ زمانی")
    c1, c2 = st.columns(2)
    start = c1.date_input("تاریخ آغاز (شامل این تاریخ)", value=date(2024, 1, 1), disabled=st.session_state.processing_in_progress)
    end = c2.date_input("تاریخ پایان (غیرشامل)", value=date(2025, 1, 1), disabled=st.session_state.processing_in_progress,
                        help="تاریخ‌ها میلادی هستند. ماه تاریخ پایان پردازش نمی‌شود؛ مثلاً با پایان 2024-06-01، آخرین ماه پردازش مه ۲۰۲۴ است.")
    
    if start >= end:
        st.error("تاریخ پایان باید پس از تاریخ آغاز باشد.")
        st.stop()
    
    months = (end.year - start.year) * 12 + (end.month - start.month)
    if months < 1:
        st.error("برای تحلیل ماهانه، تاریخ پایان را دست‌کم در ماه بعد از تاریخ آغاز انتخاب کنید.")
        st.stop()
    
    # Calculate first and last month names
    first_month = f"{start.year}-{start.month:02d}"
    last_year = start.year + (start.month - 1 + months - 1) // 12
    last_month_num = (start.month - 1 + months - 1) % 12 + 1
    last_month = f"{last_year}-{last_month_num:02d}"
    
    st.info(f"📅 **{months} ماه**؛ از **{first_month}** تا **{last_month}**. تاریخ پایان {end.strftime('%Y-%m-%d')} در بازه لحاظ نمی‌شود.")
    
    # Process
    st.header("۳ · اجرای پردازش")
    
    # Processing buttons
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_new = st.button(
            "▶ شروع پردازش", 
            type="primary", 
            disabled=st.session_state.processing_in_progress or selected_polygon is None
        )
    
    with col2:
        has_cache = bool(st.session_state.downloaded_images or st.session_state.month_analysis_results)
        resume_btn = st.button(
            "ادامهٔ پردازش قبلی", 
            disabled=not has_cache or st.session_state.processing_in_progress or (selected_polygon is None and st.session_state.processing_config is None)
        )
    
    with col3:
        has_failed = bool(st.session_state.failed_downloads)
        retry_btn = st.button(
            "تلاش دوباره برای موارد ناموفق", 
            disabled=not has_failed or st.session_state.processing_in_progress or (selected_polygon is None and st.session_state.processing_config is None)
        )
    
    # Determine if we should process
    should_process = False
    resume_mode = False
    
    if start_new:
        should_process = True
        resume_mode = False
        # Clear cache for fresh start
        st.session_state.month_analysis_results = {}
        st.session_state.analysis_complete = False
        st.session_state.download_complete = False
        st.session_state.processed_months = {}
        st.session_state.classification_thumbnails = []
        st.session_state.valid_patches_mask = None
        st.session_state.valid_months = {}
        st.session_state.pdf_report = None
        st.session_state.failed_downloads = []
        st.session_state.processing_complete = False
        st.session_state.probability_maps = {}
        st.session_state.change_detection_result = None
        
        # Store processing config
        st.session_state.processing_config = {
            'polygon_coords': list(selected_polygon.exterior.coords),
            'start_date': start.strftime('%Y-%m-%d'),
            'end_date': end.strftime('%Y-%m-%d'),
            'cloudy_pct': cloudy_pct,
            'nodata_pct': nodata_pct
        }
        st.session_state.processing_in_progress = True
    
    elif resume_btn:
        should_process = True
        resume_mode = True
        st.session_state.processing_in_progress = True
        
        # Use stored config or create new
        if st.session_state.processing_config is None:
            st.session_state.processing_config = {
                'polygon_coords': list(selected_polygon.exterior.coords),
                'start_date': start.strftime('%Y-%m-%d'),
                'end_date': end.strftime('%Y-%m-%d'),
                'cloudy_pct': cloudy_pct,
                'nodata_pct': nodata_pct
            }
    
    elif retry_btn:
        should_process = True
        resume_mode = True
        st.session_state.failed_downloads = []
        st.session_state.processing_in_progress = True
        
        # Use stored config or create new
        if st.session_state.processing_config is None:
            st.session_state.processing_config = {
                'polygon_coords': list(selected_polygon.exterior.coords),
                'start_date': start.strftime('%Y-%m-%d'),
                'end_date': end.strftime('%Y-%m-%d'),
                'cloudy_pct': cloudy_pct,
                'nodata_pct': nodata_pct
            }
    
    # Auto-continue if processing was in progress (handles page reruns)
    elif st.session_state.processing_in_progress and st.session_state.processing_config is not None:
        should_process = True
        resume_mode = True
        st.info("در حال ادامهٔ پردازش قبلی…")
    
    # Execute processing
    if should_process:
        config = st.session_state.processing_config
        
        if config is None:
            st.error("تنظیمات پردازش در دسترس نیست؛ محدوده و بازهٔ زمانی را دوباره انتخاب کنید.")
            st.session_state.processing_in_progress = False
            st.stop()
        
        # Create polygon from stored coords
        poly = Polygon(config['polygon_coords'])
        aoi = ee.Geometry.Polygon([config['polygon_coords']])
        
        try:
            processing_status = st.status("در حال دریافت تصاویر و تحلیل ساختمان‌ها…", expanded=False)
            progress_slot = st.empty()
            stage_slot = st.empty()
            st.caption("نوار، پیشرفت مرحلهٔ جاری را نشان می‌دهد؛ با شروع مرحلهٔ بعد از نو محاسبه می‌شود.")
            with st.spinner("پردازش در حال انجام است؛ زمان اجرا به محدوده و تعداد ماه‌ها بستگی دارد."):
                with _ui_processing_feedback(progress_slot, stage_slot) as feedback:
                    with _ui_private_output():
                        thumbs = process_timeseries(
                            aoi, 
                            config['start_date'], 
                            config['end_date'],
                            st.session_state.model, 
                            st.session_state.device,
                            config['cloudy_pct'], 
                            10, 
                            config['nodata_pct'], 
                            resume=resume_mode
                        )
            feedback.finish(bool(thumbs))
            if thumbs:
                processing_status.update(label="پردازش با موفقیت انجام شد", state="complete")
            else:
                processing_status.update(label="پردازش بدون نتیجه پایان یافت", state="error")
                st.error("تصویر قابل استفاده‌ای تولید نشد. دسترسی به تصاویر و بازهٔ زمانی را بررسی کنید؛ امکان ادامهٔ پردازش قبلی وجود دارد.")
            
            if thumbs:
                st.session_state.classification_thumbnails = thumbs
                st.session_state.processing_complete = True
            
            # Processing finished
            st.session_state.processing_in_progress = False
            
        except Exception as e:
            st.error("پردازش کامل نشد. اتصال شبکه و دسترسی به داده‌ها را بررسی کنید؛ سپس از گزینهٔ ادامهٔ پردازش استفاده کنید.")
            if 'progress_slot' in locals():
                progress_slot.empty()
            if 'stage_slot' in locals():
                stage_slot.warning("پردازش متوقف شد؛ امکان ادامه یا تلاش دوباره وجود دارد.")
            processing_status.update(label="پردازش کامل نشد؛ امکان تلاش دوباره وجود دارد", state="error")
            st.session_state.processing_in_progress = False
    
    # Display Results
    if st.session_state.processing_complete and st.session_state.classification_thumbnails:
        st.divider()
        st.header("۴ · تصاویر و نتایج پردازش")
        _ui_classification_summary()
        display_thumbnails(
            st.session_state.classification_thumbnails,
            valid_months=st.session_state.valid_months
        )
        
        # Info about change detection tab
        if st.session_state.probability_maps:
            st.success(f"{len(st.session_state.probability_maps)} ماه برای بررسی تغییرات آماده است. در زبانهٔ «شناسایی تغییرات و نتایج»، تنظیمات را بررسی کنید و تحلیل تغییرات را اجرا کنید.")


def display_interactive_map(first_image_path, last_image_path, first_class, last_class, 
                            change_mask, first_month, last_month, crop_bounds, original_size):
    """Display interactive Folium map with all layers - matching old app style"""
    import folium
    from folium import plugins
    import streamlit.components.v1 as components
    import tempfile
    import base64
    from rasterio.warp import calculate_default_transform, reproject, Resampling
    
    # Extract years from month names for legend
    first_year = first_month.split('-')[0] if first_month else "N/A"
    last_year = last_month.split('-')[0] if last_month else "N/A"
    
    st.info("""
    لایه‌های نقشه را از پنل بالای سمت راست روشن یا خاموش کنید. برای مشاهده بزرگ‌تر،
    دکمه تمام‌صفحه در سمت چپ نقشه را بزنید.
    رنگ سبز نشان‌دهنده ساختمان‌های ابتدای دوره، قرمز ساختمان‌های پایان دوره و آبی تغییرات شناسایی‌شده است.
    نمایش نقشه پایه به اینترنت نیاز دارد؛ لایه‌های نتایج در نقشه تعبیه شده‌اند.
    """)
    
    try:
        # Get georeferencing info from first image
        if not first_image_path or not os.path.exists(first_image_path):
            st.warning("نمایش نقشه ممکن نیست؛ تصویر مرجع در دسترس نیست.")
            return
        
        with rasterio.open(first_image_path) as src:
            utm_crs = src.crs
            utm_transform = src.transform
            utm_bounds = src.bounds
            utm_height = src.height
            utm_width = src.width
            
            # Calculate center for map
            center_x = (utm_bounds.left + utm_bounds.right) / 2
            center_y = (utm_bounds.bottom + utm_bounds.top) / 2
        
        # Reproject center to WGS84
        from rasterio.warp import transform as rio_transform
        center_lon, center_lat = rio_transform(utm_crs, 'EPSG:4326', [center_x], [center_y])
        center = [center_lat[0], center_lon[0]]
        
        temp_dir = tempfile.mkdtemp()
        dst_crs = 'EPSG:4326'
        
        # Variables to store reprojected paths and target transform
        target_transform = None
        target_width = None
        target_height = None
        target_bounds = None
        
        before_class_wgs84_path = None
        after_class_wgs84_path = None
        change_mask_wgs84_path = None
        before_rgb_wgs84_path = None
        after_rgb_wgs84_path = None
        
        # Helper function to reproject single band data
        def reproject_to_wgs84(data, data_name, dtype='uint8'):
            nonlocal target_transform, target_width, target_height, target_bounds
            
            utm_path = os.path.join(temp_dir, f"{data_name}_utm.tif")
            wgs84_path = os.path.join(temp_dir, f"{data_name}_wgs84.tif")
            
            # Save as UTM GeoTIFF
            with rasterio.open(
                utm_path, 'w', driver='GTiff',
                height=data.shape[0], width=data.shape[1],
                count=1, dtype=dtype, crs=utm_crs, transform=utm_transform
            ) as dst:
                dst.write(data.astype(dtype), 1)
            
            # Reproject to WGS84
            with rasterio.open(utm_path) as src_utm:
                if target_transform is None:
                    # Calculate target transform once
                    target_transform, target_width, target_height = calculate_default_transform(
                        src_utm.crs, dst_crs, src_utm.width, src_utm.height, *src_utm.bounds
                    )
                
                dst_kwargs = src_utm.meta.copy()
                dst_kwargs.update({
                    'crs': dst_crs,
                    'transform': target_transform,
                    'width': target_width,
                    'height': target_height
                })
                
                with rasterio.open(wgs84_path, 'w', **dst_kwargs) as dst_wgs:
                    reproject(
                        source=rasterio.band(src_utm, 1),
                        destination=rasterio.band(dst_wgs, 1),
                        src_transform=src_utm.transform,
                        src_crs=src_utm.crs,
                        dst_transform=target_transform,
                        dst_crs=dst_crs,
                        resampling=Resampling.nearest
                    )
                    if target_bounds is None:
                        target_bounds = dst_wgs.bounds
            
            return wgs84_path
        
        # Helper function to reproject RGB data
        def reproject_rgb_to_wgs84(rgb_data, data_name):
            nonlocal target_transform, target_width, target_height, target_bounds
            
            utm_path = os.path.join(temp_dir, f"{data_name}_utm.tif")
            wgs84_path = os.path.join(temp_dir, f"{data_name}_wgs84.tif")
            
            # Save as UTM GeoTIFF (3 bands)
            with rasterio.open(
                utm_path, 'w', driver='GTiff',
                height=rgb_data.shape[0], width=rgb_data.shape[1],
                count=3, dtype='uint8', crs=utm_crs, transform=utm_transform
            ) as dst:
                for i in range(3):
                    dst.write(rgb_data[:, :, i], i + 1)
            
            # Reproject to WGS84
            with rasterio.open(utm_path) as src_utm:
                if target_transform is None:
                    target_transform, target_width, target_height = calculate_default_transform(
                        src_utm.crs, dst_crs, src_utm.width, src_utm.height, *src_utm.bounds
                    )
                
                dst_kwargs = src_utm.meta.copy()
                dst_kwargs.update({
                    'crs': dst_crs,
                    'transform': target_transform,
                    'width': target_width,
                    'height': target_height
                })
                
                with rasterio.open(wgs84_path, 'w', **dst_kwargs) as dst_wgs:
                    for i in range(1, 4):
                        reproject(
                            source=rasterio.band(src_utm, i),
                            destination=rasterio.band(dst_wgs, i),
                            src_transform=src_utm.transform,
                            src_crs=src_utm.crs,
                            dst_transform=target_transform,
                            dst_crs=dst_crs,
                            resampling=Resampling.bilinear
                        )
                    if target_bounds is None:
                        target_bounds = dst_wgs.bounds
            
            return wgs84_path
        
        # Helper function to convert raster to Folium overlay
        def raster_to_folium_overlay(raster_path, colormap='viridis', opacity=0.7, 
                                     is_binary=False, is_change_mask=False, is_rgb=False):
            with rasterio.open(raster_path) as src:
                bounds = src.bounds
                bounds_latlon = [[bounds.bottom, bounds.left], [bounds.top, bounds.right]]
                
                if is_rgb and src.count >= 3:
                    # RGB image
                    rgb_data = src.read([1, 2, 3])
                    img_array = np.transpose(rgb_data, (1, 2, 0))
                    pil_img = Image.fromarray(img_array.astype(np.uint8))
                elif is_binary:
                    # Binary classification mask
                    data = src.read(1)
                    rgba_array = np.zeros((data.shape[0], data.shape[1], 4), dtype=np.uint8)
                    mask_val = data > 0
                    if colormap == 'Greens':
                        rgba_array[mask_val, 0:3] = [0, 255, 0]  # Green
                    elif colormap == 'Reds':
                        rgba_array[mask_val, 0:3] = [255, 0, 0]  # Red
                    rgba_array[mask_val, 3] = 180  # Alpha
                    pil_img = Image.fromarray(rgba_array, 'RGBA')
                elif is_change_mask:
                    # Change detection mask - DARK BLUE for better contrast
                    data = src.read(1)
                    rgba_array = np.zeros((data.shape[0], data.shape[1], 4), dtype=np.uint8)
                    mask_val = data > 0
                    rgba_array[mask_val, 0:3] = [0, 0, 180]  # Dark blue RGB
                    rgba_array[mask_val, 3] = 220  # Higher opacity for visibility
                    pil_img = Image.fromarray(rgba_array, 'RGBA')
                else:
                    # Single band with colormap
                    data = src.read(1)
                    import matplotlib.cm as cm
                    data_min, data_max = np.nanmin(data), np.nanmax(data)
                    if data_max > data_min:
                        data_norm = (data - data_min) / (data_max - data_min)
                    else:
                        data_norm = np.zeros_like(data)
                    cmap_func = cm.get_cmap(colormap)
                    img_array = cmap_func(data_norm)
                    img_array = (img_array[:, :, :3] * 255).astype(np.uint8)
                    pil_img = Image.fromarray(img_array)
                
                img_buffer = BytesIO()
                pil_img.save(img_buffer, format='PNG')
                img_str = base64.b64encode(img_buffer.getvalue()).decode()
                return f"data:image/png;base64,{img_str}", bounds_latlon
        
        # Reproject classification masks
        if first_class is not None:
            first_class_binary = (first_class > 0).astype(np.uint8)
            before_class_wgs84_path = reproject_to_wgs84(first_class_binary, f"before_class_{first_month}")
        
        if last_class is not None:
            last_class_binary = (last_class > 0).astype(np.uint8)
            after_class_wgs84_path = reproject_to_wgs84(last_class_binary, f"after_class_{last_month}")
        
        # Reproject change mask
        if change_mask is not None:
            change_mask_wgs84_path = reproject_to_wgs84(change_mask.astype(np.uint8), "change_mask")
        
        # Generate and reproject RGB images
        first_rgb = generate_rgb_from_sentinel(first_image_path)
        last_rgb = generate_rgb_from_sentinel(last_image_path) if last_image_path else None
        
        if first_rgb is not None:
            before_rgb_wgs84_path = reproject_rgb_to_wgs84(first_rgb, f"before_rgb_{first_month}")
        
        if last_rgb is not None:
            after_rgb_wgs84_path = reproject_rgb_to_wgs84(last_rgb, f"after_rgb_{last_month}")
        
        # Calculate bounds for map initialization (prevents reset on internet loss)
        if target_bounds:
            map_bounds = [[target_bounds.bottom, target_bounds.left], 
                         [target_bounds.top, target_bounds.right]]
            # Calculate appropriate zoom level based on bounds
            lat_diff = target_bounds.top - target_bounds.bottom
            lon_diff = target_bounds.right - target_bounds.left
            max_diff = max(lat_diff, lon_diff)
            # Approximate zoom level calculation
            if max_diff > 1:
                zoom_level = 8
            elif max_diff > 0.5:
                zoom_level = 10
            elif max_diff > 0.1:
                zoom_level = 12
            elif max_diff > 0.05:
                zoom_level = 14
            else:
                zoom_level = 15
        else:
            map_bounds = None
            zoom_level = 15
        
        # Create Folium map with explicit bounds to prevent reset
        m = folium.Map(
            location=center, 
            zoom_start=zoom_level, 
            tiles=None,
            # These options help stabilize the map
            prefer_canvas=True,
            zoom_control=True,
            scrollWheelZoom=True,
            dragging=True
        )
        
        # Add fullscreen control
        plugins.Fullscreen(
            position='topleft',
            title='نمایش تمام‌صفحه',
            title_cancel='خروج از نمایش تمام‌صفحه',
            force_separate_button=True
        ).add_to(m)
        
        # BASE LAYERS - mutually exclusive background layers
        # Google Satellite with year in name
        folium.TileLayer(
            tiles='https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
            attr='Google Satellite',
            name=f'تصویر ماهواره‌ای گوگل ({last_year})',
            overlay=False,
            control=True
        ).add_to(m)
        
        # Google Maps
        folium.TileLayer(
            tiles='https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}',
            attr='Google Maps',
            name='نقشه خیابان‌های گوگل',
            overlay=False,
            control=True
        ).add_to(m)
        
        # OpenStreetMap
        folium.TileLayer(
            tiles='OpenStreetMap',
            name='نقشه باز شهری',
            overlay=False,
            control=True
        ).add_to(m)
        
        # OVERLAY LAYERS - stack on top of base layers
        # Sentinel RGB layers
        if before_rgb_wgs84_path:
            try:
                img_data, bounds = raster_to_folium_overlay(before_rgb_wgs84_path, is_rgb=True)
                folium.raster_layers.ImageOverlay(
                    image=img_data,
                    bounds=bounds,
                    opacity=0.8,
                    name=f"تصویر رنگی ابتدای دوره ({first_month})",
                    overlay=True,
                    control=True,
                    show=False
                ).add_to(m)
            except Exception as e:
                st.warning("لایه تصویر رنگی ابتدای دوره نمایش داده نشد.")
        
        if after_rgb_wgs84_path:
            try:
                img_data, bounds = raster_to_folium_overlay(after_rgb_wgs84_path, is_rgb=True)
                folium.raster_layers.ImageOverlay(
                    image=img_data,
                    bounds=bounds,
                    opacity=0.8,
                    name=f"تصویر رنگی پایان دوره ({last_month})",
                    overlay=True,
                    control=True,
                    show=False
                ).add_to(m)
            except Exception as e:
                st.warning("لایه تصویر رنگی پایان دوره نمایش داده نشد.")
        
        # Classification layers
        if before_class_wgs84_path:
            try:
                img_data, bounds = raster_to_folium_overlay(
                    before_class_wgs84_path, colormap='Greens', is_binary=True
                )
                folium.raster_layers.ImageOverlay(
                    image=img_data,
                    bounds=bounds,
                    opacity=0.7,
                    name=f"ساختمان‌های ابتدای دوره ({first_month}) ـ سبز",
                    overlay=True,
                    control=True,
                    show=True
                ).add_to(m)
            except Exception as e:
                st.warning("لایه ساختمان‌های ابتدای دوره نمایش داده نشد.")
        
        if after_class_wgs84_path:
            try:
                img_data, bounds = raster_to_folium_overlay(
                    after_class_wgs84_path, colormap='Reds', is_binary=True
                )
                folium.raster_layers.ImageOverlay(
                    image=img_data,
                    bounds=bounds,
                    opacity=0.7,
                    name=f"ساختمان‌های پایان دوره ({last_month}) ـ قرمز",
                    overlay=True,
                    control=True,
                    show=True
                ).add_to(m)
            except Exception as e:
                st.warning("لایه ساختمان‌های پایان دوره نمایش داده نشد.")
        
        # Change detection mask (top overlay) - DARK BLUE
        if change_mask_wgs84_path:
            try:
                img_data, bounds = raster_to_folium_overlay(
                    change_mask_wgs84_path, is_change_mask=True
                )
                folium.raster_layers.ImageOverlay(
                    image=img_data,
                    bounds=bounds,
                    opacity=0.8,
                    name=f"تغییرات شناسایی‌شده ({first_month} تا {last_month}) ـ آبی",
                    overlay=True,
                    control=True,
                    show=True
                ).add_to(m)
            except Exception as e:
                st.warning("لایه تغییرات شناسایی‌شده نمایش داده نشد.")
        
        # Fit map to bounds and set max bounds to prevent excessive panning
        if target_bounds:
            m.fit_bounds([[target_bounds.bottom, target_bounds.left], 
                         [target_bounds.top, target_bounds.right]])
            # Add a slight padding to max bounds
            padding = 0.01  # degrees
            m.options['maxBounds'] = [
                [target_bounds.bottom - padding, target_bounds.left - padding],
                [target_bounds.top + padding, target_bounds.right + padding]
            ]
        
        # Add layer control
        folium.LayerControl(position='topright', collapsed=False).add_to(m)
        
        # Add custom JavaScript to prevent map reset on tile load errors
        custom_js = f"""
        <script>
        document.addEventListener('DOMContentLoaded', function() {{
            // Store initial view
            var initialCenter = [{center[0]}, {center[1]}];
            var initialZoom = {zoom_level};
            
            // Find the map object
            setTimeout(function() {{
                var maps = document.querySelectorAll('.folium-map');
                maps.forEach(function(mapEl) {{
                    if (mapEl._leaflet_map) {{
                        var map = mapEl._leaflet_map;
                        
                        // Prevent tile errors from affecting map state
                        map.on('tileerror', function(e) {{
                            console.log('Tile error (ignored):', e);
                        }});
                        
                        // Store current view on every move
                        var lastCenter = map.getCenter();
                        var lastZoom = map.getZoom();
                        
                        map.on('moveend', function() {{
                            lastCenter = map.getCenter();
                            lastZoom = map.getZoom();
                        }});
                    }}
                }});
            }}, 1000);
        }});
        </script>
        """
        m.get_root().html.add_child(folium.Element(custom_js))
        
        # Presentation only: Persian controls, keeping the map's geographic direction LTR.
        m.get_root().header.add_child(folium.Element("<style>" + _fa_font_css() + """
        html, body, .folium-map { direction: ltr; }
        .leaflet-control-layers, .leaflet-control-attribution {
            font-family: var(--bcd-font);
        }
        .leaflet-control-layers { direction: rtl; text-align: right; line-height: 1.9; font-size: 17px; }
        .leaflet-control-layers label { text-align: right; }
        </style>"""))
        m.get_root().html.add_child(folium.Element("""
        <script>
        document.addEventListener('DOMContentLoaded', function () {
            document.querySelectorAll('.leaflet-control-zoom-in').forEach(function (el) {
                el.title = 'بزرگ‌نمایی'; el.setAttribute('aria-label', 'بزرگ‌نمایی');
            });
            document.querySelectorAll('.leaflet-control-zoom-out').forEach(function (el) {
                el.title = 'کوچک‌نمایی'; el.setAttribute('aria-label', 'کوچک‌نمایی');
            });
        });
        </script>
        """))
        # Display the map using components.html
        map_html = m.get_root().render()
        components.html(map_html, height=700)
        
        st.caption(f"""
        راهنمای لایه‌ها: سبز، ساختمان‌های ابتدای دوره ({first_month})؛
        قرمز، ساختمان‌های پایان دوره ({last_month})؛ آبی، ساختمان‌های جدید شناسایی‌شده.
        تصاویر نقشه پایه ممکن است هم‌زمان با دوره تحلیل نباشند.
        برای نمایش نقشه پایه به اینترنت نیاز است؛ لایه‌های نتایج به‌صورت تعبیه‌شده نمایش داده می‌شوند.
        """)
        
    except Exception as e:
        st.error("نمایش نقشه نتایج با خطا روبه‌رو شد؛ تصاویر و دریافت فایل‌های خروجی را بررسی کنید.")


def change_detection_tab():
    """Change Detection Analysis Tab"""
    st.title("🔍 شناسایی ساخت‌وسازهای جدید")
    
    # Check if we have probability maps
    if not st.session_state.probability_maps:
        st.warning("هنوز تصویری برای تحلیل آماده نیست. ابتدا محدوده و بازهٔ زمانی را در زبانهٔ «انتخاب محدوده و پردازش» انتخاب و پردازش کنید.")
        st.info("پس از پایان پردازش، تنظیمات تحلیل و نتایج تغییرات در این بخش در دسترس خواهند بود.")
        return
    
    n_months = len(st.session_state.probability_maps)
    sorted_months = sorted(st.session_state.probability_maps.keys())
    
    st.success(f"✅ **{n_months} ماه** برای تحلیل آماده است؛ از **{sorted_months[0]}** تا **{sorted_months[-1]}**.")
    
    # =================================================================
    # PARAMETERS SECTION
    # =================================================================
    st.header("⚙️ تنظیمات شناسایی تغییرات")
    
    # Algorithm explanation
    with st.expander("ℹ️ راهنمای معیارهای شناسایی تغییرات", expanded=False):
        st.markdown("""
        ساخت‌وساز جدید زمانی ثبت می‌شود که یک پیکسل:

        - در آغاز دوره غیرساختمان و در پایان دوره ساختمان باشد.
        - تنها یک بار از غیرساختمان به ساختمان تغییر کند و بازگشت وضعیت نداشته باشد.
        - پیش و پس از تغییر، حداقل تداوم تعیین‌شده را رعایت کند.

        مدت تداوم بر اساس تصاویر ماهانهٔ موجود محاسبه می‌شود. آستانه‌ها و مدت‌ها را متناسب با تحلیل خود تعیین کنید.
        """)
    
    # Parameters in two columns with text inputs
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 آستانه‌های احتمال")
        non_building_thr = st.text_input(
            "آستانهٔ غیرساختمان",
            value="0.1",
            help="حد احتمال غیرساختمان، از صفر تا ۰٫۵. در محاسبه، مقدار کمتر یا مساوی این حد برای آغاز دوره پذیرفته می‌شود.",
            key="cd_non_building_thr"
        )
        building_thr = st.text_input(
            "آستانهٔ ساختمان",
            value="0.9",
            help="حد احتمال ساختمان، از ۰٫۵ تا یک. در محاسبه، مقدار بیشتر یا مساوی این حد برای پایان دوره پذیرفته می‌شود.",
            key="cd_building_thr"
        )
    
    with col2:
        st.subheader("⏱️ حداقل تداوم وضعیت")
        min_non_building = st.text_input(
            "حداقل تداوم غیرساختمان (ماه)",
            value="2",
            help="حداقل تعداد تصاویر ماهانهٔ پیش از تغییر که باید وضعیت غیرساختمان داشته باشند.",
            key="cd_min_non_building"
        )
        min_building = st.text_input(
            "حداقل تداوم ساختمان (ماه)",
            value="2",
            help="حداقل تعداد تصاویر ماهانهٔ پس از تغییر که باید وضعیت ساختمان داشته باشند.",
            key="cd_min_building"
        )
    
    # Validate inputs
    try:
        non_building_thr_val = float(non_building_thr)
        building_thr_val = float(building_thr)
        min_non_building_val = int(min_non_building)
        min_building_val = int(min_building)
        
        # Validation checks
        errors = []
        if not (0.0 <= non_building_thr_val <= 0.5):
            errors.append("آستانهٔ غیرساختمان باید بین صفر و ۰٫۵ باشد.")
        if not (0.5 <= building_thr_val <= 1.0):
            errors.append("آستانهٔ ساختمان باید بین ۰٫۵ و یک باشد.")
        if min_non_building_val < 1:
            errors.append("حداقل تداوم غیرساختمان باید یک ماه یا بیشتر باشد.")
        if min_building_val < 1:
            errors.append("حداقل تداوم ساختمان باید یک ماه یا بیشتر باشد.")
        if min_non_building_val + min_building_val > n_months:
            errors.append(f"مجموع مدت تداوم ({min_non_building_val + min_building_val} ماه) از تعداد ماه‌های موجود ({n_months}) بیشتر است.")
        
        if errors:
            for err in errors:
                st.error(f"❌ {err}")
            params_valid = False
        else:
            params_valid = True
            st.info(f"تنظیمات تحلیل: آستانهٔ غیرساختمان {non_building_thr_val}، آستانهٔ ساختمان {building_thr_val}؛ حداقل تداوم پیش از تغییر {min_non_building_val} و پس از تغییر {min_building_val} ماه.")
    
    except ValueError as e:
        st.error(f"مقدار پارامتر معتبر نیست. آستانه‌ها را به‌صورت عدد اعشاری و مدت‌ها را به‌صورت عدد صحیح وارد کنید.")
        params_valid = False
    
    # =================================================================
    # RUN CHANGE DETECTION
    # =================================================================
    st.divider()
    
    if params_valid:
        if st.button("🔍 اجرای تحلیل تغییرات", type="primary", use_container_width=True):
            with st.spinner("در حال شناسایی تغییرات ساختمان‌ها در طول زمان…"):
                # Run change detection
                change_mask, timing_map, stats = analyze_building_transition(
                    st.session_state.probability_maps,
                    non_building_thr=non_building_thr_val,
                    building_thr=building_thr_val,
                    non_building_duration=min_non_building_val,
                    building_duration=min_building_val
                )
                
                if change_mask is not None:
                    st.session_state.change_detection_result = {
                        'mask': change_mask,
                        'timing_map': timing_map,
                        'stats': stats,
                        'params': {
                            'non_building_thr': non_building_thr_val,
                            'building_thr': building_thr_val,
                            'min_non_building': min_non_building_val,
                            'min_building': min_building_val
                        }
                    }
                    st.success("شناسایی تغییرات با موفقیت انجام شد.")
                    st.rerun()
                else:
                    st.error("تحلیل تغییرات انجام نشد. تعداد ماه‌های موجود و تنظیمات تداوم را بررسی کنید.")
    
    # =================================================================
    # DISPLAY RESULTS
    # =================================================================
    if st.session_state.change_detection_result:
        result = st.session_state.change_detection_result
        change_mask = result['mask']
        stats = result['stats']
        params = result['params']
        
        st.divider()
        st.header("📈 نتایج شناسایی تغییرات")
        
        # Statistics
        with st.container(key="ui_change_result_metrics"):
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("پیکسل‌های تغییرکرده", _roi_number(stats['change_pixels'], 0))
            col2.metric("کل پیکسل‌های معتبر", _roi_number(stats['total_pixels'], 0))
            col3.metric("درصد تغییرات", _roi_number(stats['change_percentage'], 2) + '٪')
            col4.metric("ماه‌های تحلیل‌شده", _roi_number(stats['n_months'], 0))
        
        st.info(f"📅 دورهٔ نتایج: **{stats['first_month']}** تا **{stats['last_month']}**")
        
        # Display transition statistics by month
        transition_by_month = stats.get('transition_by_month', {})
        if transition_by_month:
            with st.expander("📊 تعداد پیکسل‌های تغییرکرده در هر ماه", expanded=False):
                for month, count in transition_by_month.items():
                    if count > 0:
                        st.write(f"  • **{month}**: {count:,} پیکسل تغییرکرده")
        
        # =================================================================
        # VISUALIZATION
        # =================================================================
        st.subheader("🖼️ مقایسهٔ تصاویر و نقشهٔ تغییرات")
        
        # Get first and last month images
        first_month = stats['first_month']
        last_month = stats['last_month']
        
        first_image_path = st.session_state.valid_months.get(first_month)
        last_image_path = st.session_state.valid_months.get(last_month)
        
        # Get valid patch bounds for cropping
        valid_mask = st.session_state.valid_patches_mask
        original_size = change_mask.shape
        crop_bounds = get_valid_patch_bounds(valid_mask, PATCH_SIZE, original_size)
        
        # Generate RGB images
        first_rgb = generate_rgb_from_sentinel(first_image_path) if first_image_path else None
        last_rgb = generate_rgb_from_sentinel(last_image_path) if last_image_path else None
        
        # Get first and last classification masks
        first_prob = st.session_state.probability_maps.get(first_month)
        last_prob = st.session_state.probability_maps.get(last_month)
        first_class = (first_prob > 0.5).astype(np.uint8) * 255 if first_prob is not None else None
        last_class = (last_prob > 0.5).astype(np.uint8) * 255 if last_prob is not None else None
        
        if first_rgb is not None and last_rgb is not None and crop_bounds is not None:
            row_start, row_end, col_start, col_end = crop_bounds
            
            # Crop images to valid area
            first_rgb_cropped = first_rgb[row_start:row_end, col_start:col_end, :]
            last_rgb_cropped = last_rgb[row_start:row_end, col_start:col_end, :]
            change_mask_cropped = change_mask[row_start:row_end, col_start:col_end]
            first_class_cropped = first_class[row_start:row_end, col_start:col_end] if first_class is not None else None
            last_class_cropped = last_class[row_start:row_end, col_start:col_end] if last_class is not None else None
            
            _ui_comparison_panel(
                first_rgb_cropped, last_rgb_cropped, change_mask_cropped,
                first_class_cropped, last_class_cropped, first_month, last_month, stats
            )

            # =================================================================
            # DOWNLOAD SECTION
            # =================================================================
            st.subheader("⬇️ دریافت خروجی‌ها")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Save change mask as GeoTIFF with coordinates
                if first_image_path and os.path.exists(first_image_path):
                    try:
                        with rasterio.open(first_image_path) as src:
                            # Get the transform and CRS from the original image
                            out_meta = src.meta.copy()
                            out_meta.update({
                                'count': 1,
                                'dtype': 'uint8',
                                'height': change_mask.shape[0],
                                'width': change_mask.shape[1]
                            })
                            
                            # Create GeoTIFF in memory
                            geotiff_buffer = BytesIO()
                            with rasterio.open(geotiff_buffer, 'w', **out_meta) as dst:
                                dst.write(change_mask.astype(np.uint8), 1)
                            
                            geotiff_buffer.seek(0)
                            st.download_button(
                                label="📥 دریافت نقشهٔ تغییرات (GeoTIFF)",
                                data=geotiff_buffer.getvalue(),
                                file_name=f"change_detection_{first_month}_to_{last_month}.tif",
                                mime="image/tiff"
                            )
                    except Exception as e:
                        st.error("آماده‌سازی فایل مکانی انجام نشد؛ نسخهٔ تصویری برای دریافت ارائه می‌شود.")
                        # Fallback to PNG
                        change_img = Image.fromarray((change_mask_cropped * 255).astype(np.uint8))
                        buf = BytesIO()
                        change_img.save(buf, format='PNG')
                        buf.seek(0)
                        st.download_button(
                            label="📥 دریافت نقشهٔ تغییرات (PNG)",
                            data=buf.getvalue(),
                            file_name=f"change_detection_{first_month}_to_{last_month}.png",
                            mime="image/png"
                        )
            
            with col2:
                # Download cropped change mask as PNG for quick viewing
                change_img = Image.fromarray((change_mask_cropped * 255).astype(np.uint8))
                buf = BytesIO()
                change_img.save(buf, format='PNG')
                buf.seek(0)
                st.download_button(
                    label="📥 دریافت پیش‌نمایش برش‌خورده (PNG)",
                    data=buf.getvalue(),
                    file_name=f"change_preview_{first_month}_to_{last_month}.png",
                    mime="image/png"
                )
            
            with col3:
                # Save parameters and stats as text
                report_text = f"""Change Detection Report
================================
Time Range: {first_month} to {last_month}
Months Analyzed: {stats['n_months']}

Parameters:
- Non-building threshold: {params['non_building_thr']}
- Building threshold: {params['building_thr']}
- Min non-building duration: {params['min_non_building']} months
- Min building duration: {params['min_building']} months

Results:
- Change pixels: {stats['change_pixels']:,}
- Total valid pixels: {stats['total_pixels']:,}
- Change rate: {stats['change_percentage']:.4f}%
"""
                st.download_button(
                    label="📄 دریافت گزارش (TXT)",
                    data=report_text,
                    file_name=f"change_detection_report_{first_month}_to_{last_month}.txt",
                    mime="text/plain"
                )
            
            # =================================================================
            # INTERACTIVE MAP
            # =================================================================
            st.divider()
            st.subheader("🗺️ نقشهٔ تعاملی تغییرات")
            
            display_interactive_map(
                first_image_path, last_image_path,
                first_class, last_class, change_mask,
                first_month, last_month, crop_bounds, original_size
            )
        
        else:
            st.error("نمایش نتایج ممکن نیست؛ تصویر رنگ طبیعی یا محدودهٔ معتبر تصویر در دسترس نیست.")


