"""
Transaction Replay Manager
Manages replay of pre-recorded transaction files synchronized with video
"""

import asyncio
import time
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import json

from .transaction_parser import TransactionParser


class TransactionReplaySession:
    """Manages a single replay session"""
    
    def __init__(self, session_id: str, config: Dict[str, Any], transactions: List[Dict]):
        self.id = session_id
        self.config = config
        self.transactions = transactions
        self.start_time = None
        self.sent_count = 0
        self.total_amount = 0.0
        self.is_running = False
        self.task = None
        
    async def start(self):
        """Start replay"""
        self.is_running = True
        self.start_time = time.time()
        self.task = asyncio.create_task(self._replay_loop())
        print(f"🎬 Started replay session: {self.id}")
        
    async def stop(self):
        """Stop replay"""
        self.is_running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        print(f"⏹ Stopped replay session: {self.id}")
        
    async def _replay_loop(self):
        """Main replay loop"""
        try:
            while self.is_running:
                await self._replay_once()
                
                if not self.config.get('loop', True):
                    break
                    
                # Reset for next loop
                self.sent_count = 0
                await asyncio.sleep(1)  # Brief pause between loops
                
        except asyncio.CancelledError:
            print(f"🔴 Replay cancelled: {self.id}")
            raise
        except Exception as e:
            print(f"[ERROR] Replay error: {e}")
            self.is_running = False
            
    async def _replay_once(self):
        """Replay transactions once"""
        if not self.transactions:
            return
            
        # Get first transaction timestamp as baseline
        first_timestamp = self._get_timestamp(self.transactions[0])
        loop_start_time = time.time()
        
        alignment = self.config.get('alignment', 'relative')
        
        for trans in self.transactions:
            if not self.is_running:
                break
                
            # Calculate when to send this transaction
            trans_timestamp = self._get_timestamp(trans)
            
            if alignment == 'relative':
                # Send relative to first transaction
                if first_timestamp and trans_timestamp:
                    delay = trans_timestamp - first_timestamp
                    target_time = loop_start_time + delay
                    
                    # Wait until target time
                    wait_time = target_time - time.time()
                    if wait_time > 0:
                        await asyncio.sleep(wait_time)
            else:
                # Absolute timing (not implemented yet)
                await asyncio.sleep(0.1)
            
            # Send transaction
            await self._send_transaction(trans)
            self.sent_count += 1
            
            # Track amount
            amount = trans.get('amount', 0)
            if amount:
                self.total_amount += float(amount)
        
    def _get_timestamp(self, trans: Dict) -> Optional[float]:
        """Extract timestamp from transaction"""
        ts_value = trans.get('timestamp')
        if not ts_value:
            return None
            
        if isinstance(ts_value, datetime):
            return ts_value.timestamp()
        
        try:
            return float(ts_value)
        except:
            return None
            
    async def _send_transaction(self, trans: Dict):
        """Send transaction to target system"""
        # Get terminals from config
        terminals = self.config.get('terminals', [])
        vertical = self.config.get('vertical', 'retail')
        
        if not terminals:
            print(f"[WARNING] No terminals configured for replay")
            return
        
        # Build transaction data
        transaction_data = {
            'vertical': vertical,
            'terminals': terminals,
            'data': trans.get('raw_data', trans)
        }
        
        print(f"💳 Sending transaction {self.sent_count + 1}: {trans.get('transaction_id', 'unknown')}")
        
        # TODO: Call actual transaction sender
        # For now just simulate
        await asyncio.sleep(0.01)
        
    def get_status(self) -> Dict[str, Any]:
        """Get current replay status"""
        runtime = time.time() - self.start_time if self.start_time else 0
        
        return {
            'id': self.id,
            'is_running': self.is_running,
            'sent': self.sent_count,
            'total': len(self.transactions),
            'total_amount': self.total_amount,
            'runtime': runtime,
            'current_time': runtime,
            'duration': self._estimate_duration()
        }
        
    def _estimate_duration(self) -> float:
        """Estimate total duration based on timestamps"""
        if len(self.transactions) < 2:
            return 0
            
        first_ts = self._get_timestamp(self.transactions[0])
        last_ts = self._get_timestamp(self.transactions[-1])
        
        if first_ts and last_ts:
            return last_ts - first_ts
            
        return len(self.transactions) * 5  # Fallback estimate


