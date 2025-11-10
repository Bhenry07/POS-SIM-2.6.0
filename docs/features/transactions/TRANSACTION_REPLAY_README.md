# 🎬 Transaction Replay Studio

## ✨ Overview

**Transaction Replay Studio** is a powerful new feature that allows you to replay pre-recorded transaction data synchronized with video feeds. 

### **Key Features:**

✅ **Dynamic File Parsing** - AI automatically analyzes CSV, TXT, and JSON files of any structure  
✅ **Smart Field Detection** - Automatically detects timestamps, amounts, terminal IDs, etc.  
✅ **Video Synchronization** - Transactions fire at exact timestamps relative to video playback  
✅ **Multi-Format Support** - Works with Banking CSVs, Retail TXT files, and JSON  
✅ **Flexible Timing** - Choose relative or absolute time alignment  
✅ **Loop Mode** - Continuously replay transactions with video  
✅ **Live Monitoring** - Real-time stats and progress tracking  

---

## 🚀 Quick Start

### **1. Access the Page**

Navigate to: **http://localhost:8090/transaction-replay**

### **2. Upload Your Transaction Files**

- **Banking:** `security_atm_extract_*.csv` or `security_teller_extract_*.csv`
- **Retail/QSR:** `data_*.txt` files (with metadata JSON)
- **Any Format:** CSV, TXT, or JSON with transaction data

Drag & drop or click to browse. The AI will automatically:
- Detect file structure
- Identify transaction fields
- Extract timestamps
- Count transactions

### **3. Configure Replay**

Click "⚙️ Configure" on your uploaded file:

1. **Review Field Mapping:** AI pre-selects field types (timestamp, amount, terminal ID, etc.)
2. **Select Vertical:** Choose retail, banking, or QSR
3. **Pick Video:** Select which video to sync with
4. **Time Alignment:**
   - **Relative:** First transaction starts at 0s (recommended)
   - **Absolute:** Match exact timestamps
5. **Loop Mode:** Enable to repeat continuously
6. **Target Terminals:** Specify where to send transactions

### **4. Start Replay**

Click "▶️ Save & Start Replay"

Watch real-time stats:
- Transactions sent
- Total amount
- Runtime
- Progress bar

---

## 📁 Supported File Formats

### **Banking CSV (ATM/Teller)**

```csv
2/20/2015, 15:29:22.000000,0,9919,36,199,0,0,0,0,0,0,0,ATM432
2/20/2015, 15:29:42.000000,0,9919,50,200,14,30,0,0,0,1,281,ATM432
```

**AI Detects:**
- Date/time format
- Account numbers
- Transaction type codes
- Amounts
- Terminal IDs

---

### **Retail/QSR TXT (POS)**

```
1551805504.157 TransactionNumber: 4959, EventTime: 03-05-2019 11:05:48.000\n
1551805504.163 TerminalNumber: 1, OperatorId: 1\n
1551805510.441 1. BUSH 25 OZ 018200250033 $2.29\n
1551805517.336 2. 2078 WEEKL 817522020788 $2.00\n
1551805521.965 TotalAmount: $4.48\n
```

**AI Detects:**
- Unix timestamps
- Transaction numbers
- Items and prices
- Total amounts
- Terminal/Operator IDs

---

### **JSON Format**

```json
[
  {
    "$type": "PosTransaction",
    "terminalId": "POSSIM",
    "operator": "1000",
    "items": [...],
    "amount": 11.54,
    "internalStartUTC": 1760618630047,
    "protocolId": "POSSimulator.Custom"
  }
]
```

**AI Detects:**
- JSON structure
- Nested objects
- Timestamp formats
- Transaction data

---

## 🤖 How AI Parsing Works

### **1. Structure Detection**

The parser automatically identifies:
- **CSV:** Delimiter, header rows, column count
- **TXT:** Key-value pairs, timestamps, structured lines
- **JSON:** Arrays, objects, nested data

### **2. Field Type Suggestion**

For each field, AI analyzes:
- **Field Name:** Looks for keywords like "time", "amount", "terminal"
- **Sample Values:** Checks format (dates, numbers, IDs)
- **Data Patterns:** Recognizes timestamps, currency, codes

### **3. Intelligent Suggestions**

Field types:
- 🕐 **Timestamp** - Any date/time format
- 🔢 **Transaction ID** - Unique identifiers
- 💰 **Amount** - Currency values
- 🖥️ **Terminal ID** - Device identifiers
- 👤 **Operator ID** - User/cashier IDs
- 🛒 **Items** - Product listings
- 💳 **Tender Type** - Payment methods
- 🚫 **Ignore** - Skip this field

You can override any suggestion!

---

## ⚙️ Configuration Options

### **Time Alignment**

**Relative (Recommended):**
```
First transaction at t=0s
Second transaction at t=20s (20 seconds after first)
Third transaction at t=173s (173 seconds after first)
```
✅ Works with any video  
✅ Perfect for looping  
✅ Handles time gaps automatically  

