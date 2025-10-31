# app/routers/transaction_parser.py

import csv
import json
import io
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import asyncio

router = APIRouter(prefix="/api/transactions-parser", tags=["transaction_parser"])

# Import the send_to_target function to send transactions to recorder
from ..services.sender import send_to_target
from ..utils.settings import settings


def detect_delimiter(sample_text: str) -> str:
    """Auto-detect the delimiter used in CSV/text data"""
    delimiters = [',', '\t', '|', ';']
    delimiter_counts = {}
    
    lines = sample_text.split('\n')[:5]  # Check first 5 lines
    
    for delim in delimiters:
        counts = [line.count(delim) for line in lines if line.strip()]
        if counts and len(set(counts)) == 1 and counts[0] > 0:
            delimiter_counts[delim] = counts[0]
    
    if delimiter_counts:
        return max(delimiter_counts, key=delimiter_counts.get)
    return ','


def detect_format(headers: List[str], sample_data: List[List[str]]) -> str:
    """Detect the transaction data format based on headers and content"""
    headers_lower = [h.lower() for h in headers]
    
    # ATM format detection
    if any('atm' in h for h in headers_lower) or \
       all(field in ','.join(headers_lower) for field in ['account', 'amount']):
        return 'ATM Transactions'
    
    # Teller format detection
    if 'teller' in ','.join(headers_lower) or 'member_name' in ','.join(headers_lower):
        return 'Teller Transactions'
    
    # Retail/C-Store format detection
    if 'terminal' in ','.join(headers_lower) or 'subtotal' in ','.join(headers_lower):
        return 'Retail/C-Store Transactions'
    
    # Check sample data patterns
    if sample_data:
        first_row = ','.join(sample_data[0]).lower()
        if 'transaction' in first_row and 'event' in first_row:
            return 'Retail/C-Store Transactions'
    
    return 'Unknown Format'


def parse_csv_file(file_content: str, delimiter: str = None) -> Dict[str, Any]:
    """Parse CSV file content and return structured data"""
    if delimiter == 'auto' or delimiter is None:
        delimiter = detect_delimiter(file_content)
    
    lines = file_content.split('\n')
    reader = csv.reader(io.StringIO(file_content), delimiter=delimiter)
    
    rows = list(reader)
    if not rows:
        return {'headers': [], 'data': [], 'format': 'Empty File'}
    
    # Detect if first row is header
    has_header = True
    if rows[0]:
        try:
            # If first row has numbers, it might not be a header
            float(rows[0][0])
            has_header = False
        except (ValueError, IndexError):
            has_header = True
    
    if has_header:
        headers = rows[0]
        data_rows = rows[1:]
    else:
        # Generate column names
        headers = [f'Column_{i+1}' for i in range(len(rows[0]))]
        data_rows = rows
    
    # Clean empty rows
    data_rows = [row for row in data_rows if any(cell.strip() for cell in row)]
    
    # Detect format
    format_type = detect_format(headers, data_rows[:5])
    
    return {
        'headers': headers,
        'data': data_rows,
        'format': format_type,
        'delimiter': delimiter,
        'row_count': len(data_rows)
    }


