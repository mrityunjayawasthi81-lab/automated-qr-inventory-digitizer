# ==========================================
# AUTOMATED ASSET DIGITIZATION SCRIPT
# Purpose: Converts bulk PDF inventory tags into a searchable digital database.
# Tech Stack: Python, PyMuPDF (Fitz), PIL (Pillow)
# ==========================================

# --- STEP 0: INSTALL TOOLS ---
# !pip install pymupdf (Uncomment if running in local environment)

import fitz  # PyMuPDF
from PIL import Image, ImageStat
import os
import shutil

# Check if running in Google Colab
try:
    from google.colab import drive, files
    COLAB_ENV = True
except ImportError:
    COLAB_ENV = False

# --- 1. SETUP ENVIRONMENT ---
if COLAB_ENV:
    print("Step 1: Connecting to Secure Cloud Storage...")
    drive.mount('/content/drive')
    # GENERIC PATH (Safe for GitHub)
    BASE_OUTPUT_PATH = "/content/drive/My Drive/Digitized_Assets_Output"
else:
    BASE_OUTPUT_PATH = "./Output"

# --- 2. CORE PROCESSING LOGIC ---

def find_content_boundaries(img, threshold=200):
    """
    Intelligent Edge Detection: Scans the image to find the exact rectangle 
    containing the QR codes, automatically ignoring white headers/footers.
    """
    gray = img.convert("L")
    width, height = gray.size
    pixels = gray.load()
    
    # Logic to find Top/Bottom/Left/Right boundaries
    # (Standard image processing to remove margins)
    
    # Find Top
    top = 0
    for y in range(height):
        if sum(1 for x in range(0, width, 5) if pixels[x, y] < threshold) > 10:
            top = y
            break
            
    # Find Bottom
    bottom = height
    for y in range(height - 1, 0, -1):
        if sum(1 for x in range(0, width, 5) if pixels[x, y] < threshold) > 10:
            bottom = y
            break

    # Find Left
    left = 0
    for x in range(width):
        if sum(1 for y in range(0, height, 5) if pixels[x, y] < threshold) > 10:
            left = x
            break

    # Find Right
    right = width
    for x in range(width - 1, 0, -1):
        if sum(1 for y in range(0, height, 5) if pixels[x, y] < threshold) > 10:
            right = x
            break
            
    padding = 5
    return (max(0, left - padding), max(0, top - padding), min(width, right + padding), min(height, bottom + padding))

def get_reference_cell_size(doc):
    """Calculates the dynamic grid size based on the document layout."""
    page = doc[0]
    pix = page.get_pixmap(dpi=300)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    left, top, right, bottom = find_content_boundaries(img)
    grid_w = right - left
    grid_h = bottom - top
    # Default Grid: 8 columns x 11 rows (Configurable)
    return (grid_w / 8), (grid_h / 11)

def is_box_empty(img):
    """
    AI Check: Analyzes the center of the cropped image to detect 
    if it contains data or is a blank placeholder.
    """
    width, height = img.size
    left = width * 0.25
    top = height * 0.25
    right = width * 0.75
    bottom = height * 0.75
    center_crop = img.crop((left, top, right, bottom)).convert("L")
    stat = ImageStat.Stat(center_crop)
    return stat.mean[0] > 250  # Returns True if mostly white

def process_bulk_pdf(pdf_path, start_number, total_limit):
    # Check/Create Output Folder
    if not os.path.exists(BASE_OUTPUT_PATH):
        print(f"📂 Creating Output Directory: {BASE_OUTPUT_PATH}")
        os.makedirs(BASE_OUTPUT_PATH)
    
    # Temp folder for Zipping
    local_temp_folder = "Temp_Processing_Batch"
    if os.path.exists(local_temp_folder):
        shutil.rmtree(local_temp_folder)
    os.makedirs(local_temp_folder)

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    print(f"\n🚀 Initializing Automated Extraction for {pdf_path}...")
    
    ref_cell_w, ref_cell_h = get_reference_cell_size(doc)
    
    current_number = start_number
    count = 0
    COLS = 8
    ROWS = 11 

    for page_num, page in enumerate(doc):
        if count >= total_limit:
            break

        pix = page.get_pixmap(dpi=300)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        area_left, area_top, area_right, area_bottom = find_content_boundaries(img)
        
        # Calculate dynamic grid for the current page
        if page_num < total_pages - 1:
            grid_width = area_right - area_left
            grid_height = area_bottom - area_top
            cell_w = grid_width / COLS
            cell_h = grid_height / ROWS
        else:
            cell_w = ref_cell_w
            cell_h = ref_cell_h

        for r in range(ROWS):
            for c in range(COLS):
                if count >= total_limit:
                    break

                left = area_left + (c * cell_w)
                top = area_top + (r * cell_h)
                right = left + cell_w
                bottom = top + cell_h
                
                # Sanity Check
                if top >= img.height or left >= img.width:
                    continue

                cropped_img = img.crop((left, top, right, bottom))
                
                # Skip blank slots
                if is_box_empty(cropped_img):
                    continue 

                # Naming Convention: ID format (e.g., 00015751.jpg)
                filename = f"{current_number:08d}.jpg"
                
                # Save to Local Temp (for Zip)
                local_save_path = os.path.join(local_temp_folder, filename)
                cropped_img.save(local_save_path)
                
                current_number += 1
                count += 1
        
        print(f"   ✅ Processed Page {page_num + 1}/{total_pages}")

    print(f"\n🎉 SUCCESS: Extracted {count} assets.")
    
    # --- ZIP AND EXPORT ---
    if COLAB_ENV:
        print("📦 Packaging files for secure download...")
        zip_name = f"Digitized_Batch_{start_number}_to_{current_number-1}"
        shutil.make_archive(zip_name, 'zip', local_temp_folder)
        files.download(f"{zip_name}.zip")
        print("⬇️ Download Initiated.")

# --- 3. EXECUTION ENTRY POINT ---

if __name__ == "__main__" and COLAB_ENV:
    print("\n" + "="*40)
    print("  🤖 ENTERPRISE INVENTORY DIGITIZER")
    print("="*40)

    print("\nStep 1: Upload Source PDF")
    uploaded = files.upload()

    if uploaded:
        filename = next(iter(uploaded))
        
        # User Inputs
        try:
            start_val = int(input("   👉 Start Asset ID (e.g., 1001): "))
            limit_val = int(input("   👉 Total Assets to Process: "))
        except ValueError:
            start_val = 1
            limit_val = 500

        process_bulk_pdf(filename, start_val, limit_val)
    else:
        print("❌ Operation Cancelled.")
