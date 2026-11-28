"""Initialize the original Streamlit session defaults."""
from .dependencies import st

def initialize_session():
    # =============================================================================
    # Session State Initialization
    # =============================================================================
    if 'drawn_polygons' not in st.session_state:
        st.session_state.drawn_polygons = []
    if 'last_drawn_polygon' not in st.session_state:
        st.session_state.last_drawn_polygon = None
    if 'ee_initialized' not in st.session_state:
        st.session_state.ee_initialized = False
    if 'model_loaded' not in st.session_state:
        st.session_state.model_loaded = False
    if 'model' not in st.session_state:
        st.session_state.model = None
    if 'device' not in st.session_state:
        st.session_state.device = None
    if 'classification_thumbnails' not in st.session_state:
        st.session_state.classification_thumbnails = []
    if 'processing_complete' not in st.session_state:
        st.session_state.processing_complete = False
    if 'processed_months' not in st.session_state:
        st.session_state.processed_months = {}
    if 'current_temp_dir' not in st.session_state:
        st.session_state.current_temp_dir = None
    if 'downloaded_images' not in st.session_state:
        st.session_state.downloaded_images = {}
    if 'valid_patches_mask' not in st.session_state:
        st.session_state.valid_patches_mask = None
    if 'valid_months' not in st.session_state:
        st.session_state.valid_months = {}
    if 'pdf_report' not in st.session_state:
        st.session_state.pdf_report = None
    # For resume capability
    if 'month_analysis_results' not in st.session_state:
        st.session_state.month_analysis_results = {}
    if 'failed_downloads' not in st.session_state:
        st.session_state.failed_downloads = []
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'download_complete' not in st.session_state:
        st.session_state.download_complete = False
    if 'cloud_free_collection' not in st.session_state:
        st.session_state.cloud_free_collection = None
    if 'processing_params' not in st.session_state:
        st.session_state.processing_params = None
    # NEW: For robust processing and region selection
    if 'selected_region_index' not in st.session_state:
        st.session_state.selected_region_index = 0
    if 'processing_in_progress' not in st.session_state:
        st.session_state.processing_in_progress = False
    if 'processing_config' not in st.session_state:
        st.session_state.processing_config = None
    # NEW: For change detection
    if 'probability_maps' not in st.session_state:
        st.session_state.probability_maps = {}
    if 'change_detection_result' not in st.session_state:
        st.session_state.change_detection_result = None
    if 'change_timing_map' not in st.session_state:
        st.session_state.change_timing_map = None