def parse_text_file(file_content: str) -> Dict[str, Any]:
    """Parse text file with custom format (like C-Store transactions)"""
    # Handle both literal \n in file and actual newlines
    file_content = file_content.replace('\\n\n', '\n').replace('\\n', '\n')
    
    lines = file_content.split('\n')
    transactions = []
    current_transaction = {}
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines - finalize current transaction if we have one
        if not line:
            if current_transaction and len(current_transaction) > 2:  # Must have at least some data
                transactions.append(current_transaction)
                current_transaction = {}
            continue
        
        # Parse timestamp line (e.g., "1551805504.157 TransactionNumber:...")
        if line[0].isdigit() and ' ' in line:
            # This starts a new transaction or adds to current
            parts = line.split(maxsplit=1)
            if len(parts) == 2:
                timestamp = parts[0]
                rest = parts[1]
                
                # Check if this is a transaction number (new transaction)
                if 'TransactionNumber:' in rest or 'TerminalNumber:' in rest:
                    # Save previous transaction if exists
                    if current_transaction and len(current_transaction) > 2:
                        transactions.append(current_transaction)
                        current_transaction = {}
                
                # Parse the key:value part
                if ':' in rest:
                    key_value = rest.split(':', 1)
                    if len(key_value) == 2:
                        key = key_value[0].strip()
                        value = key_value[1].strip()
                        current_transaction[key] = value
                
                # Parse item lines with timestamp prefix
                elif re.match(r'^\d+\.\s+', rest):
                    if 'items' not in current_transaction:
                        current_transaction['items'] = []
                    current_transaction['items'].append(rest)
        
        # Parse regular key-value pairs
        elif ':' in line and not line.startswith(tuple('0123456789')):
            parts = line.split(':', 1)
            if len(parts) == 2:
                key = parts[0].strip()
                value = parts[1].strip()
                current_transaction[key] = value
        
        # Parse item lines (e.g., "1.       BUSH 25 OZ      018200250033    $2.29")
        elif re.match(r'^\d+\.', line):
            if 'items' not in current_transaction:
                current_transaction['items'] = []
            current_transaction['items'].append(line)
        
        # Parse other descriptive lines (like age checks)
        elif line and not line[0].isdigit():
            # Store as notes/description
            if 'notes' not in current_transaction:
                current_transaction['notes'] = []
            current_transaction['notes'].append(line)
    
    # Don't forget the last transaction
    if current_transaction and len(current_transaction) > 2:
        transactions.append(current_transaction)
    
    # Convert to table format for preview
    if transactions:
        # Get all unique keys across all transactions
        all_keys = set()
        for trans in transactions:
            all_keys.update(trans.keys())
        headers = sorted(list(all_keys))
        
        data_rows = []
        for trans in transactions:
            row = []
            for h in headers:
                val = trans.get(h, '')
                # Convert lists to string representation
                if isinstance(val, list):
                    val = '; '.join(val)
                row.append(str(val))
            data_rows.append(row)
        
        return {
            'headers': headers,
            'data': data_rows,
            'format': 'Text-based Transaction Log',
            'row_count': len(data_rows),
            'transactions': transactions  # Keep original parsed transactions
        }
    
    return {
        'headers': [],
        'data': [],
        'format': 'Empty or Invalid Text File',
        'row_count': 0,
        'transactions': []
    }


