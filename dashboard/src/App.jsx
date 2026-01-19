import React from 'react';
import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Bot, Users, Home, BarChart3, Settings } from 'lucide-react';

// Import pages
import Personas from './pages/Personas';
import Rooms from './pages/Rooms';
import Bots from './pages/Bots';
import Analytics from './pages/Analytics';
import Dashboard from './pages/Dashboard';

function Navigation() {
  const location = useLocation();

  const navItems = [
    { path: '/', label: 'Dashboard', icon: Home },
    { path: '/personas', label: 'Personas', icon: Users },
    { path: '/rooms', label: 'Rooms', icon: Settings },
    { path: '/bots', label: 'Bots', icon: Bot },
    { path: '/analytics', label: 'Analytics', icon: BarChart3 }
  ];

  return (
    <nav className="bg-blue-600 text-white shadow-lg">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-2">
            <Bot size={32} />
            <h1 className="text-xl font-bold">JitsiBot Platform</h1>
          </div>

          <div className="flex space-x-1">
            {navItems.map(({ path, label, icon: Icon }) => (
              <Link
                key={path}
                to={path}
                className={`flex items-center space-x-2 px-4 py-2 rounded transition-colors ${
                  location.pathname === path
                    ? 'bg-blue-700 font-semibold'
                    : 'hover:bg-blue-500'
                }`}
              >
                <Icon size={18} />
                <span>{label}</span>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-100">
        <Navigation />

        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/personas" element={<Personas />} />
            <Route path="/rooms" element={<Rooms />} />
            <Route path="/bots" element={<Bots />} />
            <Route path="/analytics" element={<Analytics />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
