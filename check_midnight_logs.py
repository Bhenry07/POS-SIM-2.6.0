"""
Check Midnight Logs
Quick script to analyze midnight diagnostic logs and determine if the server survived midnight
"""
from pathlib import Path
from datetime import datetime, timedelta
import re

def check_midnight_logs():
    log_dir = Path(__file__).parent / 'logs'
    midnight_log = log_dir / 'midnight_diagnostics.log'
    main_log = log_dir / 'pos_sim_ui.log'
    
    print("=" * 70)
    print("MIDNIGHT FREEZE DIAGNOSTIC REPORT")
    print("=" * 70)
    print()
    
    # Check if midnight diagnostic log exists
    if not midnight_log.exists():
        print("❌ Midnight diagnostic log not found!")
        print(f"   Expected at: {midnight_log}")
        print("   The server may not have run through midnight yet.")
        return
    
    print("✅ Midnight diagnostic log found")
    print()
    
    # Read and analyze midnight log
    try:
        with open(midnight_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if not lines:
            print("⚠️  Midnight log is empty - server may not have reached midnight yet")
            return
        
        print(f"📊 Total midnight log entries: {len(lines)}")
        print()
        
        # Look for key events
        date_changes = [l for l in lines if 'DATE_CHANGE' in l]
        heartbeat_success = [l for l in lines if 'HEARTBEAT_SUCCESS' in l]
        heartbeat_failed = [l for l in lines if 'HEARTBEAT_FAILED' in l]
        midnight_complete = [l for l in lines if 'MIDNIGHT_COMPLETE' in l]
        errors = [l for l in lines if 'ERROR' in l]
        
        print("KEY EVENTS:")
        print("-" * 70)
        
        if date_changes:
            print(f"✅ Date change detected: {len(date_changes)} time(s)")
            for line in date_changes[-3:]:  # Show last 3
                print(f"   {line.strip()}")
        else:
            print("⚠️  No date change detected yet")
        
        print()
        
        if heartbeat_success:
            print(f"✅ Heartbeat successful: {len(heartbeat_success)} time(s)")
            for line in heartbeat_success[-3:]:
                print(f"   {line.strip()}")
        
        if heartbeat_failed:
            print(f"❌ Heartbeat FAILED: {len(heartbeat_failed)} time(s)")
            for line in heartbeat_failed:
                print(f"   {line.strip()}")
        
        print()
        
        if midnight_complete:
            print(f"✅ Midnight transition completed: {len(midnight_complete)} time(s)")
            for line in midnight_complete[-3:]:
                print(f"   {line.strip()}")
        else:
            print("⚠️  Midnight transition not completed yet")
        
        print()
        
        if errors:
            print(f"❌ ERRORS detected: {len(errors)}")
            for line in errors[:5]:  # Show first 5
                print(f"   {line.strip()}")
        else:
            print("✅ No errors in midnight log")
        
        print()
        print("-" * 70)
        
        # Overall assessment
        print()
        print("OVERALL ASSESSMENT:")
        print("-" * 70)
        
        if midnight_complete and not errors and not heartbeat_failed:
            print("✅ ✅ ✅ SERVER SUCCESSFULLY SURVIVED MIDNIGHT! ✅ ✅ ✅")
            print()
            print("The midnight freeze issue appears to be FIXED!")
            print("The server transitioned through midnight without issues.")
        elif date_changes and not midnight_complete:
            print("⚠️  Midnight transition started but not completed")
            print("Check if server is still running.")
        elif errors or heartbeat_failed:
            print("❌ ISSUES DETECTED DURING MIDNIGHT")
            print("Review errors above for details.")
        else:
            print("⏳ Waiting for midnight to occur...")
            print("Run this script again after 00:15 AM")
        
        print()
        
        # Show last few log entries
        print("LAST 10 LOG ENTRIES:")
        print("-" * 70)
        for line in lines[-10:]:
            print(line.rstrip())
        
    except Exception as e:
        print(f"❌ Error reading midnight log: {e}")
    
    print()
    print("=" * 70)
    
    # Check main application log for midnight messages
    if main_log.exists():
        print()
        print("CHECKING MAIN APPLICATION LOG...")
        print("-" * 70)
        try:
            with open(main_log, 'r', encoding='utf-8') as f:
                # Read last 1000 lines
                lines = f.readlines()[-1000:]
            
            midnight_msgs = [l for l in lines if 'MIDNIGHT' in l.upper()]
            if midnight_msgs:
                print(f"Found {len(midnight_msgs)} midnight-related messages:")
                for msg in midnight_msgs[-5:]:  # Show last 5
                    print(f"  {msg.strip()}")
            else:
                print("No midnight messages in main log")
        except Exception as e:
            print(f"Could not read main log: {e}")

if __name__ == '__main__':
    check_midnight_logs()
