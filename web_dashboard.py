#!/usr/bin/env python3
"""
Web Dashboard for Enhanced Rekognition

A Flask-based web interface for:
- Monitoring Rekognition results
- Controlling real-time detection
- Viewing analysis history
- Managing batch operations

Author: AI Assistant
Created: 2024
"""

from flask import Flask, render_template, request, jsonify, Response
import json
import time
import threading
from enhanced_rekognition import EnhancedRekognition
import cv2
import base64
from io import BytesIO
import os

app = Flask(__name__)

# Global Rekognition instance
rekognition = None
detection_thread = None

def initialize_rekognition():
    """Initialize the Rekognition client."""
    global rekognition
    try:
        rekognition = EnhancedRekognition(region_name='us-east-1')
        return True
    except Exception as e:
        print(f"Failed to initialize Rekognition: {str(e)}")
        return False

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get current system status."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    status = rekognition.get_detection_summary()
    return jsonify(status)

@app.route('/api/analyze_image', methods=['POST'])
def analyze_image():
    """Analyze an image from S3."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    data = request.get_json()
    bucket = data.get('bucket')
    image_key = data.get('image_key')
    
    if not bucket or not image_key:
        return jsonify({'error': 'Missing bucket or image_key'})
    
    try:
        results = rekognition.detect_labels_from_s3(bucket, image_key)
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/advanced_analysis', methods=['POST'])
def advanced_analysis():
    """Perform advanced image analysis."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    data = request.get_json()
    bucket = data.get('bucket')
    image_key = data.get('image_key')
    
    if not bucket or not image_key:
        return jsonify({'error': 'Missing bucket or image_key'})
    
    try:
        # First get the image data
        basic_results = rekognition.detect_labels_from_s3(bucket, image_key)
        if not basic_results['success']:
            return jsonify(basic_results)
        
        # Perform advanced analysis
        advanced_results = rekognition.analyze_image_advanced(basic_results['image_data'])
        return jsonify(advanced_results)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/start_realtime', methods=['POST'])
def start_realtime():
    """Start real-time detection."""
    global detection_thread
    
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    data = request.get_json()
    camera_index = data.get('camera_index', 0)
    detection_interval = data.get('detection_interval', 1.0)
    
    try:
        rekognition.start_realtime_detection(camera_index, detection_interval)
        return jsonify({'success': True, 'message': 'Real-time detection started'})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/stop_realtime', methods=['POST'])
def stop_realtime():
    """Stop real-time detection."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    try:
        rekognition.stop_realtime_detection()
        return jsonify({'success': True, 'message': 'Real-time detection stopped'})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/batch_process', methods=['POST'])
def batch_process():
    """Process multiple images in batch."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    data = request.get_json()
    image_list = data.get('image_list', [])
    max_labels = data.get('max_labels', 10)
    
    if not image_list:
        return jsonify({'error': 'No images provided'})
    
    try:
        results = rekognition.batch_process_images(image_list, max_labels)
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/video_analysis', methods=['POST'])
def video_analysis():
    """Analyze video for labels."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    data = request.get_json()
    video_path = data.get('video_path')
    bucket = data.get('bucket')
    video_key = data.get('video_key')
    max_labels = data.get('max_labels', 10)
    
    if not all([video_path, bucket, video_key]):
        return jsonify({'error': 'Missing video parameters'})
    
    try:
        results = rekognition.detect_video_labels(video_path, bucket, video_key, max_labels)
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/save_results', methods=['POST'])
def save_results():
    """Save analysis results to file."""
    if rekognition is None:
        return jsonify({'error': 'Rekognition not initialized'})
    
    data = request.get_json()
    results = data.get('results')
    filename = data.get('filename', f'rekognition_results_{int(time.time())}.json')
    
    if not results:
        return jsonify({'error': 'No results to save'})
    
    try:
        success = rekognition.save_results_to_json(results, filename)
        if success:
            return jsonify({'success': True, 'filename': filename})
        else:
            return jsonify({'error': 'Failed to save results'})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/available_images')
def get_available_images():
    """Get list of available images in S3 bucket."""
    bucket = 'sabelo-aws-rekognition-label-images'
    
    try:
        import boto3
        s3 = boto3.resource('s3', region_name='eu-north-1')
        bucket_obj = s3.Bucket(bucket)
        
        images = []
        for obj in bucket_obj.objects.all():
            if obj.key.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                images.append({
                    'key': obj.key,
                    'size': obj.size,
                    'last_modified': obj.last_modified.isoformat()
                })
        
        return jsonify({'success': True, 'images': images})
    except Exception as e:
        return jsonify({'error': str(e)})

def create_templates_directory():
    """Create templates directory if it doesn't exist."""
    os.makedirs('templates', exist_ok=True)

