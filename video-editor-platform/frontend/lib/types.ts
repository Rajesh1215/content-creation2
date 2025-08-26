export interface FootageItem {
  id: string;
  name: string;
  path?: string;
  placeholder?: string;
  selected_path?: string | null;
  duration?: number;
  locked: boolean;
  constraints?: Record<string, any>;
}

export interface Component {
  id: string;
  name: string;
  type: string;
  settings: {
    dimensions: {
      width: number;
      height: number;
      aspect_ratio: string;
      resize_mode: string;
    };
  };
  footage: {
    static: FootageItem[];
    dynamic: FootageItem[];
  };
  operations: Array<{
    type: string;
    targets: string[];
    transition?: string;
    duration?: number;
  }>;
  metadata?: Record<string, any>;
}

export interface VideoFile {
  name: string;
  path: string;
  folder: string;
}

export interface ProcessRequest {
  component_id: string;
  dynamic_selections: Record<string, string>;
  output_name: string;
}