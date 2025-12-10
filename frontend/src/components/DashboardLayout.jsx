import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useMsal } from '@azure/msal-react';
import { useQuery } from '@tanstack/react-query';
import {
    LayoutDashboard, Map, BarChart3, Cpu, Users,
    LogOut, Menu, X
} from 'lucide-react';
import { useState } from 'react';
import { api } from '../services/api';

export default function DashboardLayout() {
    const { instance, accounts } = useMsal();
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const navigate = useNavigate();

    const { data: currentUser } = useQuery({
        queryKey: ['currentUser'],
        queryFn: () => api.getCurrentUser().then(res => res.data),
    });

    const handleLogout = () => {
        instance.logoutRedirect();
    };

    const navigation = [
        { name: 'Detections', href: '/detections', icon: LayoutDashboard },
        { name: 'Map View', href: '/map', icon: Map },
        { name: 'Analytics', href: '/analytics', icon: BarChart3 },
        { name: 'Devices', href: '/devices', icon: Cpu },
    ];

    // Add Users link only for admins
    if (currentUser?.role === 'admin') {
        navigation.push({ name: 'Users', href: '/users', icon: Users });
    }

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Sidebar */}
            <div
                className={`fixed inset-y-0 left-0 z-50 w-64 bg-white border-r border-gray-200 transform transition-transform duration-200 ease-in-out ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'
                    }`}
            >
                <div className="flex flex-col h-full">
                    {/* Logo */}
                    <div className="flex items-center justify-between h-16 px-6 border-b border-gray-200">
                        <h1 className="text-xl font-bold text-primary-600">
                            Road Detection
                        </h1>
                        <button
                            onClick={() => setSidebarOpen(false)}
                            className="lg:hidden"
                        >
                            <X className="w-6 h-6" />
                        </button>
                    </div>

                    {/* Navigation */}
                    <nav className="flex-1 px-4 py-6 space-y-1">
                        {navigation.map((item) => {
                            const Icon = item.icon;
                            return (
                                <NavLink
                                    key={item.name}
                                    to={item.href}
                                    className={({ isActive }) =>
                                        `flex items-center px-4 py-3 text-sm font-medium rounded-lg transition-colors ${isActive
                                            ? 'bg-primary-50 text-primary-600'
                                            : 'text-gray-700 hover:bg-gray-100'
                                        }`
                                    }
                                >
                                    <Icon className="w-5 h-5 mr-3" />
                                    {item.name}
                                </NavLink>
                            );
                        })}
                    </nav>

                    {/* User info */}
                    <div className="p-4 border-t border-gray-200">
                        <div className="flex items-center mb-3">
                            <div className="flex-1">
                                <p className="text-sm font-medium text-gray-900">
                                    {accounts[0]?.name || 'User'}
                                </p>
                                <p className="text-xs text-gray-500">
                                    {currentUser?.role || 'Loading...'}
                                </p>
                            </div>
                        </div>
                        <button
                            onClick={handleLogout}
                            className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg"
                        >
                            <LogOut className="w-4 h-4 mr-2" />
                            Sign out
                        </button>
                    </div>
                </div>
            </div>

            {/* Main content */}
            <div
                className={`transition-all duration-200 ${sidebarOpen ? 'lg:pl-64' : ''
                    }`}
            >
                {/* Top bar */}
                <div className="sticky top-0 z-40 bg-white border-b border-gray-200">
                    <div className="flex items-center justify-between h-16 px-6">
                        <button
                            onClick={() => setSidebarOpen(!sidebarOpen)}
                            className="text-gray-500 hover:text-gray-700"
                        >
                            <Menu className="w-6 h-6" />
                        </button>

                        <div className="flex items-center space-x-4">
                            <div className="flex items-center space-x-2">
                                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                                <span className="text-sm text-gray-600">Live</span>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Page content */}
                <main className="p-6">
                    <Outlet />
                </main>
            </div>
        </div>
    );
}
