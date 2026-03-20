# 🎓 Campus Pulse AI

Smart Crowd Prediction System using Computer Vision and Machine Learning

## 🚀 Features

- **📸 Real-time People Detection**: Upload images to detect people using YOLOv8
- **🔮 Crowd Prediction**: Predict crowd levels for specific locations and times
- **📊 Historical Analytics**: Track crowd patterns over time
- **⏰ Best/Worst Times**: Find optimal times to visit locations
- **🎯 Smart Recommendations**: Get personalized recommendations based on crowd data
- **📱 Responsive Design**: Modern web interface that works on all devices

## 📁 Project Structure

```
CampusPulseAI/
├── backend/
│   ├── main.py              # Main FastAPI application
│   ├── routes/
│   │   ├── upload.py        # Image upload and detection
│   │   ├── predict.py       # Crowd prediction endpoints
│   │   └── history.py       # Historical data endpoints
│   ├── services/
│   │   ├── detection.py     # People detection service
│   │   ├── prediction.py    # Crowd prediction service
│   │   └── db_service.py    # Database service layer
│   └── config/
│       └── db.py           # Database configuration
├── frontend/
│   ├── index.html          # Main web interface
│   ├── style.css           # Custom styles
│   └── script.js           # Frontend JavaScript
├── uploads/                # Uploaded images
├── static/                 # Static files
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **YOLOv8**: State-of-the-art object detection model
- **OpenCV**: Computer vision library
- **Python**: Core programming language

### Frontend
- **HTML5**: Modern markup
- **Tailwind CSS**: Utility-first CSS framework
- **Chart.js**: Data visualization
- **JavaScript**: Interactive functionality

### AI/ML
- **Ultralytics**: YOLOv8 implementation
- **PyTorch**: Deep learning framework
- **Pillow**: Image processing

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CampusPulseAI
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the backend server**
   ```bash
   cd backend
   python main.py
   ```

4. **Open the web interface**
   - Navigate to `http://localhost:8000`
   - Or open `frontend/index.html` directly

## 📡 API Endpoints

### Upload & Detection
- `POST /upload-image` - Upload image for people detection

### Prediction
- `GET /predict` - Get crowd prediction for location/time
- `GET /best-times` - Get best/worst times for location

### History & Analytics
- `GET /history` - Get historical crowd data
- `GET /summary` - Get location statistics

### System
- `GET /` - Root endpoint with system info
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation

## 🎯 Usage Guide

### 1. Upload & Analyze Images
1. Select an image file
2. Choose a location
3. Click "Upload & Analyze"
4. View people count and crowd level

### 2. Predict Crowd Levels
1. Select a location
2. Choose a time
3. Click "Get Prediction"
4. View prediction and recommendations

### 3. Analyze Best Times
1. Select a location
2. Click "Analyze Times"
3. View best and worst times to visit

### 4. View History & Statistics
- Automatic updates after each upload
- Visual charts and statistics
- Historical crowd patterns

## 🔧 Configuration

### Detection Methods
- **YOLOv8**: Real AI detection (when available)
- **Mock**: Simulated detection for testing

### Database
- **In-memory**: Default for development
- **MongoDB**: Optional for production

### Locations
- Canteen
- Library
- Gym
- Auditorium
- Cafeteria

## 📊 Crowd Levels

- **Low**: 0-5 people (Green)
- **Medium**: 6-15 people (Yellow)
- **High**: 16+ people (Red)

## 🐛 Troubleshooting

### Common Issues

1. **YOLOv8 Installation Issues**
   ```bash
   pip install ultralytics torch torchvision
   ```

2. **Image Upload Errors**
   - Check file format (JPG, PNG supported)
   - Ensure file size is reasonable (<10MB)

3. **Prediction Not Working**
   - Upload some images first to build data
   - Check location and time format

4. **Server Not Starting**
   - Check Python version (3.8+)
   - Verify all dependencies installed

### Python 3.13 Compatibility
If using Python 3.13, use the compatible versions:
```bash
pip install torch==2.1.0 torchvision==0.16.0 ultralytics==8.0.196
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Ultralytics** for YOLOv8
- **FastAPI** for the excellent web framework
- **Tailwind CSS** for beautiful UI components

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the API documentation at `/docs`

---

**Built with ❤️ for smart campus management**
