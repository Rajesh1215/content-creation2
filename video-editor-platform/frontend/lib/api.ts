import axios from 'axios';
import { Component, VideoFile, ProcessRequest } from './types';

const API_BASE = 'http://localhost:8000/api';

export const api = {
  // Components
  async getComponents() {
    console.log('📋 Fetching components list...');
    const response = await axios.get(`${API_BASE}/components`);
    console.log('✅ Components loaded:', response.data);
    return response.data;
  },

  async getComponent(id: string): Promise<Component> {
    console.log(`📦 Fetching component: ${id}`);
    const response = await axios.get(`${API_BASE}/components/${id}`);
    console.log('✅ Component loaded:', response.data);
    return response.data;
  },

  // Videos
  async getAvailableVideos(): Promise<{ videos: VideoFile[] }> {
    console.log('📂 Fetching available videos...');
    const response = await axios.get(`${API_BASE}/process/available-videos`);
    console.log(`✅ Found ${response.data.videos.length} videos`);
    return response.data;
  },

  // Processing
  async processComponent(request: ProcessRequest) {
    console.log('🎬 Starting component processing...');
    console.log('Request:', request);
    const response = await axios.post(`${API_BASE}/process/process`, request);
    console.log('✅ Processing complete:', response.data);
    return response.data;
  }
};