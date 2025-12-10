import { useQuery } from '@tanstack/react-query';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import { api } from '../services/api';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { AlertTriangle, MapPin } from 'lucide-react';

// Fix Leaflet default icon issue with bundlers
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

export default function MapView() {
    // Default center coordinates
    const center = [40.7128, -74.0060];

    // Get all pending detections for map
    const { data: detections } = useQuery({
        queryKey: ['detections', 'map'],
        queryFn: () =>
            api
                .getDetections({ status: 'pending', page_size: 1000 })
                .then((res) => res.data.items),
    });

    const categoryColors = {
        pothole: '#ef4444',
        debris: '#f59e0b',
        flooding: '#3b82f6',
        sign_damage: '#8b5cf6',
        pavement_crack: '#ec4899',
        dumping: '#10b981',
    };

    const createCustomIcon = (category) => {
        const color = categoryColors[category] || '#6b7280';
        return L.divIcon({
            className: 'custom-icon',
            html: `<div style="background-color: ${color}; width: 24px; height: 24px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>`,
            iconSize: [24, 24],
            iconAnchor: [12, 12],
        });
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-gray-900">Map View</h1>
                    <p className="text-gray-600 mt-1">Geographic view of all pending detections</p>
                </div>

                <div className="flex items-center gap-2 text-sm text-gray-600">
                    <MapPin className="w-4 h-4" />
                    <span>{detections?.length || 0} detections</span>
                </div>
            </div>

            {/* Legend */}
            <div className="card">
                <h3 className="font-semibold mb-3">Legend</h3>
                <div className="flex flex-wrap gap-4">
                    {Object.entries(categoryColors).map(([category, color]) => (
                        <div key={category} className="flex items-center gap-2">
                            <div
                                className="w-4 h-4 rounded-full border-2 border-white shadow"
                                style={{ backgroundColor: color }}
                            />
                            <span className="text-sm capitalize">{category.replace('_', ' ')}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* Map */}
            <div className="card p-0 overflow-hidden" style={{ height: '600px' }}>
                <MapContainer
                    center={center}
                    zoom={13}
                    style={{ height: '100%', width: '100%' }}
                    className="rounded-lg"
                >
                    <TileLayer
                        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    />

                    {detections?.map((detection) => (
                        <Marker
                            key={detection.detection_id}
                            position={[detection.latitude, detection.longitude]}
                            icon={createCustomIcon(detection.category)}
                        >
                            <Popup>
                                <div className="p-2">
                                    <img
                                        src={detection.image_url}
                                        alt={detection.category}
                                        className="w-48 h-32 object-cover rounded mb-2"
                                    />
                                    <h4 className="font-semibold capitalize">
                                        {detection.category.replace('_', ' ')}
                                    </h4>
                                    <p className="text-sm text-gray-600">
                                        Confidence: {(detection.confidence_score * 100).toFixed(0)}%
                                    </p>
                                    <p className="text-xs text-gray-500 mt-1">
                                        {detection.device_name || detection.device_id}
                                    </p>
                                </div>
                            </Popup>
                        </Marker>
                    ))}
                </MapContainer>
            </div>
        </div>
    );
}
