# 🎬 Dynamic Transaction Player

## Overview

The **Dynamic Transaction Player** generates realistic transaction data **on-the-fly** and synchronizes it with MP4 video playback. Unlike the Transaction Replay Studio (which uses pre-recorded transaction files), this system creates fresh, realistic transactions tailored to your vertical type.

## Key Features

✅ **Real-time Transaction Generation** - Creates realistic transactions dynamically  
✅ **Video Synchronization** - Perfectly timed with RTSP video streams  
✅ **Multi-Vertical Support** - Banking (ATM/Teller), Retail, and QSR  
✅ **Configurable Rate** - Control transactions per minute  
✅ **Network Transmission** - Sends via TCP/UDP to any IP:Port  
✅ **Loop Mode** - Continuous playback for demos  
✅ **Live Statistics** - Real-time monitoring of sent transactions  

---

## How It Works

```
1. Select MP4 Video
         ↓
2. Choose Vertical Type (Banking/Retail/QSR)
         ↓
3. Set Transaction Rate (e.g., 2/min)
         ↓
4. Configure Destination IP:Port
         ↓
5. Start Playback
         ↓
   ┌─────────────────────────┐
   │  RTSP Video Streaming   │
   │  +                      │
   │  Dynamic Transactions   │
   └─────────────────────────┘
         ↓
6. Transactions sent at perfect timing
         ↓
7. Your Recorder/System receives data
```

---

## Use Cases

### 🎥 **Better than "Groundhog Day"**
Your current system plays fixed videos with broken transaction sync. The Dynamic Transaction Player:
- **Generates fresh transactions** every time
- **Perfect timing** with video playback
- **Realistic data** based on vertical type
- **Actually works reliably**

### 💼 **Demos & Sales**
- Show realistic transaction flow
- Match transaction count to video activity
- Professional, repeatable demonstrations
- Loop indefinitely for trade shows

### 🧪 **Testing & QA**
- Test recorder integration with real-looking data
- Verify transaction parsing
- Stress test with configurable rates
- Predictable, reproducible test scenarios

### 📊 **Training**
- Train operators with realistic scenarios
- Multiple vertical types
- Adjustable complexity
- Safe, controlled environment

---

## Accessing the Feature

Navigate to: **http://localhost:8090/video-player**

Or add a link in your main navigation to `/video-player`

---

## Configuration Options

### **Vertical Types**

#### 🏦 **Banking**
- **ATM Transactions**: Withdrawals, deposits, balance inquiries, transfers
- **Teller Transactions**: Cash deposits, withdrawals, check deposits, account inquiries
- Realistic account numbers, transaction codes, amounts

#### 🛒 **Retail**  
- **Grocery store items**: Milk, bread, eggs, produce, meat
- **Multiple items per transaction** (1-10 items)
- Realistic UPCs, prices, categories
- Tax calculation, payment methods

#### 🍔 **QSR (Quick Service Restaurant)**
- **Fast food menu**: Burgers, chicken, fries, drinks, shakes
- **Meal combinations**: Entree + side + drink
- Order numbers, cashier IDs
- Realistic pricing and SKUs

### **Transaction Rate**
- **0.5 - 20 transactions per minute**
- Distributed throughout video duration
- Slight randomization for realism
- Supports busy periods (clusters)

### **Network Configuration**
- **Destination IP**: Where to send transactions (e.g., `192.168.1.100`)
- **Destination Port**: Port number (e.g., `5000`)
- **Protocol**: TCP or UDP
- **Format**: JSON or TEXT

### **Playback Options**
- **Loop Mode**: Restart video and transactions automatically
- **Terminal ID**: Customizable terminal identifier
- **RTSP Stream**: Automatic stream setup

---

## Transaction Examples

### Banking (ATM Withdrawal)
```json
{
  "$type": "ATMTransaction",
  "transactionId": "1001",
  "terminalId": "ATM432",
  "transactionType": "WITHDRAWAL",
  "typeCode": 36,
  "amount": 200.0,
  "accountNumber": "8472651",
  "timestamp": "2025-10-30T01:00:00.000Z",
  "internalStartUTC": 1730246400000,
  "protocolId": "POSSimulator.Banking"
}
```

### Retail (Multi-item)
```json
{
  "$type": "PosTransaction",
  "transactionId": "1002",
  "terminalId": "TERMINAL01",
  "operator": "OP4523",
  "items": [
    {
      "description": "MILK GALLON",
      "upc": "041512103063",
      "quantity": 1,
      "unitPrice": 3.99,
      "totalPrice": 3.99,
      "category": "dairy"
    },
    {
      "description": "BREAD WHEAT",
      "upc": "004122012345",
      "quantity": 2,
      "unitPrice": 2.49,
      "totalPrice": 4.98,
      "category": "bakery"
    }
  ],
  "subtotal": 8.97,
  "tax": 0.72,
  "amount": 9.69,
  "paymentMethod": "CREDIT",
  "timestamp": "2025-10-30T01:00:00.000Z",
  "internalStartUTC": 1730246400000,
  "protocolId": "POSSimulator.Retail"
}
```

