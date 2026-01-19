import React, { useState, useEffect } from 'react';
import { Bot, Users, Home, MessageSquare, Activity } from 'lucide-react';
import client from '../api/client';

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadMetrics();
    const interval = setInterval(loadMetrics, 5000); // Refresh every 5s
    return () => clearInterval(interval);
  }, []);

  const loadMetrics = async () => {
    try {
      const res = await client.get('/api/metrics');
      setMetrics(res.data);
    } catch (error) {
      console.error('Failed to load metrics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading...</div>;
  }

  const cards = [
    {
      title: 'Total Personas',
      value: metrics?.total_personas || 0,
      icon: Users,
      color: 'bg-blue-500'
    },
    {
      title: 'Active Rooms',
      value: `${metrics?.active_rooms || 0} / ${metrics?.total_rooms || 0}`,
      icon: Home,
      color: 'bg-green-500'
    },
    {
      title: 'Active Bots',
      value: `${metrics?.active_bots || 0} / ${metrics?.total_bots || 0}`,
      icon: Bot,
      color: 'bg-purple-500'
    },
    {
      title: 'Conversations',
      value: metrics?.total_conversations || 0,
      icon: MessageSquare,
      color: 'bg-orange-500'
    }
  ];

  return (
    <div>
      <h1 className="text-3xl font-bold mb-8">Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {cards.map((card) => (
          <div key={card.title} className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">{card.title}</p>
                <p className="text-3xl font-bold mt-2">{card.value}</p>
              </div>
              <div className={`${card.color} p-3 rounded-full text-white`}>
                <card.icon size={24} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-8 bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-bold mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <a href="/personas" className="btn-primary">Create New Persona</a>
          <a href="/rooms" className="btn-primary">Create New Room</a>
          <a href="/analytics" className="btn-primary">View Analytics</a>
        </div>
      </div>
    </div>
  );
}
