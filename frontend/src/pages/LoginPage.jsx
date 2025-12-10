import { useMsal } from '@azure/msal-react';
import { loginRequest } from '../config/authConfig';
import { Shield, AlertTriangle, MapPin } from 'lucide-react';

export default function LoginPage() {
    const { instance } = useMsal();

    const handleLogin = () => {
        instance.loginRedirect(loginRequest);
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center p-4">
            <div className="max-w-md w-full">
                <div className="card text-center">
                    <div className="flex justify-center mb-6">
                        <div className="p-4 bg-primary-100 rounded-full">
                            <Shield className="w-12 h-12 text-primary-600" />
                        </div>
                    </div>

                    <h1 className="text-3xl font-bold mb-2">
                        Road Detection System
                    </h1>
                    <p className="text-gray-600 mb-8">
                        Smart road issue detection for the City of Midland
                    </p>

                    <div className="grid grid-cols-3 gap-4 mb-8">
                        <div className="text-center">
                            <AlertTriangle className="w-8 h-8 text-amber-500 mx-auto mb-2" />
                            <p className="text-sm text-gray-600">AI Detection</p>
                        </div>
                        <div className="text-center">
                            <MapPin className="w-8 h-8 text-red-500 mx-auto mb-2" />
                            <p className="text-sm text-gray-600">GPS Tracking</p>
                        </div>
                        <div className="text-center">
                            <Shield className="w-8 h-8 text-green-500 mx-auto mb-2" />
                            <p className="text-sm text-gray-600">Secure</p>
                        </div>
                    </div>

                    <button
                        onClick={handleLogin}
                        className="btn btn-primary w-full text-lg py-3"
                    >
                        Sign in with Microsoft
                    </button>

                    <p className="text-xs text-gray-500 mt-6">
                        Authorized personnel only. This system is protected by Azure Active Directory.
                    </p>
                </div>
            </div>
        </div>
    );
}
