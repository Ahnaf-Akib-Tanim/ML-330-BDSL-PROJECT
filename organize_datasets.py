import os
import shutil
import re
from pathlib import Path
from collections import defaultdict

# Configuration
base_path = r"C:\Buet\CSE 330 ML\project\archive\mLPreprocessedData"
dataset_ranges = ["1-100", "101-200", "201-300","301-401"]

# Sessions for validation (one file from each)
validation_sessions = ["S01", "S02", "S03", "S05", "S06", "S09", "S10", "S11", "S12", "S13", "S15"]
# Sessions for test
test_sessions = ["S04", "S08"]

# Create output directories
def create_directories():
    """Create the main dataset directories"""
    for dataset_type in ["Test Datasets", "Validation", "Training"]:
        for data_range in dataset_ranges:
            base_dir = os.path.join(base_path, dataset_type, data_range)
            os.makedirs(base_dir, exist_ok=True)
    print("✓ Created main directories")

def get_session_and_orientation(filename):
    """Extract session (S01, S02, etc.) and orientation (F or L) from filename"""
    # Pattern: W001S01F_06.npy or W001S01L_06.npy
    match = re.search(r'S(\d{2})([FL])', filename)
    if match:
        session = f"S{match.group(1)}"
        orientation = match.group(2)
        return session, orientation
    return None, None

def get_orientation_dir(orientation):
    """Convert F/L to Front/Lateral"""
    return "Front" if orientation == "F" else "Lateral"


def process_word_folder(word_folder_path, data_range, word_name):
    """Process a single word folder and organize files"""
    if not os.path.isdir(word_folder_path):
        return

    # Get all npy files
    npy_files = [f for f in os.listdir(word_folder_path) if f.endswith('.npy')]

    # Identify validation files: one per session per orientation
    validation_files = set()
    for session in validation_sessions:
        for orientation in ['F', 'L']:
            # Find files matching this session and orientation
            matching_files = [f for f in npy_files if f.startswith(f"{word_name}{session}{orientation}")]
            if matching_files:
                # Pick the first one (could be random, but first is fine)
                validation_files.add(matching_files[0])

    for filename in npy_files:
        src_path = os.path.join(word_folder_path, filename)
        session, orientation = get_session_and_orientation(filename)

        if session is None:
            continue

        orientation_dir = get_orientation_dir(orientation)

        # Determine destination
        if session in test_sessions:
            dest_base = os.path.join(base_path, "Test Datasets", data_range)
            dataset_type = "test"
        elif filename in validation_files:
            dest_base = os.path.join(base_path, "Validation", data_range)
            dataset_type = "validation"
        else:
            dest_base = os.path.join(base_path, "Training", data_range)
            dataset_type = "train"

        # Create full destination path
        dest_dir = os.path.join(dest_base, word_name, orientation_dir)
        os.makedirs(dest_dir, exist_ok=True)

        dest_path = os.path.join(dest_dir, filename)

        # Copy file
        try:
            shutil.copy2(src_path, dest_path)
            print(f"✓ Copied {word_name}/{filename} → {dataset_type}/{orientation_dir}/")
        except Exception as e:
            print(f"✗ Error copying {filename}: {e}")

def main():
    print("Starting dataset organization...")
    print(f"Base path: {base_path}\n")
    
    # Create main directories
    create_directories()
    print()
    
    # Process each range
    for data_range in dataset_ranges:
        print(f"\n{'='*60}")
        print(f"Processing {data_range}")
        print(f"{'='*60}")
        
        preprocessed_path = os.path.join(base_path, data_range)
        
        if not os.path.exists(preprocessed_path):
            print(f"✗ Path not found: {preprocessed_path}")
            continue
        
        # Get all word folders
        word_folders = [d for d in os.listdir(preprocessed_path) 
                       if os.path.isdir(os.path.join(preprocessed_path, d)) 
                       and d.startswith('W')]
        
        word_folders.sort()  # Sort for consistent processing
        
        print(f"Found {len(word_folders)} word folders")
        
        for idx, word_name in enumerate(word_folders, 1):
            word_path = os.path.join(preprocessed_path, word_name)
            process_word_folder(word_path, data_range, word_name)
            
            if idx % 20 == 0:
                print(f"  Progress: {idx}/{len(word_folders)}")
    
    print(f"\n{'='*60}")
    print("✓ Dataset organization complete!")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
