"""
Dynamic Transaction File Parser
Automatically detects file structure and parses transactions
"""

import csv
import json
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path


class TransactionParser:
    """Dynamically parse transaction files of unknown structure"""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.filename = self.file_path.name
        self.extension = self.file_path.suffix.lower()
        self.raw_data = []
        self.detected_format = "unknown"
        self.detected_fields = []
        self.transactions = []
        
    def analyze(self) -> Dict[str, Any]:
        """Analyze file and detect structure"""
        
        print(f"🔍 Analyzing file: {self.filename}")
        print(f"   Extension: {self.extension}")
        
        # Read file
        if self.extension == '.csv':
            self._analyze_csv()
        elif self.extension == '.txt':
            self._analyze_txt()
        elif self.extension == '.json':
            self._analyze_json()
        else:
            raise ValueError(f"Unsupported file type: {self.extension}")
        
        print(f"   Format detected: {self.detected_format}")
        print(f"   Raw data rows: {len(self.raw_data)}")
        
        # Detect fields and their types
        self._detect_fields()
        
        print(f"   Fields detected: {len(self.detected_fields)}")
        
        # Extract transactions
        self._extract_transactions()
        
        print(f"   Transactions extracted: {len(self.transactions)}")
        
        result = {
            'filename': self.filename,
            'format': self.detected_format,
            'transaction_count': len(self.transactions),
            'detected_fields': self.detected_fields,
            'time_range': self._get_time_range(),
            'sample_transactions': self.transactions[:3] if self.transactions else []
        }
        
        print(f"   [SUCCESS] Analysis complete: {result['transaction_count']} transactions, format={result['format']}")
        
        return result
    
    def _analyze_csv(self):
        """Analyze CSV file structure"""
        with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
            # Try to detect delimiter
            sample = f.read(4096)
            f.seek(0)
            
            sniffer = csv.Sniffer()
            try:
                dialect = sniffer.sniff(sample)
                delimiter = dialect.delimiter
            except:
                delimiter = ','
            
            # Check if has header
            try:
                has_header = sniffer.has_header(sample)
            except:
                has_header = False
            
            reader = csv.reader(f, delimiter=delimiter)
            rows = list(reader)
            
            if not rows:
                raise ValueError("Empty CSV file")
            
            # If has header, use first row as field names
            if has_header and rows[0]:
                self.field_names = rows[0]
                self.raw_data = rows[1:]
            else:
                # Generate field names: col1, col2, etc.
                num_cols = len(rows[0])
                self.field_names = [f'col{i+1}' for i in range(num_cols)]
                self.raw_data = rows
            
            self.detected_format = 'csv'
    
    def _analyze_txt(self):
        """Analyze text file structure"""
        with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        if not lines:
            raise ValueError("Empty text file")
        
        # Detect if it's structured (key-value pairs)
        structured_lines = []
        current_transaction = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_transaction:
                    structured_lines.append(current_transaction)
                    current_transaction = {}
                continue
            
            # Try to parse as "key: value" or "timestamp data"
            if ':' in line or '\t' in line:
                parts = re.split(r'[::\t]+', line, 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()
                    current_transaction[key] = value
            else:
                # Try timestamp at beginning
                match = re.match(r'^(\d+\.?\d*)\s+(.+)$', line)
                if match:
                    timestamp = match.group(1)
                    data = match.group(2)
                    if 'timestamp' not in current_transaction:
                        current_transaction['timestamp'] = timestamp
                    current_transaction[f'data_{len(current_transaction)}'] = data
        
        if current_transaction:
            structured_lines.append(current_transaction)
        
        if structured_lines:
            self.raw_data = structured_lines
            # Extract all unique keys as field names
            all_keys = set()
            for trans in structured_lines:
                all_keys.update(trans.keys())
            self.field_names = sorted(list(all_keys))
            self.detected_format = 'structured_txt'
        else:
            # Fall back to line-by-line
            self.raw_data = [{'line': line.strip()} for line in lines if line.strip()]
            self.field_names = ['line']
            self.detected_format = 'raw_txt'
    
    def _analyze_json(self):
        """Analyze JSON file structure"""
        with open(self.file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, list):
            # Array of transactions
            self.raw_data = data
            if data:
                # Get field names from first object
                if isinstance(data[0], dict):
                    self.field_names = list(data[0].keys())
                else:
                    self.field_names = ['value']
        elif isinstance(data, dict):
            # Single object or metadata
            if 'transactions' in data:
                self.raw_data = data['transactions']
                if self.raw_data and isinstance(self.raw_data[0], dict):
                    self.field_names = list(self.raw_data[0].keys())
            else:
                # Treat as single transaction
                self.raw_data = [data]
                self.field_names = list(data.keys())
        else:
            raise ValueError("Invalid JSON structure")
        
        self.detected_format = 'json'
    
    def _detect_fields(self):
        """Detect field types and suggest mappings"""
        if not self.raw_data:
            return
        
        self.detected_fields = []
        
        for field_name in self.field_names:
            # Get sample values
            samples = []
            for row in self.raw_data[:10]:
                if isinstance(row, dict):
                    val = row.get(field_name, '')
                elif isinstance(row, list):
                    idx = self.field_names.index(field_name)
                    val = row[idx] if idx < len(row) else ''
                else:
                    val = ''
                samples.append(val)
            
            # Analyze samples to suggest type
            suggested_type = self._suggest_field_type(field_name, samples)
            
            self.detected_fields.append({
                'name': field_name,
                'sample': str(samples[0]) if samples else '',
                'suggested_type': suggested_type
            })
    
    def _suggest_field_type(self, field_name: str, samples: List[Any]) -> str:
        """Suggest field type based on name and samples"""
        field_lower = field_name.lower()
        
        # Check field name patterns
        if any(x in field_lower for x in ['time', 'date', 'timestamp']):
            return 'timestamp'
        
        if any(x in field_lower for x in ['transaction', 'trans', 'txn', 'id', 'number']):
            return 'transaction_id'
        
        if any(x in field_lower for x in ['amount', 'total', 'price', 'cost', 'value']):
            return 'amount'
        
        if any(x in field_lower for x in ['terminal', 'register', 'pos', 'station']):
            return 'terminal_id'
        
        if any(x in field_lower for x in ['operator', 'user', 'cashier', 'employee']):
            return 'operator_id'
        
        if any(x in field_lower for x in ['item', 'product', 'sku', 'upc']):
            return 'items'
        
        if any(x in field_lower for x in ['tender', 'payment', 'method']):
            return 'tender_type'
        
        # Analyze sample values
        non_empty_samples = [s for s in samples if s and str(s).strip()]
        if not non_empty_samples:
            return 'ignore'
        
        sample_str = str(non_empty_samples[0])
        
        # Check if looks like timestamp
        if re.match(r'^\d{10,13}\.?\d*$', sample_str):  # Unix timestamp
            return 'timestamp'
        
        if re.match(r'^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', sample_str):  # Date
            return 'timestamp'
        
        # Check if looks like amount
        if re.match(r'^\$?[\d,]+\.?\d{0,2}$', sample_str):
            return 'amount'
        
        # Check if looks like ID
        if re.match(r'^[A-Z0-9_-]+$', sample_str) and len(sample_str) < 30:
            if 'terminal' in field_lower or 'register' in field_lower:
                return 'terminal_id'
            return 'transaction_id'
        
        return 'ignore'
    
    def _extract_transactions(self):
        """Extract and normalize transactions"""
        self.transactions = []
        
        for row in self.raw_data:
            transaction = {}
            
            if isinstance(row, dict):
                transaction = row.copy()
            elif isinstance(row, list):
                for i, field in enumerate(self.field_names):
                    if i < len(row):
                        transaction[field] = row[i]
            
            self.transactions.append(transaction)
    
    def _get_time_range(self) -> str:
        """Get time range of transactions"""
        if not self.transactions:
            return "Unknown"
        
        # Try to find timestamp field
        timestamp_field = None
        for field in self.detected_fields:
            if field['suggested_type'] == 'timestamp':
                timestamp_field = field['name']
                break
        
        if not timestamp_field:
            return f"1 - {len(self.transactions)} (sequence)"
        
        # Extract timestamps
        timestamps = []
        for trans in self.transactions:
            ts_value = trans.get(timestamp_field)
            if ts_value:
                try:
                    # Try parsing various formats
                    ts = self._parse_timestamp(str(ts_value))
                    if ts:
                        timestamps.append(ts)
                except:
                    pass
        
        if not timestamps:
            return f"1 - {len(self.transactions)} (sequence)"
        
        min_ts = min(timestamps)
        max_ts = max(timestamps)
        
        # Format nicely
        if isinstance(min_ts, datetime):
            return f"{min_ts.strftime('%Y-%m-%d %H:%M')} - {max_ts.strftime('%H:%M')}"
        else:
            return f"{min_ts} - {max_ts}"
    
    def _parse_timestamp(self, value: str) -> Optional[datetime]:
        """Parse timestamp from various formats"""
        # Unix timestamp
        if re.match(r'^\d{10,13}\.?\d*$', value):
            ts_float = float(value)
            if ts_float > 1e12:  # Milliseconds
                ts_float = ts_float / 1000
            return datetime.fromtimestamp(ts_float)
        
        # Try common formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%m/%d/%Y %H:%M:%S',
            '%m/%d/%Y, %H:%M:%S.%f',
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d-%m-%Y %H:%M:%S',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(value, fmt)
            except:
                pass
        
        return None
    
    def get_preview(self, limit: int = 5) -> Dict[str, Any]:
        """Get preview of parsed transactions"""
        return {
            'columns': self.field_names,
            'rows': self.transactions[:limit],
            'total': len(self.transactions)
        }
    
    def apply_field_mapping(self, field_mapping: Dict[str, str]) -> List[Dict[str, Any]]:
        """Apply field mapping and return normalized transactions"""
        normalized = []
        
        for trans in self.transactions:
            normalized_trans = {
                'raw_data': trans.copy()
            }
            
            for source_field, target_type in field_mapping.items():
                if target_type == 'ignore':
                    continue
                
                value = trans.get(source_field)
                if value is not None:
                    # Parse/convert value based on target type
                    if target_type == 'timestamp':
                        value = self._parse_timestamp(str(value))
                    elif target_type == 'amount':
                        value = self._parse_amount(str(value))
                    
                    normalized_trans[target_type] = value
            
            normalized.append(normalized_trans)
        
        return normalized
    
    def _parse_amount(self, value: str) -> float:
        """Parse amount from string"""
        # Remove currency symbols and commas
        clean = re.sub(r'[$,]', '', value)
        try:
            return float(clean)
        except:
            return 0.0


def parse_transaction_file(file_path: str) -> Dict[str, Any]:
    """
    Parse transaction file and return analysis
    
    Args:
        file_path: Path to transaction file
        
    Returns:
        Dictionary with analysis results
    """
    parser = TransactionParser(file_path)
    return parser.analyze()
