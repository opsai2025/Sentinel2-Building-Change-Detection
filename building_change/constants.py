"""Original processing thresholds and band definitions."""
# =============================================================================
# CONSTANTS
# =============================================================================
SPECTRAL_BANDS = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B9', 'B11', 'B12']
PATCH_SIZE = 224

# Download settings
MAX_RETRIES = 3
RETRY_DELAY_BASE = 2
DOWNLOAD_TIMEOUT = 120
CHUNK_SIZE = 8192

# File validation
MIN_BAND_FILE_SIZE = 10000
MIN_MULTIBAND_FILE_SIZE = 100000

# Cloud masking thresholds (from JS)
CLOUD_PROB_THRESHOLD = 50
CDI_THRESHOLD = -0.5
cloudy_pct = 10

# Gap-filling threshold
MAX_MASKED_PERCENT_FOR_GAPFILL = 20

# Zero-value preprocessing thresholds
ZERO_VALUE_REPLACEMENT = 1e-5  # Value to add to zero pixels
MAX_ZERO_PERCENT = 1.0  # Maximum percentage of zeros allowed (2%)

# Status constants
STATUS_NO_DATA = "no_data"
STATUS_SKIPPED = "skipped"
STATUS_COMPLETE = "complete"
STATUS_REJECTED = "rejected"
