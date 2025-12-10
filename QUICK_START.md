#  Quick Start - Automated Deployment

## One-Command Deployment

I've created an **automated deployment script** that handles everything for you!

### Prerequisites

Make sure you have:
- Azure CLI: `brew install azure-cli` (Mac) or [download](https://docs.microsoft.com/cli/azure/install-azure-cli)
- Python 3.10+: `python3 --version`
- Node.js 18+: `node --version`
- Azure Functions Core Tools: `brew tap azure/functions && brew install azure-functions-core-tools@4`

### Run the Deployment Script

```bash
./deploy.sh
```

That's it! The script will:

1.  Check all prerequisites
2.  Login to Azure (opens browser)
3.  Ask if you want to use existing or create new resource group
4.  Deploy all infrastructure (IoT Hub, SQL, Storage, Functions, etc.)
5.  Setup database with schema
6.  Deploy backend API
7.  Deploy Azure Functions
8.  Deploy frontend dashboard
9.  Create IoT device for testing
10.  Show you all the URLs and next steps

### What the Script Does

The script is **interactive** and will prompt you for:
- Azure subscription selection
- Resource group name (or use existing)
- SQL admin password
- Azure AD tenant/client IDs
- Ticketing System API key (optional, for third-party integration)
- Device ID for testing

### Estimated Time

- **First time**: 20-30 minutes
- **Subsequent runs**: 10-15 minutes (if reusing resource group)

### After Deployment

The script creates:
- All Azure resources in one resource group
- Configuration files with connection strings
- `edge-device/.env` ready to test

You can immediately test:

```bash
# Test edge device with webcam
cd edge-device
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Cleanup (if needed)

Delete everything with one command:

```bash
az group delete --name YOUR_RESOURCE_GROUP_NAME --yes
```

---

## Manual Deployment (Alternative)

If you prefer manual control, follow [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

---

## Troubleshooting

### "Permission denied: ./deploy.sh"
```bash
chmod +x deploy.sh
```

### "Azure CLI not found"
```bash
# Mac
brew install azure-cli

# Or download from:
# https://docs.microsoft.com/cli/azure/install-azure-cli
```

### "Script fails at database step"
- Make sure you have `sqlcmd` installed
- Or skip and run schema manually in Azure Data Studio
- Schema file: `backend-api/database/schema.sql`

### "Functions deployment fails"
- Install Azure Functions Core Tools
- Or skip Functions and deploy manually later

---

## What You Get

After running `./deploy.sh`:

 **Deployed Infrastructure**
- IoT Hub for devices
- Event Hub for message processing
- Azure SQL Database
- Blob Storage for images
- Azure Functions for processing
- App Service for backend API
- Static Web App for dashboard

 **Configured Services**
- All connection strings set
- Database schema created
- IoT device registered
- Frontend connected to API

 **Ready to Test**
- Backend API: `https://your-api.azurewebsites.net/api/docs`
- Frontend: `https://your-dashboard.azurestaticapps.net`
- Edge device: `edge-device/.env` configured

---

## Next Steps

1. **Visit your dashboard** (URL shown at end of script)
2. **Sign in** with Microsoft account
3. **Update Azure AD** redirect URI (script will remind you)
4. **Add yourself as Admin** in Azure AD Enterprise Applications
5. **Test edge device** with webcam
6. **Deploy to pilot truck** (when ready)

---

## Cost Estimate

**Development environment**: ~$150/month
- Can delete anytime to stop charges
- Free tier covers first month in most cases

**Production (30 trucks)**: ~$1,200/month

---

## Support

- Issues during deployment? Check script output for specific errors
- Azure errors? Check Azure Portal for service status
- Need help? Review [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed steps
