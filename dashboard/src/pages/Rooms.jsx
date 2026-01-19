import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Play, ExternalLink } from 'lucide-react';
import client from '../api/client';

export default function Rooms() {
  const [rooms, setRooms] = useState([]);
  const [personas, setPersonas] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [formData, setFormData] = useState({
    name: '',
    platform: 'daily',
    room_url: '',
    persona_id: ''
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [roomsRes, personasRes] = await Promise.all([
        client.get('/api/rooms'),
        client.get('/api/personas')
      ]);
      setRooms(roomsRes.data);
      setPersonas(personasRes.data);
    } catch (error) {
      console.error('Failed to load data:', error);
      alert('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!formData.persona_id) {
      alert('Please select a persona');
      return;
    }

    try {
      const response = await client.post('/api/rooms', {
        ...formData,
        persona_id: parseInt(formData.persona_id)
      });

      setShowForm(false);
      setFormData({
        name: '',
        platform: 'daily',
        room_url: '',
        persona_id: ''
      });
      loadData();

      alert(`Room created successfully!\nBot ID: ${response.data.bot_id}\nContainer: ${response.data.container_id}`);
    } catch (error) {
      console.error('Failed to create room:', error);
      alert('Failed to create room: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleDelete = async (id, name) => {
    if (!confirm(`Delete room "${name}" and stop all associated bots?`)) return;

    try {
      await client.delete(`/api/rooms/${id}`);
      loadData();
      alert('Room deleted successfully');
    } catch (error) {
      console.error('Failed to delete room:', error);
      alert('Failed to delete room: ' + (error.response?.data?.detail || error.message));
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading...</div>;
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">Rooms</h1>
        <button
          onClick={() => setShowForm(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center space-x-2 hover:bg-blue-700 transition"
        >
          <Plus size={20} />
          <span>New Room & Deploy Bot</span>
        </button>
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full">
            <h2 className="text-2xl font-bold mb-4">Create Room & Deploy Bot</h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Room Name *</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({...formData, name: e.target.value})}
                  placeholder="e.g., demo-client-acme"
                  className="w-full border rounded-lg px-3 py-2"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Platform</label>
                <select
                  value={formData.platform}
                  onChange={(e) => setFormData({...formData, platform: e.target.value})}
                  className="w-full border rounded-lg px-3 py-2"
                >
                  <option value="daily">Daily.co</option>
                  <option value="jitsi">Jitsi (Phase 3)</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Room URL *</label>
                <input
                  type="url"
                  value={formData.room_url}
                  onChange={(e) => setFormData({...formData, room_url: e.target.value})}
                  placeholder="https://you.daily.co/your-room-name"
                  className="w-full border rounded-lg px-3 py-2"
                  required
                />
                <p className="text-xs text-gray-600 mt-1">
                  Create a Daily.co room at <a href="https://dashboard.daily.co" target="_blank" className="text-blue-600">dashboard.daily.co</a>
                </p>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Persona *</label>
                <select
                  value={formData.persona_id}
                  onChange={(e) => setFormData({...formData, persona_id: e.target.value})}
                  className="w-full border rounded-lg px-3 py-2"
                  required
                >
                  <option value="">Select a persona...</option>
                  {personas.map((persona) => (
                    <option key={persona.id} value={persona.id}>
                      {persona.name} ({persona.language})
                    </option>
                  ))}
                </select>
                {personas.length === 0 && (
                  <p className="text-xs text-red-600 mt-1">
                    No personas available. <a href="/personas" className="underline">Create a persona first</a>.
                  </p>
                )}
              </div>

              <div className="flex space-x-3 pt-4">
                <button
                  type="submit"
                  className="flex-1 bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition"
                  disabled={personas.length === 0}
                >
                  <Play className="inline mr-2" size={16} />
                  Create & Deploy Bot
                </button>
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="flex-1 bg-gray-400 text-white px-4 py-2 rounded-lg hover:bg-gray-500 transition"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="grid gap-4">
        {rooms.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            No rooms yet. Create your first room to deploy a bot!
          </div>
        )}

        {rooms.map((room) => {
          const persona = personas.find(p => p.id === room.persona_id);

          return (
            <div key={room.id} className="bg-white rounded-lg shadow-md p-6">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center space-x-3">
                    <h3 className="text-xl font-bold">{room.name}</h3>
                    <span className={`px-2 py-1 rounded text-xs ${
                      room.status === 'active' ? 'bg-green-200 text-green-800' : 'bg-gray-200 text-gray-800'
                    }`}>
                      {room.status}
                    </span>
                    <span className="px-2 py-1 rounded text-xs bg-blue-200 text-blue-800">
                      {room.platform}
                    </span>
                  </div>

                  <div className="mt-2 space-y-1 text-sm">
                    <p className="text-gray-600">
                      <strong>URL:</strong>{' '}
                      <a href={room.room_url} target="_blank" className="text-blue-600 hover:underline">
                        {room.room_url}
                        <ExternalLink className="inline ml-1" size={14} />
                      </a>
                    </p>
                    <p className="text-gray-600">
                      <strong>Persona:</strong> {persona ? persona.name : 'Unknown'}
                    </p>
                    <p className="text-gray-600 text-xs">
                      Created: {new Date(room.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => handleDelete(room.id, room.name)}
                  className="text-red-600 hover:text-red-800 ml-4"
                  title="Delete room"
                >
                  <Trash2 size={20} />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
