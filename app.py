"""Streamlit entry point for the modular application."""
from building_change.config import load_local_environment

load_local_environment()

from building_change.dependencies import st

st.set_page_config(
    layout="wide",
    page_title="پایش تغییرات ساختمان‌ها",
    page_icon="🛰️",
)

from building_change.session import initialize_session
from building_change.ui import main

initialize_session()
main()
