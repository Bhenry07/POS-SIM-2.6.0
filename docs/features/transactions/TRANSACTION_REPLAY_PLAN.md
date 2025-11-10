# Transaction File Replay System - Implementation Plan

## 📊 **What You Have**

### **1. ATM/Teller Data (Banking)**
- **Format:** CSV files with timestamped transactions
- **Files:** `security_atm_extract_*.csv`, `security_teller_extract_*.csv`
- **Structure:** 
  ```csv
  2/20/2015, 15:29:22.000000,0,9919,36,199,0,0,0,0,0,0,0,ATM432
  ```
- **Key Info:** Timestamp, Account, Transaction Type, Amount, Terminal ID

### **2. Convenience Store Data (QSR/Retail)**
- **Format:** Text files with structured transaction data
- **Files:** `data_[start]_[end]_[guid].txt`
- **Metadata:** `meta_[guid].json` (has terminal/site info)
- **Structure:**
  ```
  1551805504.157 TransactionNumber: 4959, EventTime: 03-05-2019 11:05:48.000\n
  1551805504.163 TerminalNumber: 1, OperatorId: 1\n
  1551805510.441 1. BUSH 25 OZ 018200250033 $2.29\n
  ```
- **Key Info:** Unix timestamp, Items, Amounts, Terminal/Operator

---

## 🎯 **Proposed Solution: Transaction Replay Module**

### **Architecture:**

```
┌─────────────────────────────────────────────────────┐
│         Transaction Replay System                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │  1. Upload/Import Transaction Files           │ │
│  │     - CSV (Banking)                            │ │
│  │     - TXT (Retail/QSR)                         │ │
│  │     - JSON (existing format)                   │ │
│  └───────────────────────────────────────────────┘ │
│                   ↓                                 │
│  ┌───────────────────────────────────────────────┐ │
│  │  2. Parse & Normalize                          │ │
│  │     - Extract timestamps                       │ │
│  │     - Parse transaction data                   │ │
│  │     - Convert to unified format                │ │
│  └───────────────────────────────────────────────┘ │
│                   ↓                                 │
│  ┌───────────────────────────────────────────────┐ │
│  │  3. Match to Videos                            │ │
│  │     - Auto-match by date/time                  │ │
│  │     - Manual pairing interface                 │ │
│  │     - Calculate relative timestamps            │ │
│  └───────────────────────────────────────────────┘ │
│                   ↓                                 │
│  ┌───────────────────────────────────────────────┐ │
│  │  4. Replay Engine                              │ │
│  │     - Start video + transactions together      │ │
│  │     - Send to recorder at exact timestamps     │ │
│  │     - Loop with video                          │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 🔧 **Implementation Details**

### **Option A: New "Transaction Replay" Page** (Recommended)

**Navigation:**
```
Multi-Vertical Management → Transaction Replay Studio
```

**Page Sections:**

1. **Upload Section**
   - Drag-drop transaction files
   - Auto-detect format (CSV/TXT/JSON)
   - Display parsed preview

2. **Video Matching Section**
   - List uploaded transaction sets
   - Dropdown to select video
   - Auto-suggest by date/time overlap

3. **Timeline Preview**
   - Visual timeline showing transactions
   - Video playback scrubber
   - Transaction markers on timeline

4. **Replay Controls**
   - Start/Stop button
   - Speed control (1x, 2x, 0.5x)
   - Loop mode toggle

---

### **Option B: Add to Vertical Config Editor**

Add 4th transaction mode:
- ☑ Random Generated Transactions
- ☑ AI Sync Transactions
- ☑ **Transaction File Replay** ← NEW
- ☑ Disabled

**Config Structure:**
```json
{
  "transaction_control": {
    "transaction_mode": "file_replay",
    "replay_settings": {
      "transaction_file": "atm_2015-02-20.csv",
      "file_format": "banking_csv",
      "video_file": "atm_demo.mp4",
      "time_alignment": "absolute",  // or "relative"
      "loop_enabled": true
    }
  }
}
```

---

## 📁 **File Parsers Needed**

### **1. Banking CSV Parser**
```python
# Input: security_atm_extract_2015-02-20.csv
# Output: Normalized transaction array