### QSR (Fast Food)
```json
{
  "$type": "QSRTransaction",
  "transactionId": "1003",
  "terminalId": "TERMINAL01",
  "operator": "CSR234",
  "orderNumber": 456,
  "items": [
    {
      "description": "CHEESEBURGER",
      "sku": "101",
      "quantity": 1,
      "unitPrice": 6.49,
      "totalPrice": 6.49,
      "category": "burger"
    },
    {
      "description": "FRIES MEDIUM",
      "sku": "301",
      "quantity": 1,
      "unitPrice": 2.49,
      "totalPrice": 2.49,
      "category": "sides"
    },
    {
      "description": "SODA LARGE",
      "sku": "402",
      "quantity": 1,
      "unitPrice": 1.99,
      "totalPrice": 1.99,
      "category": "beverage"
    }
  ],
  "subtotal": 10.97,
  "tax": 0.77,
  "amount": 11.74,
  "paymentMethod": "DEBIT",
  "timestamp": "2025-10-30T01:00:00.000Z",
  "internalStartUTC": 1730246400000,
  "protocolId": "POSSimulator.QSR"
}
```

---

## Live Statistics

The player shows real-time stats:

- **Transactions Sent**: Count of successfully transmitted transactions
- **Total Amount**: Sum of all transaction amounts
- **Loops**: Number of times video has looped
- **Elapsed Time**: Current playback time
- **Progress Bar**: Visual indicator of completion

---

## Technical Details

### Architecture

```
┌──────────────────────────────────────┐
│   Video Transaction Player Service   │
│                                      │
│  ┌─────────────────────────────┐   │
│  │  Transaction Generator       │   │
│  │  - Banking products          │   │
│  │  - Retail catalog            │   │
│  │  - QSR menu                  │   │
│  └─────────────────────────────┘   │
│                                      │
│  ┌─────────────────────────────┐   │
│  │  RTSP Streamer              │   │
│  │  - MP4 → RTSP conversion    │   │
│  │  - FFmpeg integration        │   │
│  └─────────────────────────────┘   │
│                                      │
│  ┌─────────────────────────────┐   │
│  │  Sync Engine                │   │
│  │  - Timestamp matching        │   │
│  │  - Network transmission      │   │
│  └─────────────────────────────┘   │
└──────────────────────────────────────┘
```

### Files

- **`app/services/transaction_generator.py`** - Transaction generation logic
- **`app/services/video_transaction_player.py`** - Main player orchestration
- **`app/routers/video_player.py`** - API endpoints
- **`app/templates/video_player.html`** - Web interface

### API Endpoints

- `POST /api/video-player/start` - Start playback
- `POST /api/video-player/stop` - Stop playback
- `GET /api/video-player/status/{player_id}` - Get status
- `GET /api/video-player/list` - List active players
- `GET /api/video-player/videos` - List available videos

---

## Comparison: Dynamic vs. Replay

| Feature | **Dynamic Player** | **Replay Studio** |
|---------|-------------------|-------------------|
| **Data Source** | Generated on-the-fly | Pre-recorded files |
| **Flexibility** | Change vertical/rate anytime | Fixed to file data |
| **Setup** | Video only | Video + transaction file |
| **Realism** | Always fresh data | Historical data |
| **Timing** | Perfect sync | Depends on file timestamps |
| **Use Case** | Demos, testing, training | Production data replay |

---

## Quick Start

1. **Ensure FFmpeg is installed** (for video duration detection)
   ```bash
   ffmpeg -version
   ```

2. **Place MP4 videos in the videos directory**
   ```
   videos/
   ├── banking/
   │   ├── atm_demo.mp4
   │   └── teller_demo.mp4
   ├── retail/
   │   └── store_demo.mp4
   └── qsr/
       └── drive_thru_demo.mp4
   ```

3. **Navigate to the player**
   ```
   http://localhost:8090/video-player
   ```

4. **Configure and start!**

---

## Troubleshooting

### Video not found
- Check that video file exists in `videos/` directory
- Use absolute paths if needed
- Verify file permissions

### Transactions not sending
- Check destination IP:Port is reachable
- Verify protocol (TCP/UDP) matches receiver
- Check firewall settings
- Review console logs for errors

### Video duration unknown
- Install FFmpeg: `choco install ffmpeg` (Windows)
- Or manually set duration in code

### RTSP stream not working
- Check port 8554 is available
- Verify MediaMTX is running (if used)
- Try different stream names

---

## Future Enhancements

- 🎯 **AI-detected video events** → trigger specific transactions
- 📈 **Historical data patterns** → match real-world busy/slow periods
- 🔄 **Multi-terminal simulation** → parallel transaction streams
- 🎛️ **Advanced transaction customization** → voids, refunds, discounts
- 📊 **Analytics dashboard** → transaction trends, heat maps

---

## Need Help?

- Check console logs for detailed error messages
- Review API responses in browser developer tools
- Verify network connectivity with `ping` or `telnet`
- Test with local loopback (`127.0.0.1`) first

---

**Created**: October 30, 2025  
**Version**: 1.0  
**Status**: ✅ Ready for Testing
