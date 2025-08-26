'use client';

import { useState, useEffect } from 'react';
import { api } from '@/lib/api';
import { ComponentProcessor } from '@/components/ComponentProcessor';

interface ComponentInfo {
  id: string;
  name: string;
  type: string;
  static_count: number;
  dynamic_count: number;
}

export default function HomePage() {
  const [components, setComponents] = useState<ComponentInfo[]>([]);
  const [selectedComponent, setSelectedComponent] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadComponents();
  }, []);

  const loadComponents = async () => {
    try {
      console.log('📋 Loading components...');
      const data = await api.getComponents();
      setComponents(data.components || []);
      console.log(`✅ Loaded ${data.components?.length || 0} components`);
    } catch (error) {
      console.error('❌ Error loading components:', error);
    } finally {
      setLoading(false);
    }
  };

  const selectComponent = (componentId: string) => {
    console.log(`📦 Selected component: ${componentId}`);
    setSelectedComponent(componentId);
  };

  const goBack = () => {
    setSelectedComponent(null);
  };

  if (selectedComponent) {
    return (
      <div className="min-h-screen bg-gray-50">
        {/* Navigation */}
        <nav className="bg-white shadow-sm border-b">
          <div className="max-w-6xl mx-auto px-6 py-4">
            <button
              onClick={goBack}
              className="flex items-center text-blue-600 hover:text-blue-700 font-medium"
            >
              ← Back to Components
            </button>
          </div>
        </nav>
        
        {/* Component Processor */}
        <ComponentProcessor componentId={selectedComponent} />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto px-6 py-8">
          <h1 className="text-3xl font-bold text-gray-900">Video Editor Platform</h1>
          <p className="text-gray-600 mt-2">Professional video component processing system</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-6 py-8">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
              <div className="text-gray-600">Loading components...</div>
            </div>
          </div>
        ) : components.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-gray-500 mb-4">📦 No components found</div>
            <div className="text-sm text-gray-400">
              Add component JSON files to backend/app/storage/components/
            </div>
          </div>
        ) : (
          <div>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-semibold text-gray-900">
                Available Components ({components.length})
              </h2>
              <button
                onClick={loadComponents}
                className="px-4 py-2 text-blue-600 hover:bg-blue-50 rounded-lg font-medium"
              >
                🔄 Refresh
              </button>
            </div>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {components.map((component) => (
                <div
                  key={component.id}
                  className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer"
                  onClick={() => selectComponent(component.id)}
                >
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h3 className="font-semibold text-gray-900">{component.name}</h3>
                      <p className="text-sm text-gray-500 mt-1">ID: {component.id}</p>
                    </div>
                    <div className="text-xs text-gray-400">
                      {component.type}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-gray-600">📎 Static footage:</span>
                      <span className="font-medium">{component.static_count}</span>
                    </div>
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-gray-600">🎯 Dynamic slots:</span>
                      <span className="font-medium">{component.dynamic_count}</span>
                    </div>
                  </div>

                  <div className="mt-4 pt-4 border-t">
                    <div className="text-blue-600 font-medium text-sm">
                      Click to configure →
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="max-w-6xl mx-auto px-6 py-4 text-center text-sm text-gray-500">
          Video Editor Platform - Professional Video Component Processing
        </div>
      </footer>
    </div>
  );
}
