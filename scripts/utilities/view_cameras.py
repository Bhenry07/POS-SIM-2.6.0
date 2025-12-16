"""
Quick script to view all cameras in your POS app
"""
from nvr_config_updater import NVRConfigUpdater

# Create updater and load cameras
updater = NVRConfigUpdater()
updater.load_cameras_from_verticals()

# Print detailed summary
updater.print_camera_summary()

# Additional stats
print(f"\n📊 Statistics:")
print(f"   Total Cameras: {len(updater.cameras)}")

verticals = set(c['vertical_type'] for c in updater.cameras)
for vertical in sorted(verticals):
    count = len([c for c in updater.cameras if c['vertical_type'] == vertical])
    print(f"   {vertical.upper()}: {count} cameras")
