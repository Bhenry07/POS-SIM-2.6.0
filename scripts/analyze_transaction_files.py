#!/usr/bin/env python3
"""
Transaction File Analysis Report
Analyzes transaction files from the outgoing directory
"""
import os
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
import re

def parse_transaction_file(filename):
    """Extract information from transaction filename"""
    # Format: timestamp_protocol_host_port_type.txt
    # Example: 1763661478117_TCP_192.168.1.72_1004_TEXT.txt
    
    parts = filename.replace('.txt', '').split('_')
    if len(parts) >= 4:
        timestamp_ms = int(parts[0])
        dt = datetime.fromtimestamp(timestamp_ms / 1000.0)
        protocol = parts[1] if len(parts) > 1 else 'UNKNOWN'
        host = parts[2] if len(parts) > 2 else 'UNKNOWN'
        port = parts[3] if len(parts) > 3 else 'UNKNOWN'
        
        # Try to determine terminal/vertical from file content if possible
        return {
            'timestamp': dt,
            'protocol': protocol,
            'host': host,
            'port': port,
            'filename': filename
        }
    return None

def analyze_transaction_content(filepath):
    """Read transaction file and extract terminal info"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
            # Look for terminal ID patterns
            terminal_match = re.search(r'(FL\d+_\w+|BK\d+_\w+|QS\d+_\w+)', content)
            terminal_id = terminal_match.group(1) if terminal_match else None
            
            # Look for vertical indicator
            vertical = 'unknown'
            if terminal_id:
                if terminal_id.startswith('FL'):
                    vertical = 'retail'
                elif terminal_id.startswith('BK'):
                    vertical = 'banking'
                elif terminal_id.startswith('QS'):
                    vertical = 'qsr'
            
            return terminal_id, vertical, len(content)
    except Exception as e:
        return None, 'error', 0

def main():
    outgoing_dir = Path('data/outgoing')
    
    print('='*80)
    print('POS SIMULATOR - TRANSACTION FILE ANALYSIS REPORT')
    print('='*80)
    print(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'Analyzing: {outgoing_dir}')
    print('='*80)
    
    # Get all transaction files
    txt_files = list(outgoing_dir.glob('*.txt'))
    
    if not txt_files:
        print('\n⚠️  NO TRANSACTION FILES FOUND')
        print('\nThe outgoing directory is empty.')
        print('Transactions may be sent directly without file storage.')
        return
    
    print(f'\n📁 Found {len(txt_files)} transaction files')
    
    # Analyze by date
    today = datetime.now().date()
    date_stats = defaultdict(lambda: {'count': 0, 'terminals': set(), 'verticals': defaultdict(int)})
    terminal_stats = defaultdict(lambda: {'count': 0, 'dates': set(), 'vertical': 'unknown'})
    vertical_stats = defaultdict(lambda: {'count': 0, 'terminals': set()})
    
    # Sample files for detailed analysis (last 50)
    sample_size = min(50, len(txt_files))
    sample_files = sorted(txt_files, key=lambda f: f.stat().st_mtime, reverse=True)[:sample_size]
    
    print(f'\n🔍 Analyzing sample of {sample_size} most recent files...')
    
    for filepath in sample_files:
        info = parse_transaction_file(filepath.name)
        if info:
            trans_date = info['timestamp'].date()
            terminal_id, vertical, size = analyze_transaction_content(filepath)
            
            date_stats[trans_date]['count'] += 1
            if terminal_id:
                date_stats[trans_date]['terminals'].add(terminal_id)
                date_stats[trans_date]['verticals'][vertical] += 1
                terminal_stats[terminal_id]['count'] += 1
                terminal_stats[terminal_id]['dates'].add(trans_date)
                terminal_stats[terminal_id]['vertical'] = vertical
                vertical_stats[vertical]['count'] += 1
                vertical_stats[vertical]['terminals'].add(terminal_id)
    
    # Display by date
    print('\n📅 TRANSACTIONS BY DATE (Sample Analysis)')
    print('-'*80)
    print(f'{"Date":<12} {"Files":>8} {"Terminals":>12} {"Verticals":>15}')
    print('-'*80)
    
    for date in sorted(date_stats.keys(), reverse=True):
        stats = date_stats[date]
        terminal_count = len(stats['terminals'])
        vertical_summary = ', '.join([f"{v}:{c}" for v, c in stats['verticals'].items()])
        
        date_str = date.strftime('%Y-%m-%d')
        if date == today:
            date_str += ' (TODAY)'
        
        print(f'{date_str:<12} {stats["count"]:>8} {terminal_count:>12} {vertical_summary:>15}')
    
    print('='*80)
    
    # Display by terminal
    if terminal_stats:
        print('\n🖥️  TRANSACTIONS BY TERMINAL (Sample Analysis)')
        print('-'*80)
        print(f'{"Terminal ID":<25} {"Vertical":<12} {"Count":>10} {"Days Active":>12}')
        print('-'*80)
        
        for terminal_id in sorted(terminal_stats.keys()):
            stats = terminal_stats[terminal_id]
            print(f'{terminal_id:<25} {stats["vertical"]:<12} {stats["count"]:>10} {len(stats["dates"]):>12}')
        
        print('='*80)
    
    # Display by vertical
    if vertical_stats:
        print('\n📊 TRANSACTIONS BY VERTICAL (Sample Analysis)')
        print('-'*80)
        print(f'{"Vertical":<15} {"Terminals":>12} {"Transactions":>15}')
        print('-'*80)
        
        total_trans = 0
        for vertical in sorted(vertical_stats.keys()):
            stats = vertical_stats[vertical]
            terminal_count = len(stats['terminals'])
            print(f'{vertical.upper():<15} {terminal_count:>12} {stats["count"]:>15}')
            total_trans += stats['count']
        
        print('-'*80)
        print(f'{"TOTAL":<15} {"":12} {total_trans:>15}')
        print('='*80)
    
    # All files date range
    oldest = min(txt_files, key=lambda f: f.stat().st_mtime)
    newest = min(txt_files, key=lambda f: f.stat().st_mtime)
    
    oldest_date = datetime.fromtimestamp(oldest.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
    newest_date = datetime.fromtimestamp(newest.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
    
    print(f'\n📈 OVERALL FILE STATISTICS')
    print('-'*80)
    print(f'Total transaction files: {len(txt_files)}')
    print(f'Oldest file: {oldest_date}')
    print(f'Newest file: {newest_date}')
    
    # Today's files
    today_files = [f for f in txt_files if datetime.fromtimestamp(f.stat().st_mtime).date() == today]
    print(f'\n📍 Today ({today.strftime("%Y-%m-%d")}):')
    print(f'   Files created: {len(today_files)}')
    
    if len(today_files) == 0:
        print('\n⚠️  NO TRANSACTIONS TODAY')
        print('\n💡 RECOMMENDATIONS:')
        print('   → Check if terminals are running (Multi-Vertical Dashboard)')
        print('   → Verify transaction frequency settings in vertical configs')
        print('   → Review health monitoring alerts')
        print('   → Check application logs for errors')
    else:
        print(f'\n✅ Transaction generation active today')
    
    print('='*80)

if __name__ == '__main__':
    main()
