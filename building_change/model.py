"""Model and Earth Engine initialization."""
from .dependencies import *
from .constants import *

@st.cache_data
def download_model_from_gdrive(gdrive_url, local_filename):
    """Download model from Google Drive"""
    try:
        correct_file_id = "1_8jOOSXnELA-xOGW0DKgRMo6RvnJYV5_"
        st.info(f"Downloading model...")
        
        try:
            import gdown
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "gdown"])
            import gdown
        
        methods = [
            f"https://drive.google.com/uc?id={correct_file_id}",
            f"https://drive.google.com/file/d/{correct_file_id}/view",
            correct_file_id
        ]
        
        for method in methods:
            try:
                gdown.download(method, local_filename, quiet=False, fuzzy=True)
                if os.path.exists(local_filename) and os.path.getsize(local_filename) > 1024:
                    st.success(f"Model downloaded!")
                    return local_filename
            except:
                if os.path.exists(local_filename):
                    os.remove(local_filename)
        
        return None
    except Exception as e:
        return None


@st.cache_resource
def load_model(model_path):
    """Load the UNet++ model"""
    try:
        device = torch.device('cpu')
        model = smp.UnetPlusPlus(
            encoder_name='timm-efficientnet-b8',
            encoder_weights=None,  # The checkpoint below supplies all trained weights; skip the ImageNet download.
            in_channels=12,
            classes=1,
            decoder_attention_type='scse'
        ).to(device)

        loaded_object = torch.load(model_path, map_location=device, weights_only=False)

        if isinstance(loaded_object, dict) and 'model_state_dict' in loaded_object:
            model.load_state_dict(loaded_object['model_state_dict'])
        elif isinstance(loaded_object, dict):
            model.load_state_dict(loaded_object)
        else:
            return None, None

        model.eval()
        return model, device
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None, None


@st.cache_resource
def initialize_earth_engine():
    """Use the configured service account, or existing interactive credentials."""
    base64_key = os.environ.get('GOOGLE_EARTH_ENGINE_KEY_BASE64')
    try:
        if base64_key:
            from google.oauth2 import service_account

            key_data = json.loads(base64.b64decode(base64_key, validate=True).decode('utf-8'))
            credentials = service_account.Credentials.from_service_account_info(
                key_data,
                scopes=['https://www.googleapis.com/auth/earthengine',
                        'https://www.googleapis.com/auth/cloud-platform'],
            )
            project = os.environ.get('GOOGLE_CLOUD_PROJECT') or key_data.get('project_id')
            ee.Initialize(credentials=credentials, project=project)
            return True, "Authenticated with Service Account"
        try:
            ee.Initialize()
        except Exception:
            ee.Authenticate()
            ee.Initialize()
        return True, "Earth Engine initialized"
    except Exception as auth_error:
        return False, f"Auth failed: {str(auth_error)}"
