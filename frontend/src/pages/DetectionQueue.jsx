import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../services/api';
import { format } from 'date-fns';
import { Check, X, Eye, Filter, ChevronLeft, ChevronRight } from 'lucide-react';

export default function DetectionQueue() {
    const [statusFilter, setStatusFilter] = useState('pending');
    const [categoryFilter, setCategoryFilter] = useState('');
    const [page, setPage] = useState(1);
    const [selectedDetection, setSelectedDetection] = useState(null);
    const queryClient = useQueryClient();

    const { data, isLoading } = useQuery({
        queryKey: ['detections', { status: statusFilter, category: categoryFilter, page }],
        queryFn: () =>
            api
                .getDetections({ status: statusFilter || undefined, category: categoryFilter || undefined, page, page_size: 20 })
                .then((res) => res.data),
    });

    const approveMutation = useMutation({
        mutationFn: ({ id, data }) => api.approveDetection(id, data),
        onSuccess: () => {
            queryClient.invalidateQueries(['detections']);
            setSelectedDetection(null);
        },
    });

    const rejectMutation = useMutation({
        mutationFn: ({ id, reason }) => api.rejectDetection(id, reason),
        onSuccess: () => {
            queryClient.invalidateQueries(['detections']);
            setSelectedDetection(null);
        },
    });

    const handleApprove = (detection) => {
        if (confirm('Approve this detection and submit to external ticketing system?')) {
            approveMutation.mutate({ id: detection.detection_id, data: {} });
        }
    };

    const handleReject = (detection) => {
        const reason = prompt('Enter rejection reason:');
        if (reason) {
            rejectMutation.mutate({ id: detection.detection_id, reason });
        }
    };

    const categories = ['pothole', 'debris', 'flooding', 'sign_damage', 'pavement_crack', 'dumping'];
    const statuses = [
        { value: 'pending', label: 'Pending', color: 'bg-yellow-100 text-yellow-800' },
        { value: 'approved', label: 'Approved', color: 'bg-green-100 text-green-800' },
        { value: 'rejected', label: 'Rejected', color: 'bg-red-100 text-red-800' },
        { value: 'submitted', label: 'Submitted', color: 'bg-blue-100 text-blue-800' },
    ];

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-3xl font-bold text-gray-900">Detection Queue</h1>
                <p className="text-gray-600 mt-1">Review and approve detected road issues</p>
            </div>

            {/* Filters */}
            <div className="card">
                <div className="flex items-center gap-4">
                    <Filter className="w-5 h-5 text-gray-400" />

                    <select
                        value={statusFilter}
                        onChange={(e) => setStatusFilter(e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                    >
                        <option value="">All Statuses</option>
                        {statuses.map((s) => (
                            <option key={s.value} value={s.value}>
                                {s.label}
                            </option>
                        ))}
                    </select>

                    <select
                        value={categoryFilter}
                        onChange={(e) => setCategoryFilter(e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                    >
                        <option value="">All Categories</option>
                        {categories.map((cat) => (
                            <option key={cat} value={cat}>
                                {cat.replace('_', ' ')}
                            </option>
                        ))}
                    </select>
                </div>
            </div>

            {/* Detections Grid */}
            {isLoading ? (
                <div className="text-center py-12">
                    <p className="text-gray-500">Loading detections...</p>
                </div>
            ) : data?.items?.length === 0 ? (
                <div className="card text-center py-12">
                    <p className="text-gray-500">No detections found</p>
                </div>
            ) : (
                <>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {data?.items?.map((detection) => (
                            <div key={detection.detection_id} className="card hover:shadow-md transition-shadow">
                                {/* Image */}
                                <div className="relative -mx-6 -mt-6 mb-4">
                                    <img
                                        src={detection.image_url}
                                        alt={detection.category}
                                        className="w-full h-48 object-cover rounded-t-lg cursor-pointer"
                                        onClick={() => setSelectedDetection(detection)}
                                    />
                                    <div className="absolute top-2 right-2">
                                        <span
                                            className={`px-2 py-1 text-xs font-medium rounded ${statuses.find((s) => s.value === detection.status)?.color || 'bg-gray-100'
                                                }`}
                                        >
                                            {detection.status}
                                        </span>
                                    </div>
                                </div>

                                {/* Info */}
                                <div className="space-y-2">
                                    <div className="flex items-center justify-between">
                                        <h3 className="font-semibold text-gray-900 capitalize">
                                            {detection.category.replace('_', ' ')}
                                        </h3>
                                        <span className="text-sm text-gray-500">{(detection.confidence_score * 100).toFixed(0)}%</span>
                                    </div>

                                    <p className="text-sm text-gray-600">
                                        {detection.device_name || detection.device_id}
                                    </p>

                                    <p className="text-xs text-gray-500">
                                        {format(new Date(detection.detected_at), 'MMM d, yyyy h:mm a')}
                                    </p>

                                    {/* Actions */}
                                    {detection.status === 'pending' && (
                                        <div className="flex gap-2 pt-2">
                                            <button
                                                onClick={() => handleApprove(detection)}
                                                disabled={approveMutation.isPending}
                                                className="flex-1 btn btn-primary text-sm py-2"
                                            >
                                                <Check className="w-4 h-4 inline mr-1" />
                                                Approve
                                            </button>
                                            <button
                                                onClick={() => handleReject(detection)}
                                                disabled={rejectMutation.isPending}
                                                className="flex-1 btn btn-secondary text-sm py-2"
                                            >
                                                <X className="w-4 h-4 inline mr-1" />
                                                Reject
                                            </button>
                                        </div>
                                    )}

                                    <button
                                        onClick={() => setSelectedDetection(detection)}
                                        className="w-full btn btn-secondary text-sm py-2 mt-2"
                                    >
                                        <Eye className="w-4 h-4 inline mr-1" />
                                        View Details
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Pagination */}
                    {data && data.total_pages > 1 && (
                        <div className="flex items-center justify-between card">
                            <button
                                onClick={() => setPage(page - 1)}
                                disabled={page === 1}
                                className="btn btn-secondary"
                            >
                                <ChevronLeft className="w-4 h-4 mr-1" />
                                Previous
                            </button>

                            <span className="text-sm text-gray-600">
                                Page {page} of {data.total_pages}
                            </span>

                            <button
                                onClick={() => setPage(page + 1)}
                                disabled={page >= data.total_pages}
                                className="btn btn-secondary"
                            >
                                Next
                                <ChevronRight className="w-4 h-4 ml-1" />
                            </button>
                        </div>
                    )}
                </>
            )}

            {/* Detection Modal */}
            {selectedDetection && (
                <div
                    className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
                    onClick={() => setSelectedDetection(null)}
                >
                    <div
                        className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto"
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="p-6">
                            <img
                                src={selectedDetection.image_url}
                                alt={selectedDetection.category}
                                className="w-full rounded-lg mb-4"
                            />

                            <div className="space-y-3">
                                <div>
                                    <label className="text-sm text-gray-500">Category</label>
                                    <p className="font-medium capitalize">{selectedDetection.category.replace('_', ' ')}</p>
                                </div>

                                <div>
                                    <label className="text-sm text-gray-500">Confidence</label>
                                    <p className="font-medium">{(selectedDetection.confidence_score * 100).toFixed(1)}%</p>
                                </div>

                                <div>
                                    <label className="text-sm text-gray-500">Location</label>
                                    <p className="font-medium">
                                        {selectedDetection.latitude.toFixed(6)}, {selectedDetection.longitude.toFixed(6)}
                                    </p>
                                </div>

                                <div>
                                    <label className="text-sm text-gray-500">Device</label>
                                    <p className="font-medium">{selectedDetection.device_name || selectedDetection.device_id}</p>
                                </div>

                                <div>
                                    <label className="text-sm text-gray-500">Detected At</label>
                                    <p className="font-medium">
                                        {format(new Date(selectedDetection.detected_at), 'MMMM d, yyyy h:mm a')}
                                    </p>
                                </div>
                            </div>

                            <div className="flex gap-3 mt-6">
                                <button
                                    onClick={() => setSelectedDetection(null)}
                                    className="flex-1 btn btn-secondary"
                                >
                                    Close
                                </button>
                                {selectedDetection.status === 'pending' && (
                                    <>
                                        <button
                                            onClick={() => handleReject(selectedDetection)}
                                            className="flex-1 btn btn-danger"
                                        >
                                            Reject
                                        </button>
                                        <button
                                            onClick={() => handleApprove(selectedDetection)}
                                            className="flex-1 btn btn-primary"
                                        >
                                            Approve & Submit
                                        </button>
                                    </>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
