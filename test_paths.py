from pathlib import Path
from app.utils.settings import get_base_dir

outbox_path = get_base_dir() / "data" / "outbox"
catalog_path = get_base_dir() / "data" / "catalog.json"

print(f"Base directory: {get_base_dir()}")
print(f"Outbox path exists: {outbox_path.exists()}")
print(f"Catalog path exists: {catalog_path.exists()}")