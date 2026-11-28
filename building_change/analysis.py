"""Building transitions and exports."""
from .dependencies import *
from .constants import *

def analyze_building_transition(probability_maps, non_building_thr=0.2, building_thr=0.8,
                                non_building_duration=2, building_duration=2):
    """
    Analyze building transition based on time series of probability maps.
    
    Algorithm:
    - Pixel must START as non-building (< non_building_thr)
    - Pixel must END as building (>= building_thr)
    - Only ONE transition from non-building to building allowed (no back-and-forth)
    - Must stay non-building for at least `non_building_duration` images before transition
    - Must stay building for at least `building_duration` images after transition
    
    Args:
        probability_maps: Dict of {month_name: probability_array}
        non_building_thr: Threshold below which pixel is non-building (default 0.2)
        building_thr: Threshold above which pixel is building (default 0.8)
        non_building_duration: Min months as non-building before transition (default 2)
        building_duration: Min months as building after transition (default 2)
    
    Returns:
        change_mask: Binary array where 1 = change detected
        stats: Dictionary with statistics
    """
    # Sort months chronologically
    sorted_months = sorted(probability_maps.keys())
    
    if len(sorted_months) < (non_building_duration + building_duration):
        return None, None, {"error": f"Need at least {non_building_duration + building_duration} months, got {len(sorted_months)}"}
    
    # Stack probability maps into 3D array (time, height, width)
    first_map = probability_maps[sorted_months[0]]
    height, width = first_map.shape
    n_times = len(sorted_months)
    
    data = np.zeros((n_times, height, width), dtype=np.float32)
    for i, month in enumerate(sorted_months):
        data[i] = probability_maps[month]
    
    # Initialize results
    results = np.zeros((height, width), dtype=np.uint8)
    # NEW: Track which month each pixel transitioned (0 = no transition, 1-N = month index)
    transition_timing = np.zeros((height, width), dtype=np.int16)
    
    # Process each pixel
    for y in range(height):
        for x in range(width):
            pixel_series = data[:, y, x]
            
            # Skip if pixel is all zeros (invalid/masked area)
            if np.all(pixel_series == 0):
                continue
            
            # CHECK 1: Pixel must start as non-building
            if pixel_series[0] > non_building_thr:
                continue
            
            # CHECK 2: Pixel must end as building
            if pixel_series[-1] < building_thr:
                continue
            
            # Find the transition point from non-building to building
            transition_point = None
            invalid_transition = False
            
            for t in range(1, len(pixel_series)):
                # Check for invalid backward transitions
                # If pixel was above non_building_thr and goes back below
                if pixel_series[t-1] > non_building_thr and pixel_series[t] <= non_building_thr:
                    invalid_transition = True
                    break
                # If pixel was above building_thr and goes back below
                elif pixel_series[t-1] >= building_thr and pixel_series[t] < building_thr:
                    invalid_transition = True
                    break
                
                # Detect the transition point (first time going from non-building to building)
                if (pixel_series[t-1] <= non_building_thr and 
                    pixel_series[t] >= building_thr and 
                    transition_point is None):
                    transition_point = t
            
            # Check if we found a valid transition
            if transition_point is not None and not invalid_transition:
                # Check duration constraints
                nb_duration = transition_point  # Duration before transition
                b_duration = len(pixel_series) - transition_point  # Duration after transition
                
                if (nb_duration >= non_building_duration and 
                    b_duration >= building_duration):
                    results[y, x] = 1
                    transition_timing[y, x] = transition_point  # Store the month index
    
    # Calculate statistics
    change_pixels = np.sum(results == 1)
    total_pixels = np.sum(data[0] > 0)  # Count non-zero pixels
    change_percentage = (change_pixels / total_pixels * 100) if total_pixels > 0 else 0
    
    # Calculate per-month transition statistics
    transition_by_month = {}
    for i, month in enumerate(sorted_months):
        if i > 0:  # Skip first month (can't transition TO first month)
            count = np.sum(transition_timing == i)
            transition_by_month[month] = int(count)
    
    stats = {
        'change_pixels': int(change_pixels),
        'total_pixels': int(total_pixels),
        'change_percentage': float(change_percentage),
        'n_months': n_times,
        'months': sorted_months,
        'first_month': sorted_months[0],
        'last_month': sorted_months[-1],
        'transition_by_month': transition_by_month
    }
    
    # Store timing map in session state for later use
    st.session_state.change_timing_map = transition_timing
    
    return results, transition_timing, stats