@router.post("/parse-preview")
async def parse_preview(files: List[UploadFile] = File(...)):
    """Parse uploaded files and return preview data"""
    try:
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        all_data = []
        combined_headers = []
        format_type = "Unknown"
        
        for file in files:
            content = await file.read()
            content_str = content.decode('utf-8', errors='ignore')
            
            if file.filename.endswith('.csv'):
                parsed = parse_csv_file(content_str)
            elif file.filename.endswith('.txt'):
                parsed = parse_text_file(content_str)
            else:
                continue
            
            if not combined_headers:
                combined_headers = parsed['headers']
                format_type = parsed['format']
            
            all_data.extend(parsed['data'])
        
        # Return preview (first 20 rows)
        preview_data = all_data[:20]
        
        return {
            'success': True,
            'headers': combined_headers,
            'preview': preview_data,
            'format': format_type,
            'total_rows': len(all_data),
            'files_processed': len(files)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing files: {str(e)}")


NY_TZ = ZoneInfo("America/New_York")

def _now_ny() -> Tuple[str, int]:
    """Get current NY time in ISO format and epoch milliseconds"""
    now_ny = datetime.now(NY_TZ)
    iso = now_ny.strftime("%Y-%m-%dT%H:%M:%S.000")
    epoch_ms = int(now_ny.timestamp() * 1000)
    return iso, epoch_ms


def _convert_atm_transaction(row: List[str], mapping: Dict[str, int]) -> Optional[Dict[str, Any]]:
    """Convert ATM CSV row to transaction format"""
    try:
        # ATM format: Date,Time,Account,?,Event Type,Seq,?,?,?,Amount,Balance,?,?,Terminal
        # We'll use current timestamp instead of the file's old timestamp
        start_iso, start_epoch = _now_ny()
        
        account = row[mapping.get('account', 2)] if mapping.get('account') is not None and len(row) > mapping.get('account', 2) else ""
        event_type = row[mapping.get('event_type', 4)] if mapping.get('event_type') is not None and len(row) > mapping.get('event_type', 4) else ""
        amount = row[mapping.get('amount', 9)] if mapping.get('amount') is not None and len(row) > mapping.get('amount', 9) else "0"
        terminal = row[mapping.get('terminal', 13)] if mapping.get('terminal') is not None and len(row) > mapping.get('terminal', 13) else "ATM001"
        
        # Parse amount
        try:
            amount_val = float(amount) if amount else 0.0
        except:
            amount_val = 0.0
        
        # Map event types to descriptions
        event_desc = {
            '36': 'Session Start',
            '40': 'Withdrawal',
            '50': 'Balance Inquiry',
        }.get(event_type, f'Event {event_type}')
        
        return {
            'transaction_number': int(start_epoch),
            'start_time': start_iso,
            'end_time': start_iso,
            'internalStartUTC': start_epoch,
            'internalEndUTC': start_epoch,
            'terminal_id': terminal,
            'site_id': settings.site_id,
            'operator': account[:4] if account else '0000',
            'operator_name': f'Account {account}' if account else 'Guest',
            'items': [{
                'name': event_desc,
                'qty': 1,
                'price': amount_val
            }],
            'subtotal': amount_val,
            'tax': 0.0,
            'total': amount_val,
            'discount_amount': 0.0,
            'payment_label': 'ATM',
            'data_type': 'atm'
        }
    except Exception as e:
        print(f"Error converting ATM transaction: {e}")
        return None


def _convert_cstore_transaction(parsed_trans: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Convert C-Store text transaction to recorder format"""
    try:
        start_iso, start_epoch = _now_ny()
        
        # Extract items from the transaction
        items = []
        for item_line in parsed_trans.get('items', []):
            # Skip non-item lines (age checks, etc.)
            if not re.match(r'^\d+\.', item_line):
                continue
                
            # Parse item line: "1.       BUSH 25 OZ      018200250033    $2.29"
            # Remove the leading number and period
            item_line = re.sub(r'^\d+\.\s+', '', item_line)
            
            # Find the price at the end (format: $X.XX)
            price_match = re.search(r'\$(\d+\.\d{2})\s*$', item_line)
            if price_match:
                try:
                    price = float(price_match.group(1))
                except:
                    price = 0.0
                
                # Extract name (everything before the UPC and price)
                # Remove the price part
                name_part = item_line[:price_match.start()].strip()
                
                # Remove UPC if present (usually 12+ digits)
                name_part = re.sub(r'\d{12,}\s*$', '', name_part).strip()
                
                if name_part:
                    items.append({
                        'name': name_part,
                        'qty': 1,
                        'price': price
                    })
        
        # Extract financial data
        total_str = parsed_trans.get('TotalAmount', '$0.00').replace('$', '').replace(',', '')
        subtotal_str = parsed_trans.get('SubtotalAmount', '$0.00').replace('$', '').replace(',', '')
        tax_str = parsed_trans.get('TaxAmount', '$0.00').replace('$', '').replace(',', '')
        
        try:
            total = float(total_str)
            subtotal = float(subtotal_str)
            tax = float(tax_str)
        except:
            total = sum(item['price'] * item['qty'] for item in items)
            subtotal = total
            tax = 0.0
        
        terminal = parsed_trans.get('TerminalNumber', '1')
        operator = parsed_trans.get('OperatorId', '1')
        txn_num = parsed_trans.get('TransactionNumber', str(int(start_epoch)))
        
        return {
            'transaction_number': int(txn_num) if txn_num.isdigit() else int(start_epoch),
            'start_time': start_iso,
            'end_time': start_iso,
            'internalStartUTC': start_epoch,
            'internalEndUTC': start_epoch,
            'terminal_id': f'POS{terminal}',
            'site_id': settings.site_id,
            'operator': operator,
            'operator_name': f'Operator {operator}',
            'items': items,
            'subtotal': subtotal,
            'tax': tax,
            'total': total,
            'discount_amount': 0.0,
            'payment_label': 'Cash',
            'data_type': 'retail'
        }
    except Exception as e:
        print(f"Error converting C-Store transaction: {e}")
        return None


@router.post("/process-and-send")
async def process_and_send(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    mapping: str = Form(...),
    dataType: str = Form(...),
    delimiter: str = Form(...),
    interval: int = Form(default=1000)  # milliseconds between transactions
):
    """Process transaction data and send to recorder with timing"""
    try:
        start_time = datetime.now()
        
        # Parse mapping
        field_mapping = json.loads(mapping)
        
        all_transactions = []
        
        for file in files:
            content = await file.read()
            content_str = content.decode('utf-8', errors='ignore')
            
            if dataType == 'atm' or dataType == 'teller':
                # Parse CSV for ATM/Teller
                parsed = parse_csv_file(content_str, delimiter)
                
                for row in parsed['data']:
                    if not row or not any(row):
                        continue
                    
                    trans = _convert_atm_transaction(row, field_mapping)
                    if trans:
                        all_transactions.append(trans)
                        
            elif dataType == 'retail' or dataType == 'qsr':
                # Parse text file for retail/QSR
                parsed = parse_text_file(content_str)
                
                # Convert parsed transactions to recorder format
                # Use the original parsed transactions, not the table rows
                for trans_dict in parsed.get('transactions', []):
                    converted = _convert_cstore_transaction(trans_dict)
                    if converted:
                        all_transactions.append(converted)
        
        # Send transactions in the background
        async def send_transactions():
            success_count = 0
            error_count = 0
            interval_sec = interval / 1000.0
            
            for trans in all_transactions:
                try:
                    # Update timestamp for each transaction to current time
                    start_iso, start_epoch = _now_ny()
                    trans['start_time'] = start_iso
                    trans['end_time'] = start_iso
                    trans['internalStartUTC'] = start_epoch
                    trans['internalEndUTC'] = start_epoch
                    
                    # Send to recorder
                    await send_to_target(
                        trans,
                        settings.target_host,
                        int(settings.target_port),
                        settings.target_proto,
                        settings.message_format,
                        bool(settings.line_timestamp)
                    )
                    success_count += 1
                    print(f"✓ Sent transaction {success_count}/{len(all_transactions)}")
                    
                    # Wait before next transaction
                    if interval_sec > 0:
                        await asyncio.sleep(interval_sec)
                        
                except Exception as e:
                    error_count += 1
                    print(f"✗ Error sending transaction: {e}")
            
            print(f"📊 Transaction replay complete: {success_count} sent, {error_count} errors")
        
        # Start sending in background
        background_tasks.add_task(send_transactions)
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            'success': True,
            'processed': len(all_transactions),
            'files': len(files),
            'duration': int(duration),
            'message': f'Processing {len(all_transactions)} transactions in background',
            'errors': []
        }
    
    except Exception as e:
        print(f"Error in process-and-send: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing transactions: {str(e)}")


@router.get("/templates")
async def get_mapping_templates():
    """Get saved mapping templates"""
    # TODO: Load from database
    return {
        'success': True,
        'templates': []
    }


@router.post("/templates")
async def save_mapping_template(
    name: str = Form(...),
    template_data: str = Form(...)
):
    """Save a mapping template"""
    try:
        template = json.loads(template_data)
        # TODO: Save to database
        
        return {
            'success': True,
            'message': 'Template saved successfully'
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving template: {str(e)}")
