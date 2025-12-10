import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { format } from 'date-fns';
import { Cpu, Wifi, WifiOff, Activity } from 'lucide-react';

export default function Devices() {
    const { data: devices, isLoading } = useQuery({
        queryKey: ['devices'],
        queryFn: () => api.getDevices().then((res) => res.data),
    });

    const getStatusColor = (status) => {
        switch (status) {
            case 'online':
                return 'bg-green-100 text-green-800';
            case 'offline':
                return 'bg-gray-100 text-gray-800';
            case 'error':
                return 'bg-red-100 text-red-800';
            case 'maintenance':
                return 'bg-yellow-100 text-yellow-800';
            default:
                return 'bg-gray-100 text-gray-800';
        }
    };

    const getStatusIcon = (status) => {
        return status === 'online' ? (
            <Wifi className="w-5 h-5 text-green-600" />
        ) : (
            <WifiOff className="w-5 h-5 text-gray-400" />
        );
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-gray-900">Devices</h1>
                    <p className="text-gray-600 mt-1">Manage edge detection devices</p>
                </div>

                <div className="flex items-center gap-4">
                    <div className="text-right">
                        <p className="text-sm text-gray-600">Online</p>
                        <p className="text-2xl font-bold text-green-600">
                            {devices?.filter((d) => d.status === 'online').length || 0}
                        </p>
                    </div>
                    <div className="text-right">
                        <p className="text-sm text-gray-600">Total</p>
                        <p className="text-2xl font-bold">{devices?.length || 0}</p>
                    </div>
                </div>
            </div>

            {/* Devices Grid */}
            {isLoading ? (
                <div className="text-center py-12">
                    <p className="text-gray-500">Loading devices...</p>
                </div>
            ) : devices?.length === 0 ? (
                <div className="card text-center py-12">
                    <p className="text-gray-500">No devices found</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {devices?.map((device) => (
                        <div key={device.device_id} className="card">
                            {/* Header */}
                            <div className="flex items-start justify-between mb-4">
                                <div className="flex items-center gap-3">
                                    <div className="p-2 bg-primary-100 rounded-lg">
                                        <Cpu className="w-6 h-6 text-primary-600" />
                                    </div>
                                    <div>
                                        <h3 className="font-semibold">{device.device_name}</h3>
                                        <p className="text-sm text-gray-500">{device.truck_id}</p>
                                    </div>
                                </div>
                                {getStatusIcon(device.status)}
                            </div>

                            {/* Status */}
                            <div className="mb-4">
                                <span className={`inline-block px-2 py-1 text-xs font-medium rounded ${getStatusColor(device.status)}`}>
                                    {device.status}
                                </span>
                            </div>

                            {/* Stats */}
                            <div className="space-y-2 mb-4">
                                <div className="flex justify-between text-sm">
                                    <span className="text-gray-600">Total Detections</span>
                                    <span className="font-medium">{device.total_detections}</span>
                                </div>

                                {device.last_seen && (
                                    <div className="flex justify-between text-sm">
                                        <span className="text-gray-600">Last Seen</span>
                                        <span className="font-medium">
                                            {format(new Date(device.last_seen), 'MMM d, h:mm a')}
                                        </span>
                                    </div>
                                )}

                                {device.model_version && (
                                    <div className="flex justify-between text-sm">
                                        <span className="text-gray-600">Model Version</span>
                                        <span className="font-medium">{device.model_version}</span>
                                    </div>
                                )}
                            </div>

                            {/* Health Metrics */}
                            {(device.cpu_percent || device.memory_percent || device.disk_percent) && (
                                <div className="pt-4 border-t border-gray-200">
                                    <div className="flex items-center gap-2 mb-2">
                                        <Activity className="w-4 h-4 text-gray-400" />
                                        <span className="text-sm font-medium text-gray-700">Health</span>
                                    </div>

                                    <div className="space-y-2">
                                        {device.cpu_percent != null && (
                                            <div>
                                                <div className="flex justify-between text-xs mb-1">
                                                    <span className="text-gray-600">CPU</span>
                                                    <span>{device.cpu_percent.toFixed(1)}%</span>
                                                </div>
                                                <div className="w-full bg-gray-200 rounded-full h-1.5">
                                                    <div
                                                        className={`h-1.5 rounded-full ${device.cpu_percent > 80 ? 'bg-red-500' : 'bg-blue-500'
                                                            }`}
                                                        style={{ width: `${Math.min(device.cpu_percent, 100)}%` }}
                                                    />
                                                </div>
                                            </div>
                                        )}

                                        {device.memory_percent != null && (
                                            <div>
                                                <div className="flex justify-between text-xs mb-1">
                                                    <span className="text-gray-600">Memory</span>
                                                    <span>{device.memory_percent.toFixed(1)}%</span>
                                                </div>
                                                <div className="w-full bg-gray-200 rounded-full h-1.5">
                                                    <div
                                                        className={`h-1.5 rounded-full ${device.memory_percent > 80 ? 'bg-red-500' : 'bg-green-500'
                                                            }`}
                                                        style={{ width: `${Math.min(device.memory_percent, 100)}%` }}
                                                    />
                                                </div>
                                            </div>
                                        )}

                                        {device.disk_percent != null && (
                                            <div>
                                                <div className="flex justify-between text-xs mb-1">
                                                    <span className="text-gray-600">Disk</span>
                                                    <span>{device.disk_percent.toFixed(1)}%</span>
                                                </div>
                                                <div className="w-full bg-gray-200 rounded-full h-1.5">
                                                    <div
                                                        className={`h-1.5 rounded-full ${device.disk_percent > 80 ? 'bg-red-500' : 'bg-primary-500'
                                                            }`}
                                                        style={{ width: `${Math.min(device.disk_percent, 100)}%` }}
                                                    />
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
