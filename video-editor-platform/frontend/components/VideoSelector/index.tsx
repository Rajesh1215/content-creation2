'use client';

import { VideoFile, FootageItem } from '@/lib/types';

interface VideoSelectorProps {
  slot: FootageItem;
  availableVideos: VideoFile[];
  selectedPath: string;
  onSelect: (slotId: string, videoPath: string) => void;
}

export function VideoSelector({ 
  slot, 
  availableVideos, 
  selectedPath, 
  onSelect 
}: VideoSelectorProps) {
  const handleSelectionChange = (event: React.ChangeEvent<HTMLSelectElement>) => {
    const videoPath = event.target.value;
    console.log(`📹 User selected: ${slot.name} -> ${videoPath}`);
    onSelect(slot.id, videoPath);
  };

  return (
    <div className="border border-gray-200 rounded-lg p-4 bg-white shadow-sm">
      <div className="flex items-start justify-between mb-3">
        <div>
          <h4 className="font-medium text-gray-900">{slot.name}</h4>
          {slot.placeholder && (
            <p className="text-sm text-gray-500">{slot.placeholder}</p>
          )}
        </div>
        <div className="text-xs text-gray-400">
          ID: {slot.id}
        </div>
      </div>

      {/* Constraints */}
      {slot.constraints && Object.keys(slot.constraints).length > 0 && (
        <div className="mb-3">
          <div className="text-xs font-medium text-gray-600 mb-1">Constraints:</div>
          <div className="text-xs text-gray-500">
            {Object.entries(slot.constraints).map(([key, value]) => (
              <span key={key} className="inline-block mr-2 px-2 py-1 bg-gray-100 rounded">
                {key}: {String(value)}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Video Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Video:
        </label>
        <select
          className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          value={selectedPath || ''}
          onChange={handleSelectionChange}
        >
          <option value="">-- Choose a video --</option>
          {availableVideos.map((video, idx) => (
            <option key={idx} value={video.path}>
              📁 {video.folder}/{video.name}
            </option>
          ))}
        </select>
      </div>

      {/* Selected video info */}
      {selectedPath && (
        <div className="mt-2 p-2 bg-green-50 border border-green-200 rounded text-sm">
          <div className="text-green-700">
            ✅ Selected: {selectedPath}
          </div>
        </div>
      )}
    </div>
  );
}