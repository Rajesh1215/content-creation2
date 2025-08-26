'use client';

import { useState, useEffect } from 'react';
import { Component, VideoFile } from '@/lib/types';
import { api } from '@/lib/api';
import { VideoSelector } from '../VideoSelector';
import { LogConsole } from '../LogConsole';

interface ComponentProcessorProps {
  componentId: string;
}

export function ComponentProcessor({ componentId }: ComponentProcessorProps) {
  const [component, setComponent] = useState<Component | null>(null);
  const [availableVideos, setAvailableVideos] = useState<VideoFile[]>([]);
  const [selections, setSelections] = useState<Record<string, string>>({});
  const [processing, setProcessing] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [componentId]);

  const loadData = async () => {
    try {
      addLog(`🔄 Loading component and videos for ${componentId}...`);
      
      const [componentData, videosData] = await Promise.all([
        api.getComponent(componentId),
        api.getAvailableVideos()
      ]);
      
      setComponent(componentData);
      setAvailableVideos(videosData.videos);
      addLog(`✅ Loaded component: ${componentData.name}`);
      addLog(`✅ Found ${videosData.videos.length} available videos`);
      
      // Log component structure
      const staticCount = componentData.footage.static?.length || 0;
      const dynamicCount = componentData.footage.dynamic?.length || 0;
      addLog(`📊 Component has ${staticCount} static and ${dynamicCount} dynamic footage items`);
      
    } catch (error) {
      console.error('❌ Error loading data:', error);
      addLog(`❌ Error: ${error}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSlotSelection = (slotId: string, videoPath: string) => {
    console.log(`📹 Slot selection updated: ${slotId} -> ${videoPath}`);
    
    setSelections(prev => ({
      ...prev,
      [slotId]: videoPath
    }));
    
    addLog(`📹 Selected "${videoPath}" for slot "${slotId}"`);
  };

  const processComponent = async () => {
    if (!component) return;

    console.log('🎬 Starting component processing...');
    console.log('Dynamic selections:', selections);
    
    setProcessing(true);
    addLog('🎬 Starting video processing...');
    addLog('📋 Current selections:');
    
    Object.entries(selections).forEach(([slotId, path]) => {
      addLog(`  - ${slotId}: ${path}`);
    });

    try {
      const outputName = `${component.name.replace(/\s+/g, '_')}_${Date.now()}`;
      
      const response = await api.processComponent({
        component_id: componentId,
        dynamic_selections: selections,
        output_name: outputName
      });

      addLog(`✅ SUCCESS! Video processed successfully`);
      addLog(`📁 Output saved to: ${response.output_path}`);
      addLog(`🎉 Processing complete!`);
      
    } catch (error: any) {
      console.error('❌ Processing failed:', error);
      addLog(`❌ ERROR: ${error?.response?.data?.detail || error.message}`);
    } finally {
      setProcessing(false);
    }
  };

  const addLog = (message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    const logMessage = `[${timestamp}] ${message}`;
    console.log(logMessage);
    setLogs(prev => [...prev, logMessage]);
  };

  const canProcess = component && 
    component.footage.dynamic.every(slot => 
      slot.selected_path || selections[slot.id]
    );

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
          <div className="text-gray-600">Loading component...</div>
        </div>
      </div>
    );
  }

  if (!component) {
    return (
      <div className="p-6 text-center">
        <div className="text-red-600 mb-2">❌ Component not found</div>
        <div className="text-gray-500">Component ID: {componentId}</div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{component.name}</h1>
            <p className="text-gray-600 mt-1">Component ID: {component.id}</p>
          </div>
          <div className="text-right text-sm text-gray-500">
            <div>Type: {component.type}</div>
            <div>Resolution: {component.settings.dimensions.width}x{component.settings.dimensions.height}</div>
          </div>
        </div>

        {component.metadata?.description && (
          <p className="text-gray-700 mb-4">{component.metadata.description}</p>
        )}

        {/* Component Stats */}
        <div className="flex gap-4 text-sm">
          <div className="bg-blue-50 px-3 py-1 rounded-full">
            📎 {component.footage.static?.length || 0} Static footage
          </div>
          <div className="bg-green-50 px-3 py-1 rounded-full">
            🎯 {component.footage.dynamic?.length || 0} Dynamic slots
          </div>
          <div className="bg-purple-50 px-3 py-1 rounded-full">
            ⚙️ {component.operations?.length || 0} Operations
          </div>
        </div>
      </div>

      {/* Static Footage Display */}
      {component.footage.static && component.footage.static.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-lg font-semibold mb-4">📎 Static Footage</h2>
          <div className="space-y-2">
            {component.footage.static.map((item) => (
              <div key={item.id} className="flex items-center justify-between p-3 bg-gray-50 rounded">
                <div>
                  <div className="font-medium">{item.name}</div>
                  <div className="text-sm text-gray-600">{item.path}</div>
                </div>
                <div className="text-sm text-gray-500">
                  🔒 Locked {item.duration && `(${item.duration}s)`}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Dynamic Slots */}
      {component.footage.dynamic && component.footage.dynamic.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-lg font-semibold mb-4">
            🎯 Dynamic Footage Slots ({component.footage.dynamic.length})
          </h2>
          <div className="grid gap-4 md:grid-cols-1 lg:grid-cols-2">
            {component.footage.dynamic.map((slot) => (
              <VideoSelector
                key={slot.id}
                slot={slot}
                availableVideos={availableVideos}
                selectedPath={selections[slot.id] || ''}
                onSelect={handleSlotSelection}
              />
            ))}
          </div>
        </div>
      )}

      {/* Operations Display */}
      {component.operations && component.operations.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-lg font-semibold mb-4">⚙️ Operations</h2>
          <div className="space-y-2">
            {component.operations.map((op, idx) => (
              <div key={idx} className="p-3 bg-gray-50 rounded">
                <div className="font-medium">Operation {idx + 1}: {op.type}</div>
                <div className="text-sm text-gray-600">
                  Targets: {op.targets?.join(', ') || 'None'}
                  {op.transition && ` | Transition: ${op.transition}`}
                  {op.duration && ` | Duration: ${op.duration}s`}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Process Button */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-semibold">Ready to Process?</h3>
            <p className="text-sm text-gray-600">
              {canProcess 
                ? '✅ All dynamic slots are filled. Ready to process!' 
                : '⏳ Please fill all dynamic slots before processing.'
              }
            </p>
          </div>
          <button
            onClick={processComponent}
            disabled={processing || !canProcess}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-medium"
          >
            {processing ? (
              <span className="flex items-center">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Processing...
              </span>
            ) : (
              '🎬 Process Component'
            )}
          </button>
        </div>
      </div>

      {/* Log Console */}
      <LogConsole logs={logs} />
    </div>
  );
}