def parse_banking_csv(file_path):
    transactions = []
    with open(file_path) as f:
        for line in f:
            parts = line.split(',')
            transactions.append({
                'timestamp': parse_datetime(parts[0]),
                'account': parts[1],
                'type_code': int(parts[4]),
                'amount': float(parts[8]) if parts[8] else 0,
                'terminal_id': parts[12],
                'original_data': parts
            })
    return transactions
```

### **2. Retail TXT Parser**
```python
# Input: data_*.txt files
# Output: Normalized transaction array

def parse_retail_txt(file_path):
    transactions = []
    current_transaction = {}
    
    with open(file_path) as f:
        for line in f:
            timestamp, data = line.split(' ', 1)
            
            if 'TransactionNumber' in data:
                if current_transaction:
                    transactions.append(current_transaction)
                current_transaction = {
                    'timestamp': float(timestamp),
                    'items': [],
                    'terminal': None
                }
            elif 'TerminalNumber' in data:
                current_transaction['terminal'] = extract_terminal(data)
            elif '$' in data:
                current_transaction['items'].append(extract_item(data))
            elif 'TotalAmount' in data:
                current_transaction['total'] = extract_amount(data)
    
    return transactions
```

### **3. JSON Parser** (Already supported)
```python
# Existing format from your system
```

---

## 🎬 **Replay Logic**

### **Time Alignment Options:**

**1. Absolute Time (Video has real timestamps)**
```
Transaction Time: 2015-02-20 15:29:22
Video Start:      2015-02-20 15:29:00
→ Send transaction at 22 seconds into video
```

**2. Relative Time (Video doesn't match transaction times)**
```
First Transaction: 2015-02-20 15:29:22  → 0s in video
Next Transaction:  2015-02-20 15:29:42  → 20s in video
Next Transaction:  2015-02-20 15:32:15  → 173s in video
```

**3. Manual Offset**
```
Transaction Time: 15:29:22
User sets:        "First transaction at 5s in video"
→ All timestamps shifted by offset
```

---

## 🔄 **Replay Flow**

```python
class TransactionReplayManager:
    
    async def start_replay(self, replay_config):
        """Start synchronized replay of video + transactions"""
        
        # 1. Load transaction file
        transactions = self.load_transactions(replay_config['transaction_file'])
        
        # 2. Start RTSP video stream
        rtsp_url = replay_config['rtsp_url']
        video_file = replay_config['video_file']
        await rtsp_manager.start_stream(rtsp_url, video_file)
        
        # 3. Calculate timing
        video_start_time = time.time()
        first_transaction_time = transactions[0]['timestamp']
        
        # 4. Loop through transactions
        for transaction in transactions:
            # Calculate when to send
            relative_time = transaction['timestamp'] - first_transaction_time
            target_time = video_start_time + relative_time
            
            # Wait until time
            await asyncio.sleep(target_time - time.time())
            
            # Send transaction
            await self.send_transaction(transaction, replay_config)
        
        # 5. Loop if enabled
        if replay_config['loop_enabled']:
            await self.start_replay(replay_config)  # Restart
```

---

## 🎨 **UI Mockup**

### **Transaction Replay Studio Page**

```
┌─────────────────────────────────────────────────────────────┐
│  📁 Transaction Replay Studio                               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  📤 Upload Transaction Files                          │ │
│  │                                                       │ │
│  │  [Drag files here or click to browse]                │ │
│  │                                                       │ │
│  │  Supported: CSV, TXT, JSON                           │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  📋 Loaded Transaction Sets                           │ │
│  ├───────────────────────────────────────────────────────┤ │
│  │                                                       │ │
│  │  ✓ ATM_2015-02-20.csv                                │ │
│  │    - 245 transactions                                │ │
│  │    - Time: 15:29:22 - 18:47:09                       │ │
│  │    - Video: atm_demo.mp4 ▼                           │ │
│  │    - Alignment: Relative ▼                           │ │
│  │    [⚙ Configure] [▶ Replay] [🗑 Delete]              │ │
│  │                                                       │ │
│  │  ✓ CStore_2019-03-05.txt                             │ │
│  │    - 312 transactions                                │ │
│  │    - Time: 11:05:48 - 22:13:45                       │ │
│  │    - Video: retail_store1.mp4 ▼                      │ │
│  │    [⚙ Configure] [▶ Replay] [🗑 Delete]              │ │
│  │                                                       │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  🎬 Active Replay                                     │ │
│  ├───────────────────────────────────────────────────────┤ │
│  │                                                       │ │
│  │  📹 Video: atm_demo.mp4                              │ │
│  │  📄 Transactions: ATM_2015-02-20.csv                 │ │
│  │                                                       │ │
│  │  ━━━━━━━●━━━━━━━━━━━━━━━━ 02:15 / 05:30            │ │
│  │  ↑ ↑   ↑   ↑  ↑                                      │ │
│  │  Transaction markers                                 │ │
│  │                                                       │ │
│  │  Next: Transaction #45 at 02:18                      │ │
│  │        $250 withdrawal, Account ***4532              │ │
│  │                                                       │ │
│  │  [⏸ Pause] [⏹ Stop] Speed: 1.0x ▼ Loop: ☑          │ │
│  │                                                       │ │
│  │  Stats:                                              │ │
│  │  • Sent: 44 / 245 transactions                       │ │
│  │  • Total Amount: $12,450.32                          │ │
│  │  • Runtime: 02:15 / 05:30                            │ │
│  │                                                       │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📝 **Data Flow Example**

