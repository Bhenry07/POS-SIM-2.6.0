# Quick Update Script - Update NVR Config with All Cameras
# Run this whenever you add new terminals to your POS app

# Basic usage - updates with ALL cameras
python nvr_config_updater.py "c:\Users\brand\Desktop\test_config_2cam.xml"

# Specify where to save the updated config
python nvr_config_updater.py "c:\Users\brand\Desktop\test_config_2cam.xml" -o "c:\Users\brand\Desktop\final_config.xml"

# Only add banking cameras
python nvr_config_updater.py "c:\Users\brand\Desktop\test_config_2cam.xml" -v banking

# Add multiple specific verticals
python nvr_config_updater.py "c:\Users\brand\Desktop\test_config_2cam.xml" -v banking retail qsr

# Preview cameras before updating (just to see what will be added)
python nvr_config_updater.py "c:\Users\brand\Desktop\test_config_2cam.xml" -s
