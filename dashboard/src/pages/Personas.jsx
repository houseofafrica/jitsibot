import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Edit } from 'lucide-react';
import client from '../api/client';

export default function Personas() {
  const [personas, setPersonas] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    system_prompt: '',
    voice_id: '21m00Tcm4TlvDq8ikWAM',
    language: 'fr-FR',
    temperature: 0.7
  });

  useEffect(() => {
    loadPersonas();
  }, []);

  const loadPersonas = async () => {
    try {
      const res = await client.get('/api/personas');
      setPersonas(res.data);
    } catch (error) {
      console.error('Failed to load personas:', error);
      alert('Failed to load personas');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await client.post('/api/personas', formData);
      setShowForm(false);
      setFormData({
        name: '',
        description: '',
        system_prompt: '',
        voice_id: '21m00Tcm4TlvDq8ikWAM',
        language: 'fr-FR',
        temperature: 0.7
      });
      loadPersonas();
      alert('Persona created successfully!');
    } catch (error) {
      console.error('Failed to create persona:', error);
      alert('Failed to create persona: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleDelete = async (id, name) => {
    if (!confirm(`Delete persona "${name}"?`)) return;

    try {
      await client.delete(`/api/personas/${id}`);
      loadPersonas();
      alert('Persona deleted successfully');
    } catch (error) {
      console.error('Failed to delete persona:', error);
      alert('Failed to delete persona: ' + (error.response?.data?.detail || error.message));
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading...</div>;
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">Personas</h1>
        <button
          onClick={() => setShowForm(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center space-x-2 hover:bg-blue-700 transition"
        >
          <Plus size={20} />
          <span>New Persona</span>
        </button>
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full max-h-screen overflow-y-auto">
            <h2 className="text-2xl font-bold mb-4">Create New Persona</h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Name *</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({...formData, name: e.target.value})}
                  placeholder="e.g., Commercial Assistant"
                  className="w-full border rounded-lg px-3 py-2"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Description</label>
                <input
                  type="text"
                  value={formData.description}
                  onChange={(e) => setFormData({...formData, description: e.target.value})}
                  placeholder="Short description"
                  className="w-full border rounded-lg px-3 py-2"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">System Prompt *</label>
                <textarea
                  value={formData.system_prompt}
                  onChange={(e) => setFormData({...formData, system_prompt: e.target.value})}
                  placeholder="You are a helpful assistant..."
                  className="w-full border rounded-lg px-3 py-2 font-mono text-sm"
                  rows="10"
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Voice ID (ElevenLabs)</label>
                  <input
                    type="text"
                    value={formData.voice_id}
                    onChange={(e) => setFormData({...formData, voice_id: e.target.value})}
                    className="w-full border rounded-lg px-3 py-2"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-1">Language</label>
                  <select
                    value={formData.language}
                    onChange={(e) => setFormData({...formData, language: e.target.value})}
                    className="w-full border rounded-lg px-3 py-2"
                  >
                    <option value="fr-FR">Français (FR)</option>
                    <option value="en-US">English (US)</option>
                    <option value="en-GB">English (GB)</option>
                    <option value="es-ES">Español (ES)</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">
                  Temperature: {formData.temperature}
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={formData.temperature}
                  onChange={(e) => setFormData({...formData, temperature: parseFloat(e.target.value)})}
                  className="w-full"
                />
              </div>

              <div className="flex space-x-3 pt-4">
                <button
                  type="submit"
                  className="flex-1 bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition"
                >
                  Create Persona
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
        {personas.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            No personas yet. Create your first persona to get started!
          </div>
        )}

        {personas.map((persona) => (
          <div key={persona.id} className="bg-white rounded-lg shadow-md p-6">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <h3 className="text-xl font-bold">{persona.name}</h3>
                <p className="text-gray-600 text-sm mt-1">{persona.description}</p>

                <div className="mt-3 flex flex-wrap gap-2 text-xs">
                  <span className="bg-gray-200 px-2 py-1 rounded">Voice: {persona.voice_id}</span>
                  <span className="bg-gray-200 px-2 py-1 rounded">Lang: {persona.language}</span>
                  <span className="bg-gray-200 px-2 py-1 rounded">Temp: {persona.temperature}</span>
                </div>

                <details className="mt-3">
                  <summary className="cursor-pointer text-blue-600 text-sm">View System Prompt</summary>
                  <pre className="mt-2 bg-gray-100 p-3 rounded text-xs overflow-x-auto">
                    {persona.system_prompt}
                  </pre>
                </details>
              </div>

              <button
                onClick={() => handleDelete(persona.id, persona.name)}
                className="text-red-600 hover:text-red-800 ml-4"
                title="Delete persona"
              >
                <Trash2 size={20} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