class TransactionReplayManager:
    """Manages all transaction replay sessions"""
    
    def __init__(self, storage_dir: str = "data/transaction_replays"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.transaction_sets: Dict[str, Dict] = {}
        self.parsers: Dict[str, TransactionParser] = {}
        self.active_sessions: Dict[str, TransactionReplaySession] = {}
        
        print("📁 Transaction Replay Manager initialized")
        
    def upload_file(self, file_path: str, original_filename: str) -> Dict[str, Any]:
        """Upload and analyze transaction file"""
        try:
            # Generate unique ID
            set_id = str(uuid.uuid4())
            
            # Parse file
            parser = TransactionParser(file_path)
            analysis = parser.analyze()
            
            # Store parser
            self.parsers[set_id] = parser
            
            # Store metadata
            self.transaction_sets[set_id] = {
                'id': set_id,
                'filename': original_filename,
                'file_path': file_path,
                'uploaded_at': datetime.now().isoformat(),
                **analysis
            }
            
            print(f"[SUCCESS] Uploaded and analyzed: {original_filename}")
            print(f"   Format: {analysis['format']}")
            print(f"   Transactions: {analysis['transaction_count']}")
            print(f"   Fields: {len(analysis['detected_fields'])}")
            
            return {
                'success': True,
                'data': self.transaction_sets[set_id]
            }
            
        except Exception as e:
            print(f"[ERROR] Upload error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_transaction_set(self, set_id: str) -> Optional[Dict]:
        """Get transaction set metadata"""
        return self.transaction_sets.get(set_id)
    
    def get_all_sets(self) -> List[Dict]:
        """Get all transaction sets"""
        return list(self.transaction_sets.values())
    
    def get_preview(self, set_id: str) -> Dict[str, Any]:
        """Get preview of transactions"""
        parser = self.parsers.get(set_id)
        if not parser:
            return {'error': 'Transaction set not found'}
        
        return parser.get_preview()
    
    def save_config(self, set_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Save replay configuration"""
        try:
            if set_id not in self.transaction_sets:
                return {'success': False, 'error': 'Transaction set not found'}
            
            # Store config
            self.transaction_sets[set_id]['config'] = config
            
            # Save to disk
            config_path = self.storage_dir / f"{set_id}_config.json"
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            print(f"💾 Saved config for: {set_id}")
            
            return {'success': True}
            
        except Exception as e:
            print(f"[ERROR] Config save error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def start_replay(self, set_id: str) -> Dict[str, Any]:
        """Start replay session"""
        try:
            if set_id not in self.transaction_sets:
                return {'success': False, 'error': 'Transaction set not found'}
            
            trans_set = self.transaction_sets[set_id]
            config = trans_set.get('config', {})
            
            if not config.get('video_file'):
                return {'success': False, 'error': 'No video file configured'}
            
            # Get parser and apply field mapping
            parser = self.parsers.get(set_id)
            if not parser:
                return {'success': False, 'error': 'Parser not found'}
            
            field_mapping = config.get('field_mapping', {})
            transactions = parser.apply_field_mapping(field_mapping)
            
            # Create session
            session_id = str(uuid.uuid4())
            session = TransactionReplaySession(session_id, config, transactions)
            
            # Store session
            self.active_sessions[session_id] = session
            
            # Start replay
            await session.start()
            
            return {
                'success': True,
                'data': {
                    'id': session_id,
                    'filename': trans_set['filename'],
                    'vertical': config.get('vertical'),
                    'video_file': config.get('video_file'),
                    'alignment': config.get('alignment', 'relative'),
                    'loop': config.get('loop', True),
                    'total_transactions': len(transactions)
                }
            }
            
        except Exception as e:
            print(f"[ERROR] Start replay error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def stop_replay(self, session_id: str) -> Dict[str, Any]:
        """Stop replay session"""
        try:
            session = self.active_sessions.get(session_id)
            if not session:
                return {'success': False, 'error': 'Session not found'}
            
            await session.stop()
            del self.active_sessions[session_id]
            
            return {'success': True}
            
        except Exception as e:
            print(f"[ERROR] Stop replay error: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """Get replay session status"""
        session = self.active_sessions.get(session_id)
        if not session:
            return {'success': False, 'error': 'Session not found'}
        
        return {
            'success': True,
            'data': session.get_status()
        }
    
    def delete_transaction_set(self, set_id: str) -> Dict[str, Any]:
        """Delete transaction set"""
        try:
            if set_id not in self.transaction_sets:
                return {'success': False, 'error': 'Transaction set not found'}
            
            # Remove from memory
            del self.transaction_sets[set_id]
            if set_id in self.parsers:
                del self.parsers[set_id]
            
            # Remove config file
            config_path = self.storage_dir / f"{set_id}_config.json"
            if config_path.exists():
                config_path.unlink()
            
            print(f"🗑️ Deleted transaction set: {set_id}")
            
            return {'success': True}
            
        except Exception as e:
            print(f"[ERROR] Delete error: {e}")
            return {'success': False, 'error': str(e)}


# Global instance
replay_manager = TransactionReplayManager()
