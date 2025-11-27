#!/usr/bin/env python3
"""
Transaction Analysis Report
Analyzes transaction data by vertical and terminal
"""
import sqlite3
from datetime import datetime, timedelta
from collections import defaultdict
import json

def get_vertical_from_terminal(terminal_id):
    """Extract vertical type from terminal ID"""
    if not terminal_id:
        return "unknown"
    
    # Parse terminal ID format: FL001_Register1, BK001_ATM1, QS001_Kiosk1
    parts = terminal_id.split('_')
    if len(parts) >= 2:
        prefix = parts[0][:2].upper()
        if prefix == 'FL':
            return 'retail'
        elif prefix == 'BK':
            return 'banking'
        elif prefix == 'QS':
            return 'qsr'
    
    return 'unknown'

def main():
    # Connect to database
    conn = sqlite3.connect('data/pos_simulator.db')
    cursor = conn.cursor()

    # Get today's date range
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = datetime.now()

    print('='*80)
    print('POS SIMULATOR - TRANSACTION ANALYSIS REPORT')
    print('='*80)
    print(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'Date Range: {today_start.strftime("%Y-%m-%d %H:%M")} - {today_end.strftime("%Y-%m-%d %H:%M")}')
    print('='*80)

    # Query transactions by terminal
    query = '''
    SELECT 
        terminal_id,
        COUNT(*) as transaction_count,
        MIN(created_at) as first_transaction,
        MAX(created_at) as last_transaction
    FROM transactions
    WHERE created_at >= ?
    GROUP BY terminal_id
    ORDER BY terminal_id
    '''

    cursor.execute(query, (today_start.isoformat(),))
    results = cursor.fetchall()

    if not results:
        print('\n⚠️  NO TRANSACTIONS FOUND TODAY')
        print('\nPossible reasons:')
        print('  • No terminals are currently running')
        print('  • Transaction generation is disabled')
        print('  • Database connection issue')
        
        # Check if there are any transactions in the database
        cursor.execute('SELECT COUNT(*) FROM transactions')
        total_all_time = cursor.fetchone()[0]
        print(f'\n📊 Total transactions in database (all time): {total_all_time}')
        
        if total_all_time > 0:
            # Get most recent transaction
            cursor.execute('SELECT terminal_id, created_at FROM transactions ORDER BY created_at DESC LIMIT 1')
            last_trans = cursor.fetchone()
            if last_trans:
                print(f'\n🕒 Last transaction:')
                print(f'   Terminal: {last_trans[0]}')
                print(f'   Date/Time: {last_trans[1]}')
    else:
        # Group by vertical
        vertical_stats = defaultdict(lambda: {'count': 0, 'terminals': []})
        
        print('\n📋 TRANSACTIONS BY TERMINAL')
        print('-'*80)
        print(f'{"Terminal ID":<30} {"Vertical":<12} {"Count":>8} {"First":>10} {"Last":>10}')
        print('-'*80)
        
        total_today = 0
        for row in results:
            terminal_id, count, first, last = row
            vertical = get_vertical_from_terminal(terminal_id)
            first_time = datetime.fromisoformat(first).strftime('%H:%M:%S')
            last_time = datetime.fromisoformat(last).strftime('%H:%M:%S')
            
            print(f'{terminal_id:<30} {vertical:<12} {count:>8} {first_time:>10} {last_time:>10}')
            
            vertical_stats[vertical]['count'] += count
            vertical_stats[vertical]['terminals'].append(terminal_id)
            total_today += count
        
        print('-'*80)
        print(f'{"TOTAL TODAY":<30} {"":12} {total_today:>8}')
        print('='*80)
        
        # Vertical summary
        print('\n📊 SUMMARY BY VERTICAL')
        print('-'*80)
        print(f'{"Vertical":<15} {"Terminals":>12} {"Transactions":>15} {"Avg/Terminal":>15}')
        print('-'*80)
        
        for vertical in sorted(vertical_stats.keys()):
            stats = vertical_stats[vertical]
            terminal_count = len(stats['terminals'])
            trans_count = stats['count']
            avg = trans_count / terminal_count if terminal_count > 0 else 0
            
            print(f'{vertical.upper():<15} {terminal_count:>12} {trans_count:>15} {avg:>15.1f}')
        
        print('='*80)

    # Last 7 days summary
    print('\n📈 LAST 7 DAYS TREND')
    print('-'*50)
    
    query_7days = '''
    SELECT 
        DATE(created_at) as date,
        COUNT(*) as transaction_count
    FROM transactions
    WHERE created_at >= ?
    GROUP BY DATE(created_at)
    ORDER BY date DESC
    '''

    seven_days_ago = today_start - timedelta(days=7)
    cursor.execute(query_7days, (seven_days_ago.isoformat(),))
    results_7days = cursor.fetchall()

    if results_7days:
        print(f'{"Date":<12} {"Transactions":>15}')
        print('-'*50)
        for row in results_7days:
            date, count = row
            print(f'{date:<12} {count:>15}')
    else:
        print('No transactions in last 7 days')
    
    print('='*80)

    # Recommendations
    print('\n💡 RECOMMENDATIONS')
    print('-'*80)
    
    if not results:
        print('❌ No data generation today')
        print('   → Start terminals from Multi-Vertical Dashboard')
        print('   → Configure transaction frequency in vertical configs')
        print('   → Verify health monitoring is active')
    elif total_today < 50:
        print('⚠️  Low transaction volume detected')
        print(f'   → Only {total_today} transactions today')
        print('   → Consider starting more terminals')
        print('   → Check transaction frequency settings')
    else:
        print('✅ Transaction generation looks healthy')
        print(f'   → {total_today} transactions generated today')
        print(f'   → {len(results)} terminals active')
    
    print('='*80)

    conn.close()

if __name__ == '__main__':
    main()
