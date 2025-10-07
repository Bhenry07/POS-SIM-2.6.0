# 🎯 Custom Terminal Naming Guide

## **New Feature: Customizable Terminal Naming**

You can now customize terminal names per site to match your business needs! Instead of just "Register", you can now use "Teller", "POS", "Counter", or any custom name.

---

## **🏗️ How It Works**

### **Example: Banking with Mixed Terminal Types**

Your **Henry Bank and Trust** with 5 sites can now have:

- **Site HE001**: Teller1, Teller2
- **Site HE002**: POS1, POS2
- **Site HE003**: Register1, Register2
- **Site HE004**: Counter1, Counter2
- **Site HE005**: Teller1, Teller2

### **Terminal ID Examples:**

```
HE001_Teller1     (cam_he001_tel1)
HE001_Teller2     (cam_he001_tel2)
HE002_POS1        (cam_he002_pos1)
HE002_POS2        (cam_he002_pos2)
HE003_Register1   (cam_he003_reg1)
HE003_Register2   (cam_he003_reg2)
```

---

## **🎮 Step-by-Step Usage**

### **Step 1: Start Creating a Vertical**

1. Go to `/verticals`
2. Click **"Create New Vertical"**
3. Fill in basic info:
   - **Vertical Type**: Banking (Financial Services)
   - **Chain Name**: Henry Bank and Trust
   - **Base RTSP Port**: 8557
   - **Sites**: 5
   - **Terminals per Site**: 2

### **Step 2: Generate Preview with Custom Naming**

1. Click **"👁️ Preview"** button
2. **See all 5 sites** with default "Register" naming
3. **For each site**, use the dropdown to change:
   - Site HE001: Change to **"Teller"**
   - Site HE002: Change to **"POS"**
   - Site HE003: Keep as **"Register"**
   - Site HE004: Change to **"Counter"**
   - Site HE005: Change to **"Teller"**

### **Step 3: See Real-Time Updates**

Watch the terminal names update automatically:

```
Site HE001: HE001_Teller1, HE001_Teller2
Site HE002: HE002_POS1, HE002_POS2
Site HE003: HE003_Register1, HE003_Register2
Site HE004: HE004_Counter1, HE004_Counter2
Site HE005: HE005_Teller1, HE005_Teller2
```

### **Step 4: Create the Vertical**

1. Click **"Create Vertical"**
2. Your customized terminal naming is saved
3. Each terminal gets unique camera IDs and RTSP URLs

---

## **📋 Available Terminal Types**

| Terminal Type | Example ID      | Camera ID      | Use Case              |
| ------------- | --------------- | -------------- | --------------------- |
| **Register**  | HE001_Register1 | cam_he001_reg1 | Retail, QSR           |
| **Teller**    | HE001_Teller1   | cam_he001_tel1 | Banking, Credit Union |
| **POS**       | HE001_POS1      | cam_he001_pos1 | General retail        |
| **Counter**   | HE001_Counter1  | cam_he001_cnt1 | Service counters      |

---

## **🏪 Business Use Cases**

### **Banking Example (Your Screenshot)**

```yaml
Henry Bank and Trust - 5 Locations:
  Site HE001: Teller1, Teller2
  Site HE002: Teller1, Teller2
  Site HE003: POS1, POS2 (Self-service area)
  Site HE004: Counter1, Counter2 (Customer service)
  Site HE005: Teller1, Teller2
```

### **Retail Chain Example**

```yaml
FootLocker Chain - 25 Locations:
  Sites FL001-FL020: Register1, Register2
  Sites FL021-FL025: POS1, POS2 (Self-checkout)
```

### **Credit Union Example**

```yaml
Local Credit Union - 8 Branches:
  Main Branch: Teller1, Teller2, Teller3
  Satellite Branches: Counter1, Counter2
```

---

## **🎯 RTSP URL Generation**

Each terminal type gets unique RTSP URLs:

### **Banking (Port 8557)**

```
rtsp://127.0.0.1:8557/banking/he001_tel1
rtsp://127.0.0.1:8557/banking/he001_tel2
rtsp://127.0.0.1:8557/banking/he002_pos1
rtsp://127.0.0.1:8557/banking/he002_pos2
```

### **Retail (Port 8556)**

```
rtsp://127.0.0.1:8556/retail/fl001_reg1
rtsp://127.0.0.1:8556/retail/fl001_reg2
rtsp://127.0.0.1:8556/retail/fl025_pos1
rtsp://127.0.0.1:8556/retail/fl025_pos2
```

---

## **🔧 March Networks Integration**

### **Camera Mapping**

Each terminal gets a **unique camera identifier**:

- **HE001_Teller1** → Camera ID: `cam_he001_tel1`
- **HE002_POS1** → Camera ID: `cam_he002_pos1`
- **HE003_Register1** → Camera ID: `cam_he003_reg1`

### **Command Configuration**

In March Networks Command:

1. **Import** your terminal list from verticals page
2. **Map** each camera ID to physical cameras
3. **Configure** RTSP streams per terminal
4. **Unique identification** solved for all 50+ terminals

---

## **🚀 Workflow Integration**

### **After Creating Custom Vertical:**

1. **View Details** → See all customized terminal names
2. **Copy RTSP URLs** → Configure MediaMTX streams
3. **Start Transactions** → Test with realistic terminal types
4. **Go to Automation** → Run banking/retail patterns

### **Transaction Testing:**

- **Teller terminals** → Banking transaction patterns
- **POS terminals** → Self-service patterns
- **Register terminals** → Standard retail patterns
- **Counter terminals** → Customer service patterns

---

## **💡 Pro Tips**

### **Consistent Naming Strategy:**

- **Banking**: Use "Teller" for teller windows, "Counter" for customer service
- **Retail**: Use "Register" for staffed, "POS" for self-checkout
- **QSR**: Use "Register" for counter, "Counter" for drive-thru

### **Large Deployments:**

- **Preview** your naming strategy before creating
- **Mix terminal types** within the same vertical
- **Copy terminal lists** for March Networks configuration
- **Plan RTSP ports** per vertical type

---

## **🎉 Benefits Achieved**

✅ **Flexible Naming**: Register, Teller, POS, Counter per site  
✅ **Real-Time Preview**: See exactly what you're creating  
✅ **Unique IDs**: Every terminal has distinct camera mapping  
✅ **Business Context**: Terminal names match actual business use  
✅ **March Networks Ready**: Unique camera IDs for Command integration  
✅ **Scalable**: Works for 5 terminals or 500+ terminals

**Your banking example with mixed Teller/POS/Counter terminals is now fully supported!** 🏦💳
