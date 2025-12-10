# Road Detection Dashboard

React-based frontend for the Midland Smart Road Detection System.

## Features

- ✅ Azure AD authentication (MSAL)
- ✅ Detection queue with approval/reject workflow
- ✅ Interactive map view with Leaflet
- ✅ Analytics dashboard with charts  
- ✅ Device monitoring and health metrics
- ✅ User management (admin only)
- ✅ Role-based access control
- ✅ Responsive design with Tailwind CSS

## Setup

### Prerequisites

- Node.js 18+ and npm
- Access to deployed backend API
- Azure AD app registration

### Installation

```bash
# Install dependencies
npm install
```

### Configuration

1. Copy `.env.example` to `.env.local`
2. Fill in your configuration:

```env
VITE_API_URL=https://your-api.azurewebsites.net/api
VITE_AZURE_AD_CLIENT_ID=your-client-id
VITE_AZURE_AD_TENANT_ID=your-tenant-id
VITE_AZURE_AD_REDIRECT_URI=http://localhost:5173/auth/callback
```

### Development

```bash
# Run development server
npm run dev

# Open http://localhost:5173
```

### Build for Production

```bash
# Build
npm run build

# Preview build
npm run preview
```

## Pages

### Detection Queue (`/detections`)
- Grid view of all detections
- Filter by status and category
- Approve/reject actions
- Automatic SeeClickFix submission
- Pagination

### Map View (`/map`)
- Geographic visualization
- Custom markers by category
- Image popups on click
- Real-time data

### Analytics (`/analytics`)
- Summary statistics cards
- Bar chart: detections by category
- Pie chart: status distribution
- Confidence metrics

### Devices (`/devices`)
- list all edge devices
- Status indicators (online/offline)
- Health metrics (CPU, memory, disk)
- Device statistics

### Users (`/users`) - Admin Only
- User management table
- Role assignment
- Activate/deactivate users

## Authentication

Uses Azure AD with MSAL:
- Automatic login redirect
- Token acquisition and refresh
- Role-based UI rendering

## API Integration

All API calls use Axios with:
- Automatic token injection
- 401 redirect to login
- Error handling
- TypeScript-ready

## Deployment

### Azure Static Web Apps

```bash
# Build
npm run build

# Deploy (via Azure CLI or GitHub Actions)
az staticwebapp create \
  --name road-detection-frontend \
  --resource-group roaddetect-dev-rg \
  --source ./dist \
  --location eastus
```

### Environment Variables (Production)

Set in Azure Static Web Apps configuration:
- `VITE_API_URL`
- `VITE_AZURE_AD_CLIENT_ID`
- `VITE_AZURE_AD_TENANT_ID`
- `VITE_AZURE_AD_REDIRECT_URI`

## Tech Stack

- **React** 18 - UI framework
- **Vite** - Build tool
- **React Router** - Routing
- **Azure MSAL** - Authentication
- **React Query** - Data fetching
- **Tailwind CSS** - Styling
- **Leaflet** - Maps
- **Recharts** - Charts
- **Lucide React** - Icons

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## License

[Add license]
