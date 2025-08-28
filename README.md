# 🚀 Enhanced AWS Rekognition Project

A comprehensive AI-powered image and video analysis system built with AWS Rekognition, featuring real-time detection, batch processing, and a beautiful web dashboard.

## ✨ Features

### 🖼️ **Image Analysis**
- **Label Detection**: Identify objects, scenes, and activities in images
- **Advanced Analysis**: Face detection, text recognition, celebrity identification
- **Cross-region S3 Support**: Works with S3 buckets in any AWS region
- **High Confidence Detection**: Configurable confidence thresholds

### 🎬 **Video Analysis**
- **Video Label Detection**: Analyze video content frame by frame
- **Batch Video Processing**: Handle multiple video files efficiently
- **S3 Integration**: Seamless upload and analysis workflow

### 🎥 **Real-time Detection**
- **Live Webcam Analysis**: Real-time object detection using your camera
- **Configurable Intervals**: Adjust detection frequency as needed
- **Visual Overlays**: Real-time bounding boxes and label annotations
- **Performance Optimized**: Efficient processing for smooth operation

### 📦 **Batch Processing**
- **Multiple Image Analysis**: Process hundreds of images simultaneously
- **Progress Tracking**: Monitor batch operations in real-time
- **Error Handling**: Robust error handling for large-scale operations
- **Result Export**: Save all results to JSON files

### 🌐 **Web Dashboard**
- **Modern UI**: Beautiful, responsive interface built with Tailwind CSS
- **Real-time Monitoring**: Live status updates and detection counts
- **Interactive Controls**: Start/stop detection, configure parameters
- **Result Visualization**: Beautiful display of analysis results
- **Batch Management**: Easy selection and processing of multiple images

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- AWS Account with Rekognition access
- S3 bucket for image storage
- Webcam (for real-time detection)

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd rekognition-project
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install boto3 matplotlib pillow opencv-python numpy flask aiohttp
```

### 3. Configure AWS Credentials
```bash
aws configure
```

Set your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (recommended: us-east-1)
- Default output format (json)

## 🚀 Quick Start

### Basic Image Analysis
```python
from enhanced_rekognition import EnhancedRekognition

# Initialize
rekognition = EnhancedRekognition(region_name='us-east-1')

# Analyze image from S3
results = rekognition.detect_labels_from_s3(
    bucket_name='your-bucket',
    image_key='image.jpg',
    max_labels=10
)

print(f"Detected {results['total_labels']} labels!")
```

### Real-time Detection
```python
# Start real-time detection
rekognition.start_realtime_detection(camera_index=0, detection_interval=1.0)

# Stop when done
rekognition.stop_realtime_detection()
```

### Web Dashboard
```bash
python web_dashboard.py
```

Open your browser to: `http://localhost:5000`

## 📁 Project Structure

```
rekognition-project/
├── enhanced_rekognition.py      # Main enhanced Rekognition class
├── web_dashboard.py             # Flask web dashboard
├── demo_scripts.py              # Feature demonstration scripts
├── rekognition_labels.py        # Original basic implementation
├── rekognition_labels_local.py  # Local image processing version
├── templates/                   # Web dashboard templates
│   └── dashboard.html          # Main dashboard interface
├── requirements.txt             # Python dependencies
└── README.md                   # This file
```

## 🎯 Usage Examples

### 1. **Basic Image Analysis**
```python
from enhanced_rekognition import EnhancedRekognition

rekognition = EnhancedRekognition()
results = rekognition.detect_labels_from_s3('my-bucket', 'image.jpg')
```

### 2. **Advanced Analysis**
```python
# Get comprehensive analysis including faces, text, celebrities
advanced_results = rekognition.analyze_image_advanced(image_data)
```

### 3. **Batch Processing**
```python
image_list = [
    ('bucket1', 'image1.jpg'),
    ('bucket2', 'image2.jpg'),
    ('bucket3', 'image3.jpg')
]

batch_results = rekognition.batch_process_images(image_list)
```

### 4. **Video Analysis**
```python
video_results = rekognition.detect_video_labels(
    video_path='video.mp4',
    bucket_name='my-bucket',
    video_key='analysis_video.mp4'
)
```