def generate_rgb_from_sentinel(image_path, max_size=None):
    """Generate RGB image from Sentinel-2 bands for display."""
    try:
        with rasterio.open(image_path) as src:
            red = src.read(4)
            green = src.read(3)
            blue = src.read(2)
            
            rgb = np.stack([red, green, blue], axis=-1)
            rgb = np.nan_to_num(rgb, nan=0.0)
            
            def percentile_stretch(band, lower=2, upper=98):
                valid = band[band > 0]
                if len(valid) == 0:
                    return np.zeros_like(band, dtype=np.uint8)
                p_low = np.percentile(valid, lower)
                p_high = np.percentile(valid, upper)
                if p_high <= p_low:
                    p_high = p_low + 0.001
                stretched = np.clip((band - p_low) / (p_high - p_low), 0, 1)
                return (stretched * 255).astype(np.uint8)
            
            rgb_uint8 = np.zeros_like(rgb, dtype=np.uint8)
            for i in range(3):
                rgb_uint8[:, :, i] = percentile_stretch(rgb[:, :, i])
            
            return rgb_uint8
    except:
        return None


def get_image_download_data(image_path, month_name):
    """Read GeoTIFF file and return bytes for download."""
    try:
        with open(image_path, 'rb') as f:
            return f.read()
    except Exception as e:
        st.warning(f"Error reading {month_name}: {e}")
        return None


def get_classification_geotiff_wgs84(prob_map, source_image_path, month_name):
    """
    Build a georeferenced classification GeoTIFF (binary building mask),
    reprojected to WGS84 (EPSG:4326) using the source Sentinel-2 image's
    CRS/transform, and return the file bytes for download.
    """
    try:
        from rasterio.warp import calculate_default_transform, reproject, Resampling

        with rasterio.open(source_image_path) as src:
            src_crs = src.crs
            src_transform = src.transform

        # Binary building mask (0 / 255) at full source resolution
        class_mask = (prob_map > 0.5).astype(np.uint8) * 255

        with tempfile.TemporaryDirectory() as tmp_dir:
            native_path = os.path.join(tmp_dir, f"{month_name}_native.tif")
            wgs84_path = os.path.join(tmp_dir, f"{month_name}_wgs84.tif")

            # Write classification mask in the source raster's native CRS
            with rasterio.open(
                native_path, 'w', driver='GTiff',
                height=class_mask.shape[0], width=class_mask.shape[1],
                count=1, dtype='uint8', crs=src_crs, transform=src_transform
            ) as dst:
                dst.write(class_mask, 1)

            # Reproject to WGS84 (EPSG:4326)
            with rasterio.open(native_path) as src_native:
                dst_transform, dst_width, dst_height = calculate_default_transform(
                    src_native.crs, 'EPSG:4326', src_native.width, src_native.height, *src_native.bounds
                )
                dst_kwargs = src_native.meta.copy()
                dst_kwargs.update({
                    'crs': 'EPSG:4326',
                    'transform': dst_transform,
                    'width': dst_width,
                    'height': dst_height
                })

                with rasterio.open(wgs84_path, 'w', **dst_kwargs) as dst_wgs:
                    reproject(
                        source=rasterio.band(src_native, 1),
                        destination=rasterio.band(dst_wgs, 1),
                        src_transform=src_native.transform,
                        src_crs=src_native.crs,
                        dst_transform=dst_transform,
                        dst_crs='EPSG:4326',
                        resampling=Resampling.nearest
                    )

            with open(wgs84_path, 'rb') as f:
                return f.read()
    except Exception as e:
        st.warning(f"Error preparing georeferenced classification image for {month_name}: {e}")
        return None


