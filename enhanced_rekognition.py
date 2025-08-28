#!/usr/bin/env python3
"""
Enhanced Rekognition Class

This module extends the basic Rekognition functionality to include:
- Video label detection
- Real-time object detection with webcam
- Advanced image analysis
- Batch processing capabilities

Author: AI Assistant
Created: 2024
"""

import boto3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image
from io import BytesIO
import cv2
import numpy as np
import json
import time
import threading
from typing import Dict, List, Optional, Any, Tuple
from botocore.exceptions import ClientError, NoCredentialsError
import asyncio
import aiohttp


class EnhancedRekognition:
    """
    Enhanced AWS Rekognition class with video and real-time capabilities.
    
    Features:
    - Image label detection
    - Video analysis
    - Real-time webcam detection
    - Advanced image processing
    - Batch processing
    """
    
    def __init__(self, region_name: str = 'us-east-1'):
        """
        Initialize the Enhanced Rekognition class.
        
        Args:
            region_name (str): AWS region name (default: us-east-1)
        """
        try:
            self.rekognition_client = boto3.client('rekognition', region_name=region_name)
            self.rekognition_video_client = boto3.client('rekognition-video', region_name=region_name)
            self.s3_client = boto3.client('s3')
            self.region_name = region_name
            self.is_processing = False
            self.current_frame = None
            self.detection_results = []
            
        except NoCredentialsError:
            raise Exception("AWS credentials not found. Please configure your AWS credentials.")
        except Exception as e:
            raise Exception(f"Failed to initialize Rekognition client: {str(e)}")
    
    def detect_labels_from_s3(self, bucket_name: str, image_key: str, 
                             max_labels: int = 10, min_confidence: float = 80.0) -> Dict[str, Any]:
        """
        Detect labels in an image stored in S3.
        
        Args:
            bucket_name (str): S3 bucket name
            image_key (str): S3 object key for the image
            max_labels (int): Maximum number of labels to return
            min_confidence (float): Minimum confidence threshold
        
        Returns:
            Dict[str, Any]: Dictionary containing detected labels and metadata
        """
        try:
            # Download image from S3
            s3 = boto3.resource('s3', region_name='eu-north-1')
            obj = s3.Object(bucket_name, image_key)
            img_data = obj.get()['Body'].read()
            
            # Use bytes method for cross-region compatibility
            response = self.rekognition_client.detect_labels(
                Image={'Bytes': img_data},
                MaxLabels=max_labels,
                MinConfidence=min_confidence
            )
            
            return {
                'success': True,
                'labels': response.get('Labels', []),
                'label_model_version': response.get('LabelModelVersion'),
                'image_properties': response.get('ImageProperties', {}),
                'total_labels': len(response.get('Labels', [])),
                'image_data': img_data
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            return {
                'success': False,
                'error': f"AWS Error ({error_code}): {error_message}"
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}"
            }
    
    def detect_video_labels(self, video_path: str, bucket_name: str, 
                           video_key: str, max_labels: int = 10) -> Dict[str, Any]:
        """
        Detect labels in a video using AWS Rekognition Video.
        
        Args:
            video_path (str): Local path to video file
            bucket_name (str): S3 bucket name
            video_key (str): S3 object key for the video
            max_labels (int): Maximum number of labels to return
        
        Returns:
            Dict[str, Any]: Dictionary containing video analysis results
        """
        try:
            # Upload video to S3 if not already there
            self.s3_client.upload_file(video_path, bucket_name, video_key)
            
            # Start video analysis
            response = self.rekognition_video_client.start_label_detection(
                Video={
                    'S3Object': {
                        'Bucket': bucket_name,
                        'Name': video_key
                    }
                },
                MaxLabels=max_labels
            )
            
            job_id = response['JobId']
            
            # Wait for completion
            while True:
                response = self.rekognition_video_client.get_label_detection(JobId=job_id)
                status = response['JobStatus']
                
                if status in ['SUCCEEDED', 'FAILED']:
                    break
                
                time.sleep(5)
            
            if status == 'SUCCEEDED':
                return {
                    'success': True,
                    'job_id': job_id,
                    'labels': response.get('Labels', []),
                    'video_metadata': response.get('VideoMetadata', {}),
                    'total_frames': response.get('VideoMetadata', {}).get('FrameCount', 0)
                }
            else:
                return {
                    'success': False,
                    'error': f"Video analysis failed with status: {status}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f"Video analysis error: {str(e)}"
            }
    
    def start_realtime_detection(self, camera_index: int = 0, 
                                detection_interval: float = 1.0) -> None:
        """
        Start real-time object detection using webcam.
        
        Args:
            camera_index (int): Camera device index (default: 0)
            detection_interval (float): Detection interval in seconds
        """
        self.is_processing = True
        self.camera_index = camera_index
        self.detection_interval = detection_interval
        
        # Start detection in separate thread
        detection_thread = threading.Thread(target=self._realtime_detection_loop)
        detection_thread.daemon = True
        detection_thread.start()
    
    def stop_realtime_detection(self) -> None:
        """Stop real-time detection."""
        self.is_processing = False
    
    def _realtime_detection_loop(self) -> None:
        """Internal method for real-time detection loop."""
        cap = cv2.VideoCapture(self.camera_index)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        last_detection_time = 0
        
        while self.is_processing:
            ret, frame = cap.read()
            if not ret:
                break
            
            self.current_frame = frame.copy()
            current_time = time.time()
            
            # Perform detection at specified intervals
            if current_time - last_detection_time >= self.detection_interval:
                try:
                    # Convert frame to bytes
                    _, buffer = cv2.imencode('.jpg', frame)
                    frame_bytes = buffer.tobytes()
                    
                    # Detect labels
                    response = self.rekognition_client.detect_labels(
                        Image={'Bytes': frame_bytes},
                        MaxLabels=5,
                        MinConfidence=70.0
                    )
                    
                    # Store results
                    self.detection_results = response.get('Labels', [])
                    last_detection_time = current_time
                    
                except Exception as e:
                    print(f"Detection error: {str(e)}")
            
            # Display frame with current detections
            self._display_frame_with_detections(frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def _display_frame_with_detections(self, frame: np.ndarray) -> None:
        """Display frame with detection overlays."""
        display_frame = frame.copy()
        
        # Draw detection results
        for label in self.detection_results:
            for instance in label.get('Instances', []):
                bbox = instance.get('BoundingBox', {})
                if bbox:
                    left = int(bbox.get('Left', 0) * frame.shape[1])
                    top = int(bbox.get('Top', 0) * frame.shape[0])
                    width = int(bbox.get('Width', 0) * frame.shape[1])
                    height = int(bbox.get('Height', 0) * frame.shape[0])
                    
                    # Draw bounding box
                    cv2.rectangle(display_frame, (left, top), (left + width, top + height), 
                                (0, 255, 0), 2)
                    
                    # Draw label
                    label_text = f"{label['Name']} ({label['Confidence']:.1f}%)"
                    cv2.putText(display_frame, label_text, (left, top - 10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Show frame
        cv2.imshow('Real-time Object Detection', display_frame)
    
    def analyze_image_advanced(self, image_data: bytes) -> Dict[str, Any]:
        """
        Perform advanced image analysis including multiple Rekognition features.
        
        Args:
            image_data (bytes): Image data in bytes
        
        Returns:
            Dict[str, Any]: Comprehensive analysis results
        """
        try:
            results = {}
            
            # Detect labels
            label_response = self.rekognition_client.detect_labels(
                Image={'Bytes': image_data},
                MaxLabels=20,
                MinConfidence=50.0
            )
            results['labels'] = label_response.get('Labels', [])
            
            # Detect faces
            face_response = self.rekognition_client.detect_faces(
                Image={'Bytes': image_data},
                Attributes=['ALL']
            )
            results['faces'] = face_response.get('FaceDetails', [])
            
            # Detect text
            text_response = self.rekognition_client.detect_text(
                Image={'Bytes': image_data}
            )
            results['text'] = text_response.get('TextDetections', [])
            
            # Detect celebrities
            celebrity_response = self.rekognition_client.recognize_celebrities(
                Image={'Bytes': image_data}
            )
            results['celebrities'] = celebrity_response.get('CelebrityFaces', [])
            
            return {
                'success': True,
                'results': results,
                'total_analyses': len(results)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Advanced analysis error: {str(e)}"
            }
    
    def batch_process_images(self, image_list: List[Tuple[str, str]], 
                           max_labels: int = 10) -> List[Dict[str, Any]]:
        """
        Process multiple images in batch.
        
        Args:
            image_list (List[Tuple[str, str]]): List of (bucket, key) tuples
            max_labels (int): Maximum labels per image
        
        Returns:
            List[Dict[str, Any]]: List of results for each image
        """
        results = []
        
        for bucket, key in image_list:
            try:
                result = self.detect_labels_from_s3(bucket, key, max_labels)
                result['image_key'] = key
                result['bucket'] = bucket
                results.append(result)
                
                # Add delay to avoid rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'image_key': key,
                    'bucket': bucket
                })
        
        return results
    
    def save_results_to_json(self, results: Dict[str, Any], output_file: str) -> bool:
        """Save analysis results to JSON file."""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving results to {output_file}: {str(e)}")
            return False
    
    def get_detection_summary(self) -> Dict[str, Any]:
        """Get summary of current detection results."""
        return {
            'is_processing': self.is_processing,
            'total_detections': len(self.detection_results),
            'current_labels': [label['Name'] for label in self.detection_results],
            'last_update': time.time()
        }


def main():
    """Example usage of the Enhanced Rekognition class."""
    try:
        # Initialize enhanced Rekognition
        rekognition = EnhancedRekognition(region_name='us-east-1')
        
        print("Enhanced Rekognition initialized successfully!")
        print("Available features:")
        print("1. Image label detection")
        print("2. Video analysis")
        print("3. Real-time detection")
        print("4. Advanced image analysis")
        print("5. Batch processing")
        
        # Example: Test with your S3 image
        bucket = 'sabelo-aws-rekognition-label-images'
        image_key = 'pexels-googledeepmind-17483848.jpg'
        
        print(f"\nTesting with image: {image_key}")
        results = rekognition.detect_labels_from_s3(bucket, image_key)
        
        if results['success']:
            print(f"Successfully detected {results['total_labels']} labels!")
            
            # Test advanced analysis
            print("\nPerforming advanced analysis...")
            advanced_results = rekognition.analyze_image_advanced(results['image_data'])
            
            if advanced_results['success']:
                print(f"Advanced analysis completed: {advanced_results['total_analyses']} features analyzed")
            else:
                print(f"Advanced analysis failed: {advanced_results['error']}")
        else:
            print(f"Detection failed: {results['error']}")
        
    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
