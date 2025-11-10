import os
import shutil

# Folder to store recovered files
recovered_folder = "RecoveredFiles"

# Create RecoveredFiles folder
os.makedirs(recovered_folder, exist_ok=True)

# Path to the file inside Bin_folder
source_file = os.path.join("Bin_folder", "Bin_file.txt")

if os.path.exists(source_file):
    dest_path = os.path.join(recovered_folder, "Bin_file.txt")
    
    # Remove if already exists
    if os.path.exists(dest_path):
        os.remove(dest_path)
    
    # Cut and paste the file (move it)
    shutil.move(source_file, dest_path)
    print(f"Recovered: Bin_file.txt -> {dest_path}")
    print("Recovery complete!")
else:
    print(f"Bin_file.txt not found in Bin_folder!")
    
