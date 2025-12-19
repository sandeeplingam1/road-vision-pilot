# Getting Started Guide

Welcome! This guide will help you get up and running quickly.

## 🎯 What Do I Need?

### For Cloud Deployment (Backend + Dashboard)
- ✅ Azure subscription ([free trial available](https://azure.microsoft.com/free))
- ✅ Azure CLI installed
- ✅ 15-20 minutes

### For Edge Device (Road Detection)
- ✅ NVIDIA Jetson Nano or Orin ([purchase here](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/))
- ✅ USB camera or CSI camera
- ✅ GPS module (optional)
- ✅ Cellular modem for connectivity

## 🚀 Quick Start (Choose Your Path)

### Path 1: Just Want to See It Work? (Fastest)
```bash
# Install Azure Developer CLI
curl -fsSL https://aka.ms/install-azd.sh | bash

# Login and deploy
azd auth login
azd up
```
⏱️ **Time**: 15-20 minutes  
📍 **Result**: Full cloud infrastructure + dashboard deployed

---

### Path 2: I Want to Understand Everything
1. Read [Architecture Overview](#architecture-overview)
2. Follow [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
3. Customize as needed

⏱️ **Time**: 2-3 hours  
📍 **Result**: Deep understanding + customized deployment

---

### Path 3: I Have Hardware Ready
1. Deploy cloud infrastructure (Path 1)
2. Set up edge device: [Edge Device Setup](#edge-device-setup)
3. Test end-to-end

⏱️ **Time**: 1-2 hours  
📍 **Result**: Full system operational

## 📋 Pre-Flight Checklist

Before you start, make sure you have:

- [ ] Azure account with owner permissions
- [ ] Credit card for Azure (free trial available)
- [ ] Basic familiarity with command line
- [ ] For edge device: Hardware listed above

## 🏗️ Architecture Overview

```
┌─────────────────┐
│   Trash Truck   │
│  (Edge Device)  │
│   + Camera      │
└────────┬────────┘
         │ IoT Hub
         ↓
┌─────────────────┐
│  Azure Cloud    │
│  ├─ IoT Hub     │──> Event Hub ──> Functions ──> SQL + Blob
│  ├─ Backend API │
│  └─ Dashboard   │
└─────────────────┘
         ↓
┌─────────────────┐
│ City Staff      │
│ Review & Approve│
└─────────────────┘
         ↓
┌─────────────────┐
│ Ticketing System│
│ (e.g. 311)      │
└─────────────────┘
```

**Data Flow**:
1. Camera captures road → Jetson detects pothole → Sends to cloud
2. Cloud processes → Stores in database → Shows in dashboard
3. Staff approves → Auto-creates ticket → Roads department fixes issue

## 📍 Navigation Guide

### For Different Personas

**I'm a City Official (Decision Maker)**
- Start: [README.md](README.md#cost-estimates)
- Focus: Cost estimates, ROI, timeline

**I'm a Developer (Building It)**
- Start: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- Then: [CONTRIBUTING.md](CONTRIBUTING.md)

**I'm IT Staff (Operating It)**
- Start: [QUICK_START.md](QUICK_START.md)
- Reference: [Troubleshooting](#troubleshooting)

**I'm Installing Hardware (Field Tech)**
- Start: [Edge Device Setup](#edge-device-setup)
- Reference: `edge-device/README.md`

## 🔧 Edge Device Setup

### Hardware Assembly
1. **Mount Jetson in weatherproof enclosure**
2. **Connect USB/CSI camera** - pointing forward
3. **Connect GPS module** (optional) - for location data
4. **Connect cellular modem** - for cloud connectivity
5. **Power via truck 12V** - use DC-DC converter

### Software Setup
```bash
# On the Jetson device
git clone https://github.com/sandeeplingam1/road-vision-pilot.git
cd road-vision-pilot/edge-device

# Install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
nano .env  # Add your IoT Hub connection string

# Test
python main.py --test-camera

# Run
python main.py
```

### Camera Installation Tips
- **Position**: Forward-facing, 30-45° downward angle
- **Height**: 6-8 feet off ground
- **Coverage**: Should see 15-20 feet ahead of vehicle
- **Protection**: Weatherproof housing with lens wiper

## 🆘 Troubleshooting

### Cloud Deployment Issues

**"Azure CLI not found"**
```bash
# Mac
brew install azure-cli

# Linux
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

**"Subscription not found"**
```bash
az account list  # See your subscriptions
az account set --subscription "YOUR-SUBSCRIPTION-ID"
```

**"SQL connection failed"**
- Check firewall: Azure Portal → SQL Server → Networking → Allow Azure services
- Verify password meets complexity requirements

### Edge Device Issues

**"Camera not detected"**
```bash
# List cameras
ls /dev/video*

# Test camera
v4l2-ctl --list-devices
```

**"No GPS fix"**
- Check GPS antenna has clear view of sky
- Wait 2-3 minutes for initial fix
- Verify baud rate in config (usually 9600)

**"IoT Hub connection failed"**
```bash
# Test connection
az iot hub device-identity connection-string show \
  --hub-name YOUR-HUB --device-id YOUR-DEVICE
```

### Dashboard Issues

**"Can't login"**
- Verify Azure AD redirect URI matches your dashboard URL
- Check you're assigned to an app role (Admin/Reviewer)
- Try incognito/private browsing mode

## 📚 Documentation Index

| Document | Purpose | When to Read |
|----------|---------|--------------|
| [README.md](README.md) | Project overview | First stop |
| **This file** | Getting started | Starting deployment |
| [QUICK_START.md](QUICK_START.md) | Automated deployment | Quick setup |
| [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | Step-by-step manual | Detailed setup |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Development guide | Making changes |
| [SECURITY.md](SECURITY.md) | Security policy | Reporting issues |
| [LICENSE](LICENSE) | Legal terms | Understanding usage rights |

## 💰 Cost Breakdown

### Development/Testing (3 trucks)
- **Azure**: ~$150/month
- **Cellular data**: ~$90/month (3 × $30)
- **Total**: ~$240/month

### Production (30 trucks)
- **Azure**: ~$320/month
- **Cellular data**: ~$900/month (30 × $30)
- **Total**: ~$1,220/month

**One-time hardware per truck**: $600-800

## 🎓 Learning Resources

- [Azure IoT Hub Docs](https://learn.microsoft.com/azure/iot-hub/)
- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [Jetson Getting Started](https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)

## 🤝 Getting Help

- **Issues**: [GitHub Issues](https://github.com/sandeeplingam1/road-vision-pilot/issues)
- **Discussions**: [GitHub Discussions](https://github.com/sandeeplingam1/road-vision-pilot/discussions)
- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md)

## ✅ Success Checklist

After deployment, verify:

- [ ] Dashboard loads and you can login
- [ ] Edge device connects to IoT Hub (check device status)
- [ ] Test detection appears in dashboard
- [ ] Can approve/reject detections
- [ ] Map view shows location correctly
- [ ] Analytics page displays metrics

## 🎉 You're Ready!

Questions? Check the [FAQ](#faq) or [open an issue](https://github.com/sandeeplingam1/road-vision-pilot/issues/new).

---

## FAQ

**Q: Do I need all 30 trucks to get started?**  
A: No! Start with 1-3 trucks for pilot testing.

**Q: Can I use regular security cameras instead of Jetson?**  
A: Jetson is recommended for AI performance, but you could use cloud processing with regular cameras (higher bandwidth costs).

**Q: What cellular plan do I need?**  
A: Any plan with 5-10GB/month per truck. We compress images to ~100KB each.

**Q: How accurate is the detection?**  
A: YOLOv8 achieves 85-90% accuracy with confidence threshold tuning.

**Q: Can I customize detection categories?**  
A: Yes! Edit `CATEGORIES` in `.env` and retrain the model with your data.