def create_dashboard_template():
    """Create the HTML dashboard template."""
    template_content = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Enhanced Rekognition Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body class="bg-gray-100">
    <div class="min-h-screen">
        <!-- Header -->
        <header class="bg-blue-600 text-white shadow-lg">
            <div class="container mx-auto px-6 py-4">
                <h1 class="text-3xl font-bold">🚀 Enhanced Rekognition Dashboard</h1>
                <p class="text-blue-100">AI-Powered Image & Video Analysis</p>
            </div>
        </header>

        <!-- Main Content -->
        <main class="container mx-auto px-6 py-8">
            <!-- Status Cards -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div class="bg-white rounded-lg shadow-md p-6">
                    <h3 class="text-lg font-semibold text-gray-700 mb-2">System Status</h3>
                    <div id="status-indicator" class="text-2xl">🟡 Initializing...</div>
                    <p class="text-sm text-gray-500 mt-2">Real-time detection status</p>
                </div>
                
                <div class="bg-white rounded-lg shadow-md p-6">
                    <h3 class="text-lg font-semibold text-gray-700 mb-2">Detections</h3>
                    <div id="detection-count" class="text-2xl font-bold text-blue-600">0</div>
                    <p class="text-sm text-gray-500 mt-2">Current detections</p>
                </div>
                
                <div class="bg-white rounded-lg shadow-md p-6">
                    <h3 class="text-lg font-semibold text-gray-700 mb-2">Last Update</h3>
                    <div id="last-update" class="text-sm text-gray-600">Never</div>
                    <p class="text-sm text-gray-500 mt-2">System activity</p>
                </div>
            </div>

            <!-- Control Panel -->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                <!-- Real-time Detection -->
                <div class="bg-white rounded-lg shadow-md p-6">
                    <h3 class="text-xl font-semibold text-gray-700 mb-4">🎥 Real-time Detection</h3>
                    
                    <div class="space-y-4">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Camera Index</label>
                            <input type="number" id="camera-index" value="0" min="0" max="10" 
                                   class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Detection Interval (seconds)</label>
                            <input type="number" id="detection-interval" value="1.0" min="0.1" max="10.0" step="0.1"
                                   class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                        </div>
                        
                        <div class="flex space-x-4">
                            <button id="start-realtime" 
                                    class="bg-green-600 text-white px-6 py-2 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500">
                                ▶️ Start Detection
                            </button>
                            <button id="stop-realtime" 
                                    class="bg-red-600 text-white px-6 py-2 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500">
                                ⏹️ Stop Detection
                            </button>
                        </div>
                    </div>
                </div>

                <!-- Image Analysis -->
                <div class="bg-white rounded-lg shadow-md p-6">
                    <h3 class="text-xl font-semibold text-gray-700 mb-4">🖼️ Image Analysis</h3>
                    
                    <div class="space-y-4">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Select Image</label>
                            <select id="image-selector" class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                                <option value="">Loading images...</option>
                            </select>
                        </div>
                        
                        <div class="flex space-x-4">
                            <button id="analyze-image" 
                                    class="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500">
                                🔍 Basic Analysis
                            </button>
                            <button id="advanced-analysis" 
                                    class="bg-purple-600 text-white px-6 py-2 rounded-md hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-purple-500">
                                🚀 Advanced Analysis
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Results Display -->
            <div class="bg-white rounded-lg shadow-md p-6">
                <h3 class="text-xl font-semibold text-gray-700 mb-4">📊 Analysis Results</h3>
                
                <div id="results-container" class="space-y-4">
                    <div class="text-gray-500 text-center py-8">
                        Select an image and run analysis to see results here
                    </div>
                </div>
            </div>

            <!-- Batch Processing -->
            <div class="bg-white rounded-lg shadow-md p-6 mt-8">
                <h3 class="text-xl font-semibold text-gray-700 mb-4">📦 Batch Processing</h3>
                
                <div class="space-y-4">
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Selected Images</label>
                        <div id="batch-images" class="border border-gray-300 rounded-md p-4 min-h-[100px]">
                            <p class="text-gray-500 text-center">No images selected for batch processing</p>
                        </div>
                    </div>
                    
                    <div class="flex space-x-4">
                        <button id="select-all-images" 
                                class="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500">
                            📋 Select All
                        </button>
                        <button id="clear-selection" 
                                class="bg-gray-400 text-white px-4 py-2 rounded-md hover:bg-gray-500 focus:outline-none focus:ring-2 focus:ring-gray-500">
                            🗑️ Clear
                        </button>
                        <button id="run-batch" 
                                class="bg-green-600 text-white px-6 py-2 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500">
                            🚀 Run Batch
                        </button>
                    </div>
                </div>
            </div>
        </main>
    </div>

    <script>
        // Global variables
        let availableImages = [];
        let selectedImages = [];
        let statusInterval;

        // Initialize dashboard
        document.addEventListener('DOMContentLoaded', function() {
            initializeDashboard();
            startStatusUpdates();
        });

        async function initializeDashboard() {
            await loadAvailableImages();
            setupEventListeners();
        }

        async function loadAvailableImages() {
            try {
                const response = await fetch('/api/available_images');
                const data = await response.json();
                
                if (data.success) {
                    availableImages = data.images;
                    updateImageSelector();
                    updateBatchImages();
                }
            } catch (error) {
                console.error('Failed to load images:', error);
            }
        }

        function updateImageSelector() {
            const selector = document.getElementById('image-selector');
            selector.innerHTML = '<option value="">Select an image...</option>';
            
            availableImages.forEach(image => {
                const option = document.createElement('option');
                option.value = image.key;
                option.textContent = `${image.key} (${formatFileSize(image.size)})`;
                selector.appendChild(option);
            });
        }

        function updateBatchImages() {
            const container = document.getElementById('batch-images');
            
            if (selectedImages.length === 0) {
                container.innerHTML = '<p class="text-gray-500 text-center">No images selected for batch processing</p>';
                return;
            }
            
            container.innerHTML = selectedImages.map(image => 
                `<div class="flex items-center justify-between p-2 bg-gray-50 rounded mb-2">
                    <span class="text-sm">${image}</span>
                    <button onclick="removeFromBatch('${image}')" class="text-red-600 hover:text-red-800">×</button>
                </div>`
            ).join('');
        }

        function setupEventListeners() {
            // Real-time detection controls
            document.getElementById('start-realtime').addEventListener('click', startRealtimeDetection);
            document.getElementById('stop-realtime').addEventListener('click', stopRealtimeDetection);
            
            // Image analysis
            document.getElementById('analyze-image').addEventListener('click', analyzeImage);
            document.getElementById('advanced-analysis').addEventListener('click', advancedAnalysis);
            
            // Batch processing
            document.getElementById('select-all-images').addEventListener('click', selectAllImages);
            document.getElementById('clear-selection').addEventListener('click', clearSelection);
            document.getElementById('run-batch').addEventListener('click', runBatchProcessing);
            
            // Image selector change
            document.getElementById('image-selector').addEventListener('change', function() {
                const selected = this.value;
                if (selected && !selectedImages.includes(selected)) {
                    selectedImages.push(selected);
                    updateBatchImages();
                }
            });
        }

        async function startRealtimeDetection() {
            const cameraIndex = parseInt(document.getElementById('camera-index').value);
            const detectionInterval = parseFloat(document.getElementById('detection-interval').value);
            
            try {
                const response = await fetch('/api/start_realtime', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ camera_index: cameraIndex, detection_interval: detectionInterval })
                });
                
                const data = await response.json();
                if (data.success) {
                    showNotification('Real-time detection started!', 'success');
                } else {
                    showNotification(data.error, 'error');
                }
            } catch (error) {
                showNotification('Failed to start detection', 'error');
            }
        }

        async function stopRealtimeDetection() {
            try {
                const response = await fetch('/api/stop_realtime', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                });
                
                const data = await response.json();
                if (data.success) {
                    showNotification('Real-time detection stopped!', 'success');
                } else {
                    showNotification(data.error, 'error');
                }
            } catch (error) {
                showNotification('Failed to stop detection', 'error');
            }
        }

        async function analyzeImage() {
            const imageKey = document.getElementById('image-selector').value;
            if (!imageKey) {
                showNotification('Please select an image first', 'warning');
                return;
            }
            
            try {
                const response = await fetch('/api/analyze_image', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        bucket: 'sabelo-aws-rekognition-label-images', 
                        image_key: imageKey 
                    })
                });
                
                const data = await response.json();
                displayResults(data, 'Basic Analysis Results');
            } catch (error) {
                showNotification('Analysis failed', 'error');
            }
        }

        async function advancedAnalysis() {
            const imageKey = document.getElementById('image-selector').value;
            if (!imageKey) {
                showNotification('Please select an image first', 'warning');
                return;
            }
            
            try {
                const response = await fetch('/api/advanced_analysis', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        bucket: 'sabelo-aws-rekognition-label-images', 
                        image_key: imageKey 
                    })
                });
                
                const data = await response.json();
                displayResults(data, 'Advanced Analysis Results');
            } catch (error) {
                showNotification('Advanced analysis failed', 'error');
            }
        }

        function displayResults(data, title) {
            const container = document.getElementById('results-container');
            
            if (!data.success) {
                container.innerHTML = `<div class="text-red-600 p-4 bg-red-50 rounded">Error: ${data.error}</div>`;
                return;
            }
            
            let html = `<h4 class="text-lg font-semibold text-gray-700 mb-4">${title}</h4>`;
            
            if (data.labels) {
                html += '<div class="mb-6"><h5 class="font-medium text-gray-600 mb-2">Detected Labels:</h5>';
                html += '<div class="grid grid-cols-1 md:grid-cols-2 gap-4">';
                
                data.labels.forEach(label => {
                    html += `<div class="p-3 bg-blue-50 rounded border-l-4 border-blue-400">
                        <div class="font-medium">${label.Name}</div>
                        <div class="text-sm text-gray-600">Confidence: ${label.Confidence.toFixed(2)}%</div>
                    </div>`;
                });
                
                html += '</div></div>';
            }
            
            if (data.results) {
                html += '<div class="space-y-4">';
                
                Object.entries(data.results).forEach(([key, value]) => {
                    if (Array.isArray(value) && value.length > 0) {
                        html += `<div><h5 class="font-medium text-gray-600 mb-2">${key.charAt(0).toUpperCase() + key.slice(1)}:</h5>`;
                        html += '<div class="grid grid-cols-1 md:grid-cols-2 gap-4">';
                        
                        value.slice(0, 5).forEach(item => {
                            if (item.Name) {
                                html += `<div class="p-3 bg-gray-50 rounded">
                                    <div class="font-medium">${item.Name}</div>
                                    ${item.Confidence ? `<div class="text-sm text-gray-600">Confidence: ${item.Confidence.toFixed(2)}%</div>` : ''}
                                </div>`;
                            }
                        });
                        
                        html += '</div></div>';
                    }
                });
                
                html += '</div>';
            }
            
            container.innerHTML = html;
        }

        function selectAllImages() {
            selectedImages = availableImages.map(img => img.key);
            updateBatchImages();
        }

        function clearSelection() {
            selectedImages = [];
            updateBatchImages();
        }

        function removeFromBatch(imageKey) {
            selectedImages = selectedImages.filter(img => img !== imageKey);
            updateBatchImages();
        }

        async function runBatchProcessing() {
            if (selectedImages.length === 0) {
                showNotification('Please select images for batch processing', 'warning');
                return;
            }
            
            try {
                const imageList = selectedImages.map(img => ['sabelo-aws-rekognition-label-images', img]);
                
                const response = await fetch('/api/batch_process', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        image_list: imageList, 
                        max_labels: 10 
                    })
                });
                
                const data = await response.json();
                if (data.success) {
                    displayBatchResults(data.results);
                } else {
                    showNotification(data.error, 'error');
                }
            } catch (error) {
                showNotification('Batch processing failed', 'error');
            }
        }

        function displayBatchResults(results) {
            const container = document.getElementById('results-container');
            
            let html = '<h4 class="text-lg font-semibold text-gray-700 mb-4">Batch Processing Results</h4>';
            html += '<div class="space-y-4">';
            
            results.forEach((result, index) => {
                const status = result.success ? '✅' : '❌';
                const statusClass = result.success ? 'text-green-600' : 'text-red-600';
                
                html += `<div class="p-4 border rounded ${result.success ? 'bg-green-50' : 'bg-red-50'}">
                    <div class="flex items-center justify-between mb-2">
                        <span class="font-medium">${result.image_key}</span>
                        <span class="${statusClass}">${status}</span>
                    </div>`;
                
                if (result.success) {
                    html += `<div class="text-sm text-gray-600">Labels detected: ${result.total_labels}</div>`;
                } else {
                    html += `<div class="text-sm text-red-600">Error: ${result.error}</div>`;
                }
                
                html += '</div>';
            });
            
            html += '</div>';
            container.innerHTML = html;
        }

        function startStatusUpdates() {
            statusInterval = setInterval(updateStatus, 2000);
        }

        async function updateStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                if (data.error) {
                    document.getElementById('status-indicator').innerHTML = '❌ Error';
                    document.getElementById('status-indicator').className = 'text-2xl text-red-600';
                    return;
                }
                
                // Update status indicator
                const statusIndicator = document.getElementById('status-indicator');
                if (data.is_processing) {
                    statusIndicator.innerHTML = '🟢 Active';
                    statusIndicator.className = 'text-2xl text-green-600';
                } else {
                    statusIndicator.innerHTML = '🔴 Inactive';
                    statusIndicator.className = 'text-2xl text-red-600';
                }
                
                // Update detection count
                document.getElementById('detection-count').textContent = data.total_detections;
                
                // Update last update time
                if (data.last_update) {
                    const date = new Date(data.last_update * 1000);
                    document.getElementById('last-update').textContent = date.toLocaleTimeString();
                }
                
            } catch (error) {
                console.error('Status update failed:', error);
            }
        }

        function showNotification(message, type = 'info') {
            // Simple notification system
            const notification = document.createElement('div');
            notification.className = `fixed top-4 right-4 p-4 rounded-md shadow-lg z-50 ${
                type === 'success' ? 'bg-green-500 text-white' :
                type === 'error' ? 'bg-red-500 text-white' :
                type === 'warning' ? 'bg-yellow-500 text-white' :
                'bg-blue-500 text-white'
            }`;
            notification.textContent = message;
            
            document.body.appendChild(notification);
            
            setTimeout(() => {
                notification.remove();
            }, 3000);
        }

        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        }
    </script>
</body>
</html>
'''
    
    with open('templates/dashboard.html', 'w') as f:
        f.write(template_content)

if __name__ == '__main__':
    # Create necessary directories and files
    create_templates_directory()
    create_dashboard_template()
    
    # Initialize Rekognition
    if initialize_rekognition():
        print("✅ Enhanced Rekognition initialized successfully!")
        print("🚀 Starting web dashboard...")
        print("📱 Open your browser and go to: http://localhost:5000")
        
        # Start Flask app
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("❌ Failed to initialize Rekognition. Please check your AWS credentials.")