**Absolute:**
```
Transaction: 2015-02-20 15:29:22
Video start: 2015-02-20 15:29:00
→ Send at 22 seconds
```
⚠️ Video timestamps must match transaction times  

---

### **Loop Mode**

**Enabled (Default):**
- Transactions restart when video loops
- Perfect for continuous demos
- Stats accumulate across loops

**Disabled:**
- Single playthrough
- Stops when all transactions sent

---

### **Target Terminals**

Specify where transactions go:
```
FL001_Register1, FL001_Register2
```

Leave blank to use terminal IDs from file.

---

## 📊 Real-Time Monitoring

### **Active Replay Panel Shows:**

**Stats:**
- ✅ **Sent:** Transactions completed
- 📦 **Total:** Total in file
- 💰 **Amount:** Running total
- ⏱️ **Runtime:** Elapsed time

**Timeline:**
- Visual progress bar
- Current position
- Total duration

**Status:**
- 🟢 **ACTIVE:** Replay running
- 🔴 **STOPPED:** Replay stopped

---

## 🎯 Use Cases

### **Demo/Sales:**
- Show real transaction flow with video
- Professional demonstrations
- Client presentations

### **Testing:**
- Replay production data
- Test recorder integration
- Validate transaction parsing

### **Training:**
- Operator training scenarios
- System familiarization
- Process walkthroughs

### **Development:**
- Test new features
- Debug transaction handling
- Performance testing

---

## 🔧 Technical Details

### **Architecture:**

```
Upload File
    ↓
AI Parser (transaction_parser.py)
    - Detects structure
    - Identifies fields
    - Suggests types
    ↓
User Configuration
    - Review/adjust mappings
    - Select video
    - Set timing
    ↓
Replay Manager (transaction_replay_manager.py)
    - Loads transactions
    - Starts video stream
    - Sends at timestamps
    ↓
Target Recorder
```

### **File Storage:**

```
data/transaction_replays/
├── uploads/           # Uploaded files
└── {set_id}_config.json  # Saved configurations
```

### **API Endpoints:**

- `POST /api/replay/upload` - Upload file
- `GET /api/replay/{id}/preview` - Preview transactions
- `POST /api/replay/{id}/config` - Save configuration
- `POST /api/replay/{id}/start` - Start replay
- `POST /api/replay/{id}/stop` - Stop replay
- `GET /api/replay/{id}/status` - Get status
- `DELETE /api/replay/{id}` - Delete set

---

## 🐛 Troubleshooting

### **File Upload Fails**

✅ **Check:** File is CSV, TXT, or JSON  
✅ **Check:** File is not empty  
✅ **Check:** File size < 50MB  

### **No Transactions Detected**

✅ **Check:** File has actual transaction data  
✅ **Check:** File encoding is UTF-8  
✅ **Try:** Different field mapping  

### **Transactions Don't Send**

✅ **Check:** Video is selected  
✅ **Check:** Target terminals configured  
✅ **Check:** Destination settings in vertical config  

### **Timing is Wrong**

✅ **Try:** Relative instead of absolute  
✅ **Check:** Timestamp field mapped correctly  
✅ **Check:** Timestamp format is recognized  

---

## 📝 Example Workflow

**1. Upload Banking CSV:**
```
security_atm_extract_2015-02-20.csv
→ AI detects 245 transactions, 15:29 - 18:47
```

**2. Configure:**
```
Vertical: Banking
Video: atm_demo.mp4
Alignment: Relative
Loop: ON
Terminals: ATM432
```

**3. Field Mapping:**
```
Column 1 → Timestamp ✓
Column 2 → Account ID ✓
Column 5 → Transaction Type ✓
Column 9 → Amount ✓
Column 13 → Terminal ID ✓
```

**4. Start Replay:**
```
Video plays → Transaction at 0s → Transaction at 20s → ...
Video loops → Transactions restart
```

---

## 🎉 Benefits

### **vs. Random Transactions:**
✅ Real, historical data  
✅ Accurate timing  
✅ Actual item names/amounts  

### **vs. Manual Entry:**
✅ Automated playback  
✅ Perfect synchronization  
✅ Repeatable demos  

### **vs. AI Sync:**
✅ No video analysis needed  
✅ Precise transaction data  
✅ Works with any video  

---

## 🚀 Next Steps

**Try it now:**
1. Copy your transaction files to `C:\Users\brand\Downloads\ATM and Teller` or `C:\Users\brand\Downloads\CStore Trans`
2. Go to http://localhost:8090/transaction-replay
3. Upload a file
4. Configure and start!

**Need help?** Check the console logs for detailed information about parsing and playback.

---

**Created:** October 29, 2025  
**Version:** 1.0  
**Status:** ✅ Ready for Testing
