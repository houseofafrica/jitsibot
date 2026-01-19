import React, { useState, useEffect } from 'react';
import { Download, Search } from 'lucide-react';
import client from '../api/client';

export default function Analytics() {
  const [rooms, setRooms] = useState([]);
  const [selectedRoom, setSelectedRoom] = useState('');
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadRooms();
  }, []);

  const loadRooms = async () => {
    try {
      const res = await client.get('/api/rooms');
      setRooms(res.data);
    } catch (error) {
      console.error('Failed to load rooms:', error);
    }
  };

  const loadConversations = async (roomId) => {
    setLoading(true);
    try {
      const res = await client.get(`/api/conversations/${roomId}?limit=200`);
      setConversations(res.data.reverse()); // Show chronological order
    } catch (error) {
      console.error('Failed to load conversations:', error);
      alert('Failed to load conversations');
    } finally {
      setLoading(false);
    }
  };

  const handleRoomSelect = (roomId) => {
    setSelectedRoom(roomId);
    if (roomId) {
      loadConversations(roomId);
    } else {
      setConversations([]);
    }
  };

  const exportConversations = (format) => {
    if (!conversations.length) {
      alert('No conversations to export');
      return;
    }

    let content = '';
    let filename = `conversations_room_${selectedRoom}_${Date.now()}`;

    if (format === 'json') {
      content = JSON.stringify(conversations, null, 2);
      filename += '.json';
    } else if (format === 'csv') {
      const headers = 'ID,Speaker Type,Speaker Name,Message,Timestamp\n';
      const rows = conversations.map(c =>
        `${c.id},"${c.speaker_type}","${c.speaker_name || ''}","${c.message_text.replace(/"/g, '""')}","${c.timestamp}"`
      ).join('\n');
      content = headers + rows;
      filename += '.csv';
    } else if (format === 'txt') {
      content = conversations.map(c =>
        `[${new Date(c.timestamp).toLocaleString()}] ${c.speaker_type.toUpperCase()}: ${c.message_text}`
      ).join('\n\n');
      filename += '.txt';
    }

    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      <h1 className="text-3xl font-bold mb-8">Analytics & Conversations</h1>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center space-x-4">
          <div className="flex-1">
            <label className="block text-sm font-medium mb-2">Select Room</label>
            <select
              value={selectedRoom}
              onChange={(e) => handleRoomSelect(e.target.value)}
              className="w-full border rounded-lg px-3 py-2"
            >
              <option value="">Choose a room...</option>
              {rooms.map((room) => (
                <option key={room.id} value={room.id}>
                  {room.name} ({room.platform})
                </option>
              ))}
            </select>
          </div>

          {selectedRoom && conversations.length > 0 && (
            <div className="flex space-x-2 pt-6">
              <button
                onClick={() => exportConversations('json')}
                className="bg-blue-600 text-white px-3 py-2 rounded-lg hover:bg-blue-700 transition text-sm"
                title="Export as JSON"
              >
                <Download size={16} className="inline mr-1" />
                JSON
              </button>
              <button
                onClick={() => exportConversations('csv')}
                className="bg-green-600 text-white px-3 py-2 rounded-lg hover:bg-green-700 transition text-sm"
                title="Export as CSV"
              >
                <Download size={16} className="inline mr-1" />
                CSV
              </button>
              <button
                onClick={() => exportConversations('txt')}
                className="bg-purple-600 text-white px-3 py-2 rounded-lg hover:bg-purple-700 transition text-sm"
                title="Export as TXT"
              >
                <Download size={16} className="inline mr-1" />
                TXT
              </button>
            </div>
          )}
        </div>
      </div>

      {loading && (
        <div className="text-center py-8">Loading conversations...</div>
      )}

      {!loading && selectedRoom && conversations.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          No conversations yet in this room.
        </div>
      )}

      {!loading && conversations.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold mb-4">
            Conversation History ({conversations.length} messages)
          </h2>

          <div className="space-y-3 max-h-[600px] overflow-y-auto">
            {conversations.map((conv) => (
              <div
                key={conv.id}
                className={`p-4 rounded-lg ${
                  conv.speaker_type === 'user'
                    ? 'bg-blue-50 border-l-4 border-blue-500'
                    : 'bg-green-50 border-l-4 border-green-500'
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 rounded text-xs font-bold ${
                      conv.speaker_type === 'user'
                        ? 'bg-blue-200 text-blue-800'
                        : 'bg-green-200 text-green-800'
                    }`}>
                      {conv.speaker_type.toUpperCase()}
                    </span>
                    {conv.speaker_name && (
                      <span className="text-sm text-gray-600">{conv.speaker_name}</span>
                    )}
                  </div>
                  <span className="text-xs text-gray-500">
                    {new Date(conv.timestamp).toLocaleString()}
                  </span>
                </div>
                <p className="text-gray-800">{conv.message_text}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
