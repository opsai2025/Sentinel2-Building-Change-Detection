"""Monthly composites and zero-value preprocessing."""
from .dependencies import *
from .constants import *
from .earth_engine import download_composite
from .raster import validate_geotiff_file

def preprocess_zero_values(image_path, month_name):
    """
    Check and preprocess zero values in the image.
    
    Algorithm:
    1. Count total zero values across all bands
    2. If >2% of image has zeros → REJECT (return False)
    3. Otherwise, add 1e-4 to pixels with zero values in specific bands
    4. Modify file in-place
    
    Args:
        image_path: Path to the GeoTIFF file
        month_name: Name of the month (for logging)
    
    Returns:
        True if preprocessing successful (or no zeros), False if rejected (>2% zeros)
    """
    try:
        # Read the image
        with rasterio.open(image_path) as src:
            img_data = src.read()  # Shape: (bands, height, width)
            profile = src.profile
        
        # Calculate total number of values
        total_values = img_data.size  # bands * height * width
        
        # Create mask where values are exactly 0
        zero_mask = (img_data == 0)
        total_zeros = np.sum(zero_mask)
        
        # Calculate percentage of zeros
        zero_percent = (total_zeros / total_values) * 100
        
        # CHECK: If >2% zeros, REJECT the image
        if zero_percent > MAX_ZERO_PERCENT:
            st.warning(f"❌ {month_name}: REJECTED - Too many zero values ({zero_percent:.2f}% > {MAX_ZERO_PERCENT}%)")
            return False
        
        # If we have zeros but <=2%, fix them
        if total_zeros > 0:
            # Count zeros per band for logging
            zeros_per_band = np.sum(zero_mask, axis=(1, 2))
            
            # Log which bands have zeros (show first 3 bands)
            bands_with_zeros = []
            for i in range(len(zeros_per_band)):
                if zeros_per_band[i] > 0:
                    bands_with_zeros.append(f"Band{i+1}:{int(zeros_per_band[i])}")
            
            # Add 1e-4 to zero values (only affects pixels with 0 in specific bands)
            img_data[zero_mask] = ZERO_VALUE_REPLACEMENT
            
            # Write corrected data back to file
            with rasterio.open(image_path, 'w', **profile) as dst:
                dst.write(img_data)
            
            # Show abbreviated band list
            band_display = ', '.join(bands_with_zeros[:3])
            if len(bands_with_zeros) > 3:
                band_display += f"... +{len(bands_with_zeros)-3} more"
            
            st.info(f"✅ {month_name}: Fixed {total_zeros} zero pixels ({zero_percent:.2f}%) - {band_display}")
        
        # No zeros or successfully fixed
        return True
            
    except Exception as e:
        st.warning(f"⚠️ {month_name}: Error preprocessing zero values - {str(e)}")
        return False


