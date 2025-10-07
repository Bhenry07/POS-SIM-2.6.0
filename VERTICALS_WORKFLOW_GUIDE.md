# 🎯 Verticals Page - Complete Workflow Guide

## **What is the Verticals Page?**

The **Verticals page** (`/verticals`) is your **enterprise configuration center** for managing multiple business types (QSR, Retail, Banking, etc.) with unique terminal setups and transaction patterns.

---

## **🚀 Step-by-Step Workflow**

### **1. Access the Verticals Page**

- Navigate to: `http://127.0.0.1:8000/verticals`
- You'll see existing verticals: **QSR (FastBurger)** and **Retail (FootLocker)**

### **2. Create Your Shoe Store Setup**

For your **25 locations, 50 terminals** shoe store:

1. **Click "Create New Vertical"**
2. **Fill out the form**:
   - Vertical Type: `Retail`
   - Chain Name: `YourShoeStore` (or any name)
   - Number of Sites: `25`
   - Terminals per Site: `2`
3. **Click "Create"**

**Result**: Creates terminals `YS001_Register1` through `YS025_Register2`

### **3. View Configuration Details**

Click **"Details"** on any vertical card to see:

- ✅ All terminal IDs (Store001_Register1 format)
- ✅ RTSP URLs for each terminal
- ✅ Product catalog
- ✅ Transaction patterns

### **4. Start Streams & Transactions**

From each vertical card, you can:

#### **🎥 RTSP Button**:

- Shows all RTSP URLs for MediaMTX configuration
- Copy these to your streaming setup

#### **📤 Send Transactions Button**:

- **Instantly** takes you to `/send` page
- **Pre-selects** that vertical
- Ready to send test transactions immediately

#### **🤖 Automation Button**:

- Takes you to `/automation` page
- Pre-configured for that vertical's transaction patterns

---

## **🔄 Complete Business Flow**

### **For Your Shoe Store Example:**

1. **Configure** (Verticals Page):

   ```
   Create "YourShoeStore" → 25 sites → 50 terminals
   Gets unique RTSP URLs: rtsp://127.0.0.1:8556/retail/ys001_reg1
   ```

2. **Setup Streams** (MediaMTX):

   ```
   Copy RTSP URLs from verticals page
   Configure MediaMTX with each terminal's unique URL
   Each camera gets unique identifier for March Networks
   ```

3. **Test Transactions** (Send Page):

   ```
   Click "Send Transactions" → Pre-loads YourShoeStore
   Select terminal: YS001_Register1
   Test: Returns, Exchanges, Employee discounts
   ```

4. **Automate** (Automation Page):
   ```
   Click "Automation" → Starts retail transaction patterns
   Shoes, apparel, accessories, gift cards
   Realistic retail transaction flow
   ```

---

## **🎛️ Key Features**

### **Unique Terminal Naming**

- ✅ **YS001_Register1**, **YS001_Register2** (Store001_Register1 format)
- ✅ Each gets unique camera ID: `cam_ys001_reg1`
- ✅ March Networks compatible

### **Unique RTSP Streams**

- ✅ **QSR**: Port 8554 → `rtsp://127.0.0.1:8554/qsr/fb001_reg1`
- ✅ **Retail**: Port 8556 → `rtsp://127.0.0.1:8556/retail/ys001_reg1`
- ✅ No conflicts, unlimited scalability

### **Modern POS Features**

- ✅ **Returns**: Customer returns with reasons
- ✅ **Exchanges**: Return + purchase in one transaction
- ✅ **Employee Discounts**: 15% staff discounts
- ✅ **Void Transactions**: Manager overrides

---

## **🎯 Your Next Actions**

### **Immediate (Test Current Setup)**:

1. **Go to** `/verticals` page
2. **Click "Send Transactions"** on FootLocker card
3. **Test transactions** with returns, exchanges
4. **Click "Details"** to see all 6 terminals and RTSP URLs

### **Scale to 50 Terminals**:

1. **Click "Create New Vertical"**
2. **Create your shoe store** (25 sites, 2 terminals each)
3. **Copy RTSP URLs** for MediaMTX configuration
4. **Start testing** with 50 terminals

### **Production Deployment**:

1. **Export terminal list** from verticals page
2. **Configure MediaMTX** with RTSP URLs
3. **Setup March Networks Command** with unique camera IDs
4. **Deploy recorder** with transaction forwarding

---

## **💡 Pro Tips**

### **For March Networks Command**:

- Each terminal has unique camera ID: `cam_ys001_reg1`
- Use RTSP URLs directly in Command configuration
- Terminal naming matches your Store001_Register1 convention

### **For Testing**:

- Use **Send page** for manual transaction testing
- Use **Automation page** for continuous realistic patterns
- Use **Verticals page** for configuration management

### **For Scaling**:

- Create multiple verticals for different business types
- Each vertical can have unlimited sites/terminals
- Each gets unique port and RTSP namespace

---

## **🎉 Summary**

The **Verticals page** is your **configuration hub**. From there:

- ✅ Create business configurations
- ✅ Generate terminal naming
- ✅ Get RTSP URLs for streaming
- ✅ Jump to transaction testing
- ✅ Launch automation patterns

**Your path from 6 streams to 50-100+ is now fully automated and enterprise-ready!** 🚀