### 5. **Real-time Detection**
```python
# Start detection
rekognition.start_realtime_detection(camera_index=0, detection_interval=2.0)

# Check status
status = rekognition.get_detection_summary()
print(f"Active: {status['is_processing']}, Detections: {status['total_detections']}")

# Stop detection
rekognition.stop_realtime_detection()
```

## 🌐 Web Dashboard Features

### **Real-time Monitoring**
- Live system status updates
- Detection count tracking
- Last update timestamps

### **Image Analysis**
- Dropdown selection of S3 images
- Basic and advanced analysis options
- Beautiful result visualization

### **Batch Processing**
- Select multiple images
- Batch operation controls
- Progress tracking and results

### **Real-time Detection Control**
- Start/stop detection
- Camera index configuration
- Detection interval adjustment

## 🔧 Configuration

### AWS Regions
- **Rekognition**: `us-east-1` (recommended for best service availability)
- **S3**: Any region (automatically handled)

### Performance Tuning
```python
# Adjust detection intervals
rekognition.start_realtime_detection(detection_interval=0.5)  # Faster detection

# Increase batch processing speed
results = rekognition.batch_process_images(image_list, max_labels=5)  # Fewer labels = faster
```

### Error Handling
```python
try:
    results = rekognition.detect_labels_from_s3(bucket, image)
    if results['success']:
        print(f"Labels: {results['total_labels']}")
    else:
        print(f"Error: {results['error']}")
except Exception as e:
    print(f"Exception: {str(e)}")
```

## 📊 Demo Scripts

Run the interactive demo to explore all features:

```bash
python demo_scripts.py
```

Available demos:
1. **Basic Image Analysis** - Test core functionality
2. **Advanced Analysis** - Face, text, celebrity detection
3. **Batch Processing** - Multiple image analysis
4. **Real-time Detection** - Webcam integration
5. **Video Analysis** - Video content analysis
6. **Save Results** - Export to JSON files

## 🚨 Troubleshooting

### Common Issues

#### 1. **AWS Credentials Error**
```bash
# Ensure credentials are configured
aws configure list
aws sts get-caller-identity
```

#### 2. **Cross-region Access Issues**
- Use the `enhanced_rekognition.py` class (handles cross-region automatically)
- Ensure S3 bucket permissions allow cross-region access

#### 3. **Camera Access Issues**
- Check camera permissions
- Try different camera indices (0, 1, 2...)
- Ensure no other applications are using the camera

#### 4. **Performance Issues**
- Reduce detection intervals for real-time detection
- Lower max_labels for faster processing
- Use batch processing for multiple images

### Debug Mode
```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Check system status
status = rekognition.get_detection_summary()
print(json.dumps(status, indent=2))
```

## 🔒 Security Considerations

- **AWS IAM**: Use least-privilege access for Rekognition and S3
- **API Keys**: Never commit AWS credentials to version control
- **S3 Permissions**: Restrict bucket access to necessary operations only
- **Network Security**: Use VPC endpoints for production deployments

## 📈 Performance Optimization

### **Real-time Detection**
- Lower detection intervals for faster response
- Reduce max_labels for quicker processing
- Use appropriate camera resolution

### **Batch Processing**
- Process images in parallel when possible
- Implement rate limiting for AWS API calls
- Use appropriate S3 transfer acceleration

### **Memory Management**
- Process large images in chunks
- Implement cleanup for video analysis jobs
- Monitor memory usage during batch operations

## 🚀 Deployment

### Local Development
```bash
python web_dashboard.py
```

### Production Deployment
```bash
# Use production WSGI server
gunicorn -w 4 -b 0.0.0.0:5000 web_dashboard:app

# Or use Docker
docker build -t rekognition-dashboard .
docker run -p 5000:5000 rekognition-dashboard
```

### Environment Variables
```bash
export AWS_DEFAULT_REGION=us-east-1
export FLASK_ENV=production
export FLASK_DEBUG=0
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **AWS Rekognition** for powerful AI vision capabilities
- **OpenCV** for real-time computer vision features
- **Flask** for the web framework
- **Tailwind CSS** for beautiful UI components

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review AWS Rekognition documentation
3. Open an issue in the repository
4. Contact the development team

---

**🚀 Ready to revolutionize your image and video analysis? Start with the demo scripts and explore the power of AWS Rekognition!**