### **Banking Replay:**

**1. Upload CSV:**
```
security_atm_extract_2015-02-20.csv
```

**2. Parser extracts:**
```json
[
  {
    "timestamp": "2015-02-20 15:29:22",
    "account": "****9919",
    "type": "withdrawal",
    "amount": 0,
    "terminal": "ATM432"
  },
  {
    "timestamp": "2015-02-20 15:29:42",
    "account": "****9919",
    "type": "balance_inquiry",
    "amount": 0,
    "terminal": "ATM432"
  }
]
```

**3. User pairs with video:**
```
Video: banking_atm_demo.mp4 (Duration: 5:30)
```

**4. System calculates timing:**
```
First transaction: 15:29:22 → 0s in video
Second transaction: 15:29:42 → 20s in video
Third transaction: 15:32:15 → 173s in video
```

**5. Replay starts:**
```
t=0s:    Start video, send first transaction
t=20s:   Send second transaction  
t=173s:  Send third transaction
...
t=330s:  Video ends, loop back to 0s
```

---

## 🛠️ **Implementation Steps**

### **Phase 1: File Upload & Parsing**
1. Create upload page/section
2. Build CSV parser for banking data
3. Build TXT parser for retail data
4. Display parsed preview

### **Phase 2: Video Pairing**
1. UI to select video for transaction set
2. Time alignment options (absolute/relative/manual)
3. Preview timeline with markers

### **Phase 3: Replay Engine**
1. Create `TransactionReplayManager` service
2. Integrate with RTSP streamer
3. Transaction sending at calculated times
4. Looping support

### **Phase 4: UI & Controls**
1. Start/Stop/Pause controls
2. Speed adjustment
3. Progress display
4. Statistics panel

---

## 🎯 **Key Features**

✅ **Multiple Format Support** - CSV, TXT, JSON  
✅ **Auto-Detection** - Identifies format automatically  
✅ **Flexible Timing** - Absolute, relative, or manual offset  
✅ **Video Sync** - Transactions fire at exact video times  
✅ **Looping** - Replay continuously with video  
✅ **Statistics** - Track sent transactions, amounts  
✅ **Standalone Module** - Doesn't affect existing features  

---

## ❓ **Decisions Needed**

1. **UI Location:**
   - ☐ New "Transaction Replay Studio" page?
   - ☐ Add to existing Vertical Config Editor?
   - ☐ Both (page for setup, config for runtime)?

2. **Storage:**
   - Where to store uploaded files?
   - `data/verticals/{type}/transaction_replays/`?
   - Or centralized `data/transaction_replays/`?

3. **Transaction Format:**
   - Convert to your existing transaction format?
   - Or send in original format?

4. **Integration:**
   - Works with existing verticals (retail, banking, qsr)?
   - Or separate "replay" vertical type?

---

## 🚀 **Quick Start Plan**

**Minimal MVP:**
1. Upload CSV/TXT file
2. Parse and preview
3. Select video manually
4. Click "Start Replay"
5. Send transactions at relative times
6. Loop with video

**Advanced Features (Later):**
- Auto-match by timestamp
- Timeline scrubber
- Speed controls
- Multiple simultaneous replays
- Transaction filtering/editing

---

**Ready to start?** Tell me:
1. Which format to tackle first (Banking CSV or Retail TXT)?
2. Where you want the UI (new page or config editor)?
3. Should I start with MVP or full featured?

🎬 Let's make it happen!
