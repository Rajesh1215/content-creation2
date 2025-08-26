# Video Editor Platform

Professional video component processing system with FastAPI backend and Next.js frontend.

## Project Structure

```
video-editor-platform/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # API endpoints
│   │   ├── models/            # Data models
│   │   ├── services/          # Business logic
│   │   ├── core/              # Core utilities (logging)
│   │   └── storage/           # File storage
│   │       ├── input/         # Input videos and assets
│   │       ├── output/        # Processed videos
│   │       └── components/    # Component JSON definitions
│   └── requirements.txt
└── frontend/                   # Next.js frontend
    ├── components/            # React components
    ├── lib/                   # Utilities and API client
    └── app/                   # App pages
```

## Features

### Component System
- **Static Footage**: Fixed video assets that are part of the component
- **Dynamic Slots**: Placeholders that users can fill with their own videos
- **JSON Configuration**: Components defined in JSON with path-based video selection
- **Path Management**: Videos selected by path from available footage

### Video Processing
- **Concatenation**: Combine multiple videos in sequence
- **Transitions**: Support for fade and other transition effects
- **Caching**: Efficient MoviePy object caching to avoid reloading
- **Logging**: Comprehensive console logging for debugging

### User Interface
- **Component Browser**: View and select available components
- **Video Selector**: Choose videos for dynamic slots with constraints
- **Real-time Console**: Live logging output for debugging
- **Processing Status**: Visual feedback during video processing

## Setup Instructions

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start the FastAPI server:
```bash
python -m app.main
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

### 1. Add Videos
Place your video files in `backend/app/storage/input/`:
- `videos/` - General video content
- `logos/` - Logo animations and branding

### 2. Create Components
Add component JSON files to `backend/app/storage/components/`:

```json
{
  "id": "comp_001",
  "name": "Professional Intro",
  "footage": {
    "static": [
      {
        "id": "logo",
        "name": "Company Logo",
        "path": "input/logos/company_logo.mp4",
        "locked": true
      }
    ],
    "dynamic": [
      {
        "id": "main_content",
        "name": "Main Video",
        "placeholder": "Select your main video",
        "selected_path": null,
        "constraints": {
          "min_duration": 5.0,
          "aspect_ratio": "16:9"
        }
      }
    ]
  },
  "operations": [
    {
      "type": "concatenate",
      "targets": ["logo", "main_content"]
    }
  ]
}
```

### 3. Process Videos
1. Open the frontend at `http://localhost:3000`
2. Select a component from the list
3. Choose videos for dynamic slots
4. Click "Process Component"
5. Monitor progress in the console
6. Find output videos in `backend/app/storage/output/`

## API Endpoints

- `GET /api/components` - List all components
- `GET /api/components/{id}` - Get specific component
- `GET /api/process/available-videos` - List available videos
- `POST /api/process/process` - Process component with selections

## Component Configuration

### Static Footage
- Fixed video assets included in every render
- Defined with `path` pointing to video file
- `locked: true` prevents modification

### Dynamic Slots
- User-fillable placeholders
- `placeholder` text for UI guidance
- `constraints` for video requirements
- `selected_path` filled during processing

### Operations
- `concatenate`: Combine videos in sequence
- `targets`: Array of footage IDs to process
- `transition`: Optional transition effects

## Logging System

The platform includes comprehensive logging:
- **API Logger**: Request/response logging
- **Service Logger**: Business logic operations
- **Video Logger**: MoviePy operations and caching

Console output uses color coding:
- 🔄 Process starting
- ✅ Success operations
- ❌ Error conditions
- 📹 Video operations
- 📦 Component operations

## Development Notes

- Backend uses MoviePy for video processing
- Frontend built with Next.js 14 and TypeScript
- Path-based video selection system
- Efficient caching prevents video reloading
- All operations logged for debugging

## Sample Components

The project includes two sample components:
- `comp_001`: Professional intro with logo + dynamic content
- `comp_002`: Simple 3-video concatenation

## Output Management

Processed videos are saved to `backend/app/storage/output/` with timestamped filenames for organization.