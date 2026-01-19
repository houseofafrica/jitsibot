import React, { useState, useEffect } from 'react';
import { StopCircle, FileText, Activity } from 'lucide-react';
import client from '../api/client';

export default function Bots() {
  const [bots, setBots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedLogs, setSelectedLogs] = useState(null);

  useEffect(() => {
    loadBots();
    const interval = setInterval(loadBots, 5000); // Refresh every 5s
    return () => clearInterval(interval);
  }, []);

  const loadBots = async () => {
    try {
      const res = await client.get('/api/bots');
      setBots(res.data);
    } catch (error) {
      console.error('Failed to load bots:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStop = async (botId) => {
    if (!confirm('Stop this bot?')) return;

    try {
      await client.post(`/api/bots/${botId}/stop`);
      loadBots();
      alert('Bot stopped successfully');
    } catch (error) {
      console.error('Failed to stop bot:', error);
      alert('Failed to stop bot: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleViewLogs = async (botId) => {
    try {
      const res = await client.get(`/api/bots/${botId}/logs?tail=200`);
      setSelectedLogs(res.data.logs);
    } catch (error) {
      console.error('Failed to load logs:', error);
      alert('Failed to load logs');
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      starting: 'bg-yellow-200 text-yellow-800',
      running: 'bg-green-200 text-green-800',
      stopped: 'bg-gray-200 text-gray-800',
      error: 'bg-red-200 text-red-800'
    };
    return colors[status] || 'bg-gray-200 text-gray-800';
  };

  if (loading) {
    return <div className="text-center py-8">Loading...</div>;
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">Bots Monitor</h1>
        <div className="flex items-center space-x-2 text-sm text-gray-600">
          <Activity size={16} className="animate-pulse" />
          <span>Auto-refresh every 5s</span>
        </div>
      </div>

      {selectedLogs && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg p-6 max-w-4xl w-full max-h-screen flex flex-col">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Bot Logs</h2>
              <button
                onClick={() => setSelectedLogs(null)}
                className="text-gray-600 hover:text-gray-800"
              >
                ✕
              </button>
            </div>

            <pre className="flex-1 overflow-auto bg-gray-900 text-green-400 p-4 rounded text-xs font-mono">
              {selectedLogs}
            </pre>
          </div>
        </div>
      )}

      <div className="grid gap-4">
        {bots.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            No bots yet. Create a room to deploy a bot!
          </div>
        )}

        {bots.map((bot) => (
          <div key={bot.id} className="bg-white rounded-lg shadow-md p-6">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <div className="flex items-center space-x-3 mb-2">
                  <h3 className="text-lg font-bold">Bot #{bot.id}</h3>
                  <span className={`px-2 py-1 rounded text-xs ${getStatusColor(bot.status)}`}>
                    {bot.status}
                  </span>
                </div>

                <div className="space-y-1 text-sm text-gray-600">
                  <p><strong>Room ID:</strong> {bot.room_id}</p>
                  <p><strong>Persona ID:</strong> {bot.persona_id || 'N/A'}</p>
                  {bot.container_id && (
                    <p><strong>Container:</strong> <code className="bg-gray-100 px-1 rounded">{bot.container_id}</code></p>
                  )}
                  <p><strong>Started:</strong> {new Date(bot.started_at).toLocaleString()}</p>
                  {bot.stopped_at && (
                    <p><strong>Stopped:</strong> {new Date(bot.stopped_at).toLocaleString()}</p>
                  )}
                  {bot.error_message && (
                    <p className="text-red-600"><strong>Error:</strong> {bot.error_message}</p>
                  )}
                </div>
              </div>

              <div className="flex space-x-2 ml-4">
                {bot.container_id && (
                  <button
                    onClick={() => handleViewLogs(bot.id)}
                    className="text-blue-600 hover:text-blue-800"
                    title="View logs"
                  >
                    <FileText size={20} />
                  </button>
                )}

                {bot.status === 'running' && (
                  <button
                    onClick={() => handleStop(bot.id)}
                    className="text-red-600 hover:text-red-800"
                    title="Stop bot"
                  >
                    <StopCircle size={20} />
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="font-bold text-blue-900 mb-2">Status Legend</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-sm">
          <div><span className={`px-2 py-1 rounded text-xs ${getStatusColor('starting')}`}>starting</span> - Bot initializing</div>
          <div><span className={`px-2 py-1 rounded text-xs ${getStatusColor('running')}`}>running</span> - Bot active in room</div>
          <div><span className={`px-2 py-1 rounded text-xs ${getStatusColor('stopped')}`}>stopped</span> - Bot terminated</div>
          <div><span className={`px-2 py-1 rounded text-xs ${getStatusColor('error')}`}>error</span> - Bot crashed</div>
        </div>
      </div>
    </div>
  );
}
