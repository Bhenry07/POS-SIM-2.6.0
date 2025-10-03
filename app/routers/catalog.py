from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from typing import List, Dict, Any
from pathlib import Path
import csv
import io
import json

router = APIRouter(prefix="/api", tags=["catalog"])

def get_base_dir():
    """Get the base directory for the application"""
    import os, sys
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return Path(os.getcwd())
    else:
        # Running as script
        return Path(__file__).parent.parent.parent

CATALOG_PATH = get_base_dir() / "data" / "catalog.json"


def _read_catalog() -> List[Dict[str, Any]]:
    if not CATALOG_PATH.exists():
        return []
    try:
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def _write_catalog(items: List[Dict[str, Any]]) -> None:
    CATALOG_PATH.write_text(json.dumps(items, indent=2), encoding="utf-8")


@router.get("/catalog")
def get_catalog() -> List[Dict[str, Any]]:
    return _read_catalog()


@router.put("/catalog")
def put_catalog(items: List[Dict[str, Any]]):
    # Normalize + validate
    norm: List[Dict[str, Any]] = []
    seen = set()
    for it in items:
        sku = str(it.get("sku", "")).strip()
        if not sku or sku in seen:
            # skip empty or duplicate
            continue
        seen.add(sku)
        norm.append({
            "sku": sku,
            "name": str(it.get("name", sku)).strip(),
            "price": float(it.get("price", 0.0)),
            "description": str(it.get("description", "")).strip(),
            # optional fields are carried through if present
            **({k: it[k] for k in it.keys() - {"sku", "name", "price", "description"}})
        })
    _write_catalog(norm)
    return {"ok": True, "count": len(norm)}


@router.delete("/catalog")
def delete_catalog():
    _write_catalog([])
    return {"ok": True, "count": 0}


@router.post("/catalog/upload")
async def upload_catalog_csv(
    file: UploadFile = File(...),
    mode: str = Query("append", regex="^(append|replace)$"),
):
    """
    Accepts CSV with headers: sku,name,price,description
    Extra columns (e.g., category,image) are kept if present.
    mode=append (default) merges by SKU (new overwrites same SKU).
    mode=replace replaces the entire catalog with the CSV contents.
    """
    try:
        raw = await file.read()
        text = raw.decode("utf-8-sig", errors="ignore")
        reader = csv.DictReader(io.StringIO(text))
    except Exception as e:
        raise HTTPException(400, f"Invalid CSV: {e}")

    # Parse rows
    incoming: List[Dict[str, Any]] = []
    for row in reader:
        sku = str(row.get("sku", "")).strip()
        if not sku:
            continue
        item: Dict[str, Any] = {
            "sku": sku,
            "name": str(row.get("name", sku)).strip(),
            "price": float(row.get("price", 0) or 0),
            "description": str(row.get("description", "")).strip(),
        }
        # keep any extra columns (e.g., category, image)
        for k, v in row.items():
            if k not in item and v is not None and str(v).strip() != "":
                item[k] = v
        incoming.append(item)

    if mode == "replace":
        final = incoming
    else:
        # append/merge by SKU (incoming overwrites same SKU)
        current = {it["sku"]: it for it in _read_catalog()}
        for it in incoming:
            current[it["sku"]] = it
        final = list(current.values())

    _write_catalog(final)
    return {"ok": True, "count": len(final), "mode": mode}
