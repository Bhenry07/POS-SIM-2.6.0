# 🚀 Quick Start: Dynamic Transaction Player

## What Is This?

A system that plays MP4 videos via RTSP while **generating and sending realistic transaction data** synchronized with the video timing.

**Replaces your broken "Groundhog Day" feature!**

---

## 1️⃣ Start the Server

```bash
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Copy"
python run_app.py
```

Wait for: `Uvicorn running on http://0.0.0.0:8090`

---

## 2️⃣ Open the Interface

Navigate to:
```
http://localhost:8090/video-player
```

---

## 3️⃣ Quick Configuration

### **Video File**
Select from dropdown (auto-loads from `videos/` directory)

### **Vertical Type**
- 🏦 **Banking** - ATM/Teller transactions (withdrawals, deposits, etc.)
- 🛒 **Retail** - Grocery store purchases (milk, bread, produce, etc.)
- 🍔 **QSR** - Fast food orders (burgers, fries, drinks, etc.)

### **Terminal ID**
Any identifier (e.g., `TERMINAL01`, `ATM432`, `REGISTER1`)

### **Transaction Rate**
How many transactions per minute (0.5 - 20)
- **Demos**: 2-3/min
- **Testing**: 5-10/min
- **Stress test**: 15-20/min

### **Destination**
Where to send transactions:
- **IP**: `127.0.0.1` (local) or `192.168.1.100` (network)
- **Port**: `5000` (or your recorder's port)

### **Protocol**
- **TCP** - Reliable, connection-based (recommended)
- **UDP** - Fire-and-forget, faster

### **Format**
- **JSON** - Structured data (recommended)
- **TEXT** - Legacy format

### **Loop Mode**
☑️ **Checked** - Video and transactions repeat indefinitely  
☐ **Unchecked** - Single playthrough

---

## 4️⃣ Start Playback

Click **▶️ Start Playback**

You'll see:
- ✅ Success message with transaction count
- 📺 RTSP URL for video stream
- 📊 Live statistics panel

---

## 5️⃣ Monitor Progress

Watch real-time stats:
- **Transactions Sent**: Count increases as txns fire
- **Total Amount**: Running sum of all amounts
- **Loops**: Number of complete playthroughs
- **Elapsed**: Current time in video
- **Progress Bar**: Visual completion indicator

---

## 6️⃣ Stop When Done

Click **⏹️ Stop Playback**

See final statistics:
- Total transactions sent
- Total dollar amount
- Number of loops completed

---

## 🎯 Example Use Cases

### **Demo Setup**
```
Video: retail_store_walkthrough.mp4
Vertical: Retail
Rate: 2/min
Destination: 192.168.1.100:5000
Loop: ON
Result: Continuous realistic grocery transactions
```

### **Testing Setup**
```
Video: atm_transaction.mp4
Vertical: Banking
Rate: 5/min
Destination: 127.0.0.1:5000
Loop: OFF
Result: Single test run with ATM transactions
```

### **Trade Show Demo**
```
Video: qsr_drive_thru.mp4
Vertical: QSR
Rate: 3/min
Destination: 192.168.1.100:5000
Loop: ON
Result: All-day looping fast food demo
```

---

## 📋 Pre-Flight Checklist

Before starting:

☑️ **FFmpeg installed** - Check: `ffmpeg -version`  
☑️ **MP4 video available** - In `videos/` directory  
☑️ **Destination reachable** - Test: `ping 192.168.1.100`  
☑️ **Port open** - Check firewall settings  
☑️ **RTSP server running** - MediaMTX on port 8554  

---

## 🆚 Dynamic Player vs. Replay Studio

| | **Dynamic Player** | **Replay Studio** |
|---|---|---|
| **Purpose** | Generate fresh data | Replay recorded data |
| **Input** | Video only | Video + transaction file |
| **Data** | Synthetic/realistic | Historical/actual |
| **Setup** | Quick | Requires data parsing |
| **Best For** | Demos, testing | Production replay |

**Use Dynamic Player when you don't have transaction files!**

---

## 🐛 Troubleshooting

### No videos in dropdown?
→ Add MP4 files to `videos/` directory

### Transactions not sending?
→ Check destination IP:Port with `telnet 192.168.1.100 5000`

### Video duration unknown?
→ Install FFmpeg: `choco install ffmpeg`

### RTSP not streaming?
→ Check port 8554 is available

---

## 💡 Pro Tips

1. **Start with localhost** (`127.0.0.1`) to test first
2. **Use 2-3 transactions/min** for realistic demo
3. **Enable loop mode** for continuous demos
4. **Monitor console logs** for detailed debugging
5. **Match vertical to video content** for best realism

---

## 📚 More Info

- **Full Documentation**: `DYNAMIC_TRANSACTION_PLAYER_README.md`
- **Implementation Details**: `IMPLEMENTATION_SUMMARY.md`
- **Code Location**: `app/services/transaction_generator.py`

---

## 🎉 You're Ready!

The Dynamic Transaction Player generates realistic transactions that match your vertical type, syncs them perfectly with video playback, and sends them over the network to your recorder.

**No more broken Groundhog Day - this actually works!**

---

**Access**: http://localhost:8090/video-player  
**Status**: ✅ Ready to use  
**Questions**: Check the full README or code comments
