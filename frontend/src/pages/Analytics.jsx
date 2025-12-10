import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, AlertTriangle, CheckCircle, XCircle } from 'lucide-react';

export default function Analytics() {
    const { data: summary } = useQuery({
        queryKey: ['analytics', 'summary'],
        queryFn: () => api.getSummaryStats(30).then((res) => res.data),
    });

    const { data: categoryStats } = useQuery({
        queryKey: ['analytics', 'category'],
        queryFn: () => api.getCategoryStats(30).then((res) => res.data),
    });

    const COLORS = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899'];

    const statusData = summary
        ? [
            { name: 'Pending', value: summary.pending, color: '#f59e0b' },
            { name: 'Approved', value: summary.approved, color: '#10b981' },
            { name: 'Rejected', value: summary.rejected, color: '#ef4444' },
            { name: 'Submitted', value: summary.submitted, color: '#3b82f6' },
        ]
        : [];

    const stats = [
        {
            name: 'Total Detections',
            value: summary?.total || 0,
            icon: AlertTriangle,
            color: 'bg-blue-500',
        },
        {
            name: 'Pending Review',
            value: summary?.pending || 0,
            icon: TrendingUp,
            color: 'bg-yellow-500',
        },
        {
            name: 'Approved',
            value: summary?.approved || 0,
            icon: CheckCircle,
            color: 'bg-green-500',
        },
        {
            name: 'Rejected',
            value: summary?.rejected || 0,
            icon: XCircle,
            color: 'bg-red-500',
        },
    ];

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
                <p className="text-gray-600 mt-1">Last 30 days performance metrics</p>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {stats.map((stat) => {
                    const Icon = stat.icon;
                    return (
                        <div key={stat.name} className="card">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-sm text-gray-600">{stat.name}</p>
                                    <p className="text-3xl font-bold mt-1">{stat.value}</p>
                                </div>
                                <div className={`p-3 rounded-lg ${stat.color}`}>
                                    <Icon className="w-6 h-6 text-white" />
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Category Distribution */}
                <div className="card">
                    <h3 className="text-lg font-semibold mb-4">Detections by Category</h3>
                    {categoryStats && categoryStats.length > 0 ? (
                        <ResponsiveContainer width="100%" height={300}>
                            <BarChart data={categoryStats}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis
                                    dataKey="category"
                                    angle={-45}
                                    textAnchor="end"
                                    height={80}
                                    tick={{ fontSize: 12 }}
                                />
                                <YAxis />
                                <Tooltip />
                                <Bar dataKey="count" fill="#3b82f6" />
                            </BarChart>
                        </ResponsiveContainer>
                    ) : (
                        <p className="text-center text-gray-500 py-12">No data available</p>
                    )}
                </div>

                {/* Status Distribution */}
                <div className="card">
                    <h3 className="text-lg font-semibold mb-4">Status Distribution</h3>
                    {statusData.length > 0 ? (
                        <ResponsiveContainer width="100%" height={300}>
                            <PieChart>
                                <Pie
                                    data={statusData}
                                    cx="50%"
                                    cy="50%"
                                    labelLine={false}
                                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                                    outerRadius={80}
                                    fill="#8884d8"
                                    dataKey="value"
                                >
                                    {statusData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={entry.color} />
                                    ))}
                                </Pie>
                                <Tooltip />
                            </PieChart>
                        </ResponsiveContainer>
                    ) : (
                        <p className="text-center text-gray-500 py-12">No data available</p>
                    )}
                </div>
            </div>

            {/* Average Confidence */}
            <div className="card">
                <h3 className="text-lg font-semibold mb-4">Average Confidence by Category</h3>
                {categoryStats && categoryStats.length > 0 ? (
                    <div className="space-y-3">
                        {categoryStats.map((cat) => (
                            <div key={cat.category}>
                                <div className="flex items-center justify-between mb-1">
                                    <span className="text-sm font-medium capitalize">
                                        {cat.category.replace('_', ' ')}
                                    </span>
                                    <span className="text-sm text-gray-600">
                                        {(cat.avg_confidence * 100).toFixed(1)}%
                                    </span>
                                </div>
                                <div className="w-full bg-gray-200 rounded-full h-2">
                                    <div
                                        className="bg-primary-600 h-2 rounded-full"
                                        style={{ width: `${cat.avg_confidence * 100}%` }}
                                    />
                                </div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <p className="text-center text-gray-500 py-6">No data available</p>
                )}
            </div>
        </div>
    );
}
