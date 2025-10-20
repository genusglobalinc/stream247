# Stream247 - 24/7 Video Streaming Application

A Python-based desktop application that enables automated 24/7 video streaming to major platforms (YouTube, Twitch, Kick, Facebook) with cloud storage integration.

## 🎯 Overview

Stream247 provides a complete solution for content creators who want to run continuous video streams. The application handles video processing, cloud storage management, and RTMP streaming with a user-friendly GUI built with TkinterDnD2.

## ✨ Key Features

### Video Management
- **Drag-and-drop interface** for easy video file handling
- **Automatic video processing** with FFmpeg integration
- **Resolution optimization** (1080p, 720p, 480p) for various bandwidth requirements
- **Batch processing** support for multiple video files

### Cloud Integration
- **Backblaze B2 storage** (S3-compatible) for scalable video hosting
- **Automatic upload** to cloud storage after processing
- **Persistent storage** for 24/7 streaming availability
- **Cost-effective solution** with 10GB free tier

### Streaming Capabilities
- **Multi-platform support**: YouTube, Twitch, Kick, Facebook
- **RTMP streaming** with FFmpeg
- **24/7 continuous streaming** from cloud-hosted videos
- **Stream key management** with secure configuration storage

### User Experience
- **Intuitive setup wizard** with step-by-step instructions
- **Tabbed interface** for organized workflow (Upload, Metadata, Stream)
- **Real-time status updates** during processing and streaming
- **Configuration persistence** for quick re-use

## 🛠️ Technology Stack

- **Python 3.x** - Core application logic
- **Tkinter/TkinterDnD2** - Desktop GUI framework
- **boto3** - AWS SDK for Backblaze B2 integration
- **FFmpeg** - Video processing and streaming
- **OpenCV (cv2)** - Video analysis and metadata extraction
- **Backblaze B2** - S3-compatible cloud storage

## 📋 Prerequisites

### Required Software
- Python 3.8 or higher
- FFmpeg installed and available in system PATH
- Git (for cloning the repository)

### Required Accounts
1. **Backblaze B2 Account** (free tier available)
   - 10GB free storage
   - S3-compatible API
   - Sign up: https://www.backblaze.com/b2/sign-up.html

2. **Streaming Platform Account** (choose one or more)
   - YouTube Live
   - Twitch
   - Kick
   - Facebook Live

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/stream247.git
cd stream247
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg
- **Windows**: Download from https://ffmpeg.org/download.html
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt-get install ffmpeg`

## ⚙️ Configuration

### First-Time Setup

1. **Launch the application**:
   ```bash
   python stream247.py
   ```

2. **Complete the setup wizard**:
   - Enter Backblaze B2 credentials (Key ID, Application Key, Bucket Name, Endpoint)
   - Select your streaming platform
   - Enter your stream key

### Backblaze B2 Setup

1. Create an account at https://www.backblaze.com/b2/sign-up.html
2. Navigate to **App Keys** → Create new Application Key
3. Create a bucket (e.g., `stream247-videos`)
4. Note your credentials:
   - Key ID
   - Application Key
   - Bucket Name
   - Endpoint URL (e.g., `https://s3.us-west-002.backblazeb2.com`)

### Stream Key Setup

Get your stream key from your chosen platform:
- **YouTube**: https://studio.youtube.com → Go Live → Stream Key
- **Twitch**: https://dashboard.twitch.tv/settings/stream
- **Kick**: https://kick.com/dashboard/settings/stream
- **Facebook**: https://www.facebook.com/live/producer

## 📖 Usage

### Workflow

1. **Upload & Resize** (Tab 1)
   - Drag and drop video files into the application
   - Select desired output resolution
   - Click "Process & Upload" to optimize and upload to B2

2. **Metadata** (Tab 2)
   - View video metadata and processing status
   - Confirm successful uploads

3. **Stream** (Tab 3)
   - Enter the B2 URL of your uploaded video
   - Click "Start Streaming" to begin 24/7 broadcast
   - Monitor stream status in real-time

### Example Use Cases

- **Music channels**: Stream music videos or audio visualizations 24/7
- **Gaming content**: Continuous gameplay or highlight reels
- **Educational content**: Tutorial videos or lectures on loop
- **Promotional content**: Product demonstrations or advertisements

## 🔐 Security Notes

- Configuration is stored locally in `~/.stream247/config.json`
- Stream keys and API credentials are never logged or transmitted
- Sensitive data is masked in the UI (password fields)
- Configuration file should never be committed to version control

## 🏗️ Architecture

```
stream247/
├── stream247.py          # Main application
├── requirements.txt      # Python dependencies
├── .gitignore           # Git ignore rules
└── README.md            # Documentation
```

### Key Components

- **Stream247App**: Main Tkinter application class
- **Setup Wizard**: First-time configuration interface
- **Upload Tab**: Video processing and cloud upload
- **Stream Tab**: RTMP streaming management
- **Config Management**: Secure credential storage

## 🔧 Technical Highlights

### Video Processing
- Leverages FFmpeg for efficient video transcoding
- Supports multiple output resolutions for bandwidth optimization
- Maintains aspect ratios during resizing

### Cloud Storage
- Uses Boto3 SDK for S3-compatible B2 API
- Implements multipart upload for large files
- Provides progress tracking during uploads

### Streaming
- RTMP protocol for universal platform compatibility
- FFmpeg-based streaming engine
- Supports continuous 24/7 operation

### Code Quality
- Object-oriented design with clear separation of concerns
- Comprehensive error handling and user feedback
- Configuration validation and setup guidance

## 🐛 Troubleshooting

### FFmpeg Not Found
Ensure FFmpeg is installed and available in your system PATH:
```bash
ffmpeg -version
```

### Upload Failures
- Verify Backblaze B2 credentials are correct
- Check bucket permissions and endpoint URL
- Ensure sufficient storage quota

### Streaming Issues
- Verify stream key is valid and not expired
- Check internet connection stability
- Confirm platform-specific streaming requirements

## 📝 Future Enhancements

- [ ] Multi-stream support (stream to multiple platforms simultaneously)
- [ ] Playlist management for video rotation
- [ ] Stream analytics and health monitoring
- [ ] Automated stream scheduling
- [ ] Stream overlay and branding options

## 📄 License

This project is available for portfolio and educational purposes.

## 🤝 Contributing

This is a portfolio project, but suggestions and feedback are welcome! Feel free to open an issue or submit a pull request.

## 👤 Author

Built to demonstrate full-stack development capabilities including:
- Desktop application development (Python/Tkinter)
- Cloud storage integration (S3-compatible APIs)
- Video processing (FFmpeg)
- RTMP streaming protocols
- User experience design

---

*For inquiries or collaboration opportunities, please reach out via GitHub.*