def download_monthly_image_v06(aoi, cloud_free_collection, month_info, temp_dir, 
                                scale=10, status_placeholder=None):
    """
    Download a single monthly composite with gap-filling and zero-value preprocessing.
    Creates composite fresh inside function (like v05) but with v06 cloud masking.
    
    This function:
    1. Creates monthly median from cloud-free collection
    2. Checks masked pixel percentage
    3. Applies gap-filling if 0% < masked <= 30%
    4. Downloads only if final masked == 0%
    5. **NEW: Preprocesses to check/fix zero values (reject if >2%)**
    
    Returns: (output_path, status, message)
    """
    month_name = month_info['month_name']
    month_index = month_info['month_index']
    origin = month_info['origin']
    
    output_file = os.path.join(temp_dir, f"sentinel2_{month_name}.tif")
    
    # Check cache first
    if os.path.exists(output_file):
        is_valid, msg = validate_geotiff_file(output_file, expected_bands=len(SPECTRAL_BANDS))
        if is_valid:
            if status_placeholder:
                status_placeholder.info(f"✅ {month_name} using cached file")
            return output_file, STATUS_COMPLETE, "Cached"
        else:
            if status_placeholder:
                status_placeholder.warning(f"⚠️ {month_name} cache invalid, re-processing...")
            os.remove(output_file)
    
    try:
        origin_date = ee.Date(origin)
        month_start = origin_date.advance(month_index, 'month')
        month_end = origin_date.advance(ee.Number(month_index).add(1), 'month')
        month_middle = month_start.advance(15, 'day')
        
        if status_placeholder:
            status_placeholder.text(f"📥 {month_name}: Analyzing...")
        
        # Filter to current month
        monthly_images = cloud_free_collection.filterDate(month_start, month_end)
        image_count = monthly_images.size().getInfo()
        
        # CHECK 1: No images
        if image_count == 0:
            return None, STATUS_NO_DATA, "No images available"
        
        if status_placeholder:
            status_placeholder.text(f"📥 {month_name}: Creating composite from {image_count} images...")
        
        # Create frequency map and median composite
        def create_valid_mask(img):
            return ee.Image(1).updateMask(img.select('B4').mask()).unmask(0).toInt()
        
        frequency = monthly_images.map(create_valid_mask).sum().toInt().rename('frequency')
        composite = monthly_images.median()
        
        # Calculate masked pixel statistics
        masked_stats = frequency.eq(0).reduceRegion(
            reducer=ee.Reducer.sum(), geometry=aoi, scale=10, maxPixels=1e13
        )
        total_stats = frequency.gte(0).reduceRegion(
            reducer=ee.Reducer.sum(), geometry=aoi, scale=10, maxPixels=1e13
        )
        
        masked_count = ee.Number(masked_stats.get('frequency')).getInfo()
        total_count = ee.Number(total_stats.get('frequency')).getInfo()
        
        if total_count == 0:
            return None, STATUS_NO_DATA, "No valid pixels"
        
        masked_percent = (masked_count / total_count) * 100
        
        # CHECK 2: Too many masked (> 30%)
        if masked_percent > MAX_MASKED_PERCENT_FOR_GAPFILL:
            return None, STATUS_SKIPPED, f"Masked {masked_percent:.1f}% > {MAX_MASKED_PERCENT_FOR_GAPFILL}%"
        
        # CHECK 3: No masked pixels - ready to download
        if masked_percent == 0:
            if status_placeholder:
                status_placeholder.text(f"📥 {month_name}: Complete (0% masked), downloading...")
            
            path = download_composite(composite, aoi, output_file, month_name, scale, status_placeholder)
            if path:
                # NEW: Preprocess to check/fix zero values
                if status_placeholder:
                    status_placeholder.text(f"🔧 {month_name}: Checking zero values...")
                if preprocess_zero_values(path, month_name):
                    return path, STATUS_COMPLETE, "Complete (0% masked)"
                else:
                    # Image rejected due to >2% zeros
                    if os.path.exists(path):
                        os.remove(path)
                    return None, STATUS_REJECTED, "Too many zero values (>2%)"
            else:
                return None, STATUS_REJECTED, "Download failed"
        
        # GAP-FILL: 0% < masked <= 30%
        if status_placeholder:
            status_placeholder.text(f"📥 {month_name}: Gap-filling ({masked_percent:.1f}% masked)...")
        
        gap_mask = frequency.eq(0)
        month_middle_millis = month_middle.millis()
        
        # M-1 and M+1 ranges
        m1_past_start = origin_date.advance(ee.Number(month_index).subtract(1), 'month')
        m1_past_end = month_start
        m1_future_start = month_end
        m1_future_end = origin_date.advance(ee.Number(month_index).add(2), 'month')
        
        # Collect and sort by time distance
        m1_past_images = cloud_free_collection.filterDate(m1_past_start, m1_past_end)
        m1_future_images = cloud_free_collection.filterDate(m1_future_start, m1_future_end)
        all_candidates = m1_past_images.merge(m1_future_images)
        
        def add_time_distance(img):
            img_time = ee.Number(img.get('system:time_start'))
            time_diff = img_time.subtract(month_middle_millis).abs()
            return img.set('time_distance', time_diff)
        
        images_with_distance = all_candidates.map(add_time_distance)
        sorted_images = images_with_distance.sort('time_distance', True)
        
        candidate_count = sorted_images.size().getInfo()
        
        if candidate_count == 0:
            return None, STATUS_REJECTED, f"No gap-fill candidates, {masked_percent:.1f}% still masked"
        
        # Create mosaic (closest pixel first)
        closest_mosaic = sorted_images.mosaic().select(SPECTRAL_BANDS)
        has_closest = closest_mosaic.select('B4').mask()
        
        fill_from_closest = gap_mask.And(has_closest)
        still_masked = gap_mask.And(has_closest.Not())
        
        filled_composite = composite.unmask(closest_mosaic.updateMask(fill_from_closest))
        
        # Check remaining masked pixels
        fill_source = (ee.Image.constant(0).clip(aoi).toInt8()
                       .where(fill_from_closest, 1)
                       .where(still_masked, 2)
                       .rename('fill_source'))
        
        still_masked_result = fill_source.eq(2).reduceRegion(
            reducer=ee.Reducer.sum(), geometry=aoi, scale=10, maxPixels=1e13
        ).get('fill_source')
        
        still_masked_count = ee.Number(ee.Algorithms.If(
            ee.Algorithms.IsEqual(still_masked_result, None), 0, still_masked_result
        )).getInfo()
        
        # CHECK 4: After gap-fill
        if still_masked_count == 0:
            if status_placeholder:
                status_placeholder.text(f"📥 {month_name}: Gap-filled successfully, downloading...")
            
            path = download_composite(filled_composite, aoi, output_file, month_name, scale, status_placeholder)
            if path:
                # NEW: Preprocess to check/fix zero values
                if status_placeholder:
                    status_placeholder.text(f"🔧 {month_name}: Checking zero values...")
                if preprocess_zero_values(path, month_name):
                    return path, STATUS_COMPLETE, f"Complete after gap-fill (was {masked_percent:.1f}%)"
                else:
                    # Image rejected due to >2% zeros
                    if os.path.exists(path):
                        os.remove(path)
                    return None, STATUS_REJECTED, "Too many zero values (>2%) after gap-fill"
            else:
                return None, STATUS_REJECTED, "Download failed after gap-fill"
        else:
            still_masked_pct = (still_masked_count / total_count) * 100
            return None, STATUS_REJECTED, f"{still_masked_pct:.1f}% still masked after gap-fill"
        
    except Exception as e:
        return None, STATUS_NO_DATA, f"Error: {str(e)}"


