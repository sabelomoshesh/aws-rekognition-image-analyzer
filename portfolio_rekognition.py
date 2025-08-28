#!/usr/bin/env python3
"""
Portfolio-Ready AWS Rekognition Image Labeler

A professional-grade image analysis system built with AWS Rekognition.
Perfect for showcasing AWS + Python skills in your portfolio.

Features:
- Image label detection with confidence scores
- Advanced analysis (faces, text, celebrities)
- Batch processing capabilities
- Result visualization and export
- Professional error handling

Author: [Your Name]
Portfolio Project: AWS Rekognition Image Analysis
Created: 2024
"""

import boto3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image
from io import BytesIO
import json
import time
from typing import Dict, List, Any
from botocore.exceptions import ClientError, NoCredentialsError


class PortfolioRekognition:
    """
    Professional AWS Rekognition class for portfolio demonstration.
    
    This class showcases:
    - AWS service integration
    - Professional Python development
    - Error handling and logging
    - Data visualization
    - Scalable architecture
    """
    
    def __init__(self, region_name: str = 'us-east-1'):
        """
        Initialize the Portfolio Rekognition class.
        
        Args:
            region_name (str): AWS region name (default: us-east-1)
        """
        try:
            self.rekognition_client = boto3.client('rekognition', region_name=region_name)
            self.region_name = region_name
            self.analysis_history = []
            
            print(f"✅ Portfolio Rekognition initialized successfully!")
            print(f"🌍 AWS Region: {region_name}")
            print(f"🔑 Service: AWS Rekognition")
            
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
            print(f"🔍 Analyzing image: {image_key}")
            print(f"🪣 From bucket: {bucket_name}")
            print(f"⚙️  Max labels: {max_labels}, Min confidence: {min_confidence}%")
            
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
            
            # Store in analysis history
            analysis_result = {
                'timestamp': time.time(),
                'image_key': image_key,
                'bucket': bucket_name,
                'total_labels': len(response.get('Labels', [])),
                'labels': response.get('Labels', [])
            }
            self.analysis_history.append(analysis_result)
            
            result = {
                'success': True,
                'labels': response.get('Labels', []),
                'label_model_version': response.get('LabelModelVersion'),
                'image_properties': response.get('ImageProperties', {}),
                'total_labels': len(response.get('Labels', [])),
                'image_data': img_data,
                'analysis_id': len(self.analysis_history)
            }
            
            print(f"✅ Analysis completed successfully!")
            print(f"🏷️  Labels detected: {result['total_labels']}")
            
            return result
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            error_result = {
                'success': False,
                'error': f"AWS Error ({error_code}): {error_message}"
            }
            print(f"❌ AWS Error: {error_result['error']}")
            return error_result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': f"Unexpected error: {str(e)}"
            }
            print(f"❌ Error: {error_result['error']}")
            return error_result
    
    def analyze_image_advanced(self, image_data: bytes) -> Dict[str, Any]:
        """
        Perform advanced image analysis including multiple Rekognition features.
        
        Args:
            image_data (bytes): Image data in bytes
        
        Returns:
            Dict[str, Any]: Comprehensive analysis results
        """
        try:
            print("🧠 Running advanced analysis...")
            results = {}
            
            # Detect labels
            print("  🔍 Detecting labels...")
            label_response = self.rekognition_client.detect_labels(
                Image={'Bytes': image_data},
                MaxLabels=20,
                MinConfidence=50.0
            )
            results['labels'] = label_response.get('Labels', [])
            
            # Detect faces
            print("  👤 Detecting faces...")
            face_response = self.rekognition_client.detect_faces(
                Image={'Bytes': image_data},
                Attributes=['ALL']
            )
            results['faces'] = face_response.get('FaceDetails', [])
            
            # Detect text
            print("  📝 Detecting text...")
            text_response = self.rekognition_client.detect_text(
                Image={'Bytes': image_data}
            )
            results['text'] = text_response.get('TextDetections', [])
            
            # Detect celebrities
            print("  🌟 Detecting celebrities...")
            celebrity_response = self.rekognition_client.recognize_celebrities(
                Image={'Bytes': image_data}
            )
            results['celebrities'] = celebrity_response.get('CelebrityFaces', [])
            
            advanced_result = {
                'success': True,
                'results': results,
                'total_analyses': len(results),
                'summary': {
                    'labels': len(results['labels']),
                    'faces': len(results['faces']),
                    'text_instances': len(results['text']),
                    'celebrities': len(results['celebrities'])
                }
            }
            
            print(f"✅ Advanced analysis completed!")
            print(f"📊 Summary: {advanced_result['summary']}")
            
            return advanced_result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': f"Advanced analysis error: {str(e)}"
            }
            print(f"❌ Advanced analysis failed: {error_result['error']}")
            return error_result
    
    def batch_process_images(self, image_list: List[tuple], 
                           max_labels: int = 10) -> List[Dict[str, Any]]:
        """
        Process multiple images in batch.
        
        Args:
            image_list (List[tuple]): List of (bucket, key) tuples
            max_labels (int): Maximum labels per image
        
        Returns:
            List[Dict[str, Any]]: List of results for each image
        """
        print(f"📦 Starting batch processing of {len(image_list)} images...")
        results = []
        
        for i, (bucket, key) in enumerate(image_list, 1):
            print(f"\n🔄 Processing image {i}/{len(image_list)}: {key}")
            
            try:
                result = self.detect_labels_from_s3(bucket, key, max_labels)
                result['image_key'] = key
                result['bucket'] = bucket
                result['batch_index'] = i
                results.append(result)
                
                # Add delay to avoid rate limiting
                if i < len(image_list):
                    time.sleep(0.5)
                
            except Exception as e:
                error_result = {
                    'success': False,
                    'error': str(e),
                    'image_key': key,
                    'bucket': bucket,
                    'batch_index': i
                }
                results.append(error_result)
                print(f"❌ Failed to process {key}: {str(e)}")
        
        # Generate batch summary
        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        
        print(f"\n📊 Batch Processing Summary:")
        print(f"   ✅ Successful: {successful}")
        print(f"   ❌ Failed: {failed}")
        print(f"   📈 Success Rate: {(successful/len(results)*100):.1f}%")
        
        return results
    
    def visualize_results(self, results: Dict[str, Any], save_path: str = None) -> None:
        """
        Visualize detection results with bounding boxes.
        
        Args:
            results (Dict[str, Any]): Analysis results
            save_path (str): Optional path to save visualization
        """
        if not results.get('success', False) or not results.get('image_data'):
            print("❌ No image data available for visualization")
            return
        
        try:
            print("🎨 Creating visualization...")
            
            # Load image
            img = Image.open(BytesIO(results['image_data']))
            
            # Create matplotlib figure
            plt.figure(figsize=(12, 8))
            plt.imshow(img)
            ax = plt.gca()
            
            # Draw bounding boxes for detected objects
            labels_with_instances = [label for label in results['labels'] if label.get('Instances')]
            
            if labels_with_instances:
                print(f"📐 Drawing {len(labels_with_instances)} bounding boxes...")
                
                for label in labels_with_instances:
                    for instance in label.get('Instances', []):
                        bbox = instance.get('BoundingBox', {})
                        if bbox:
                            left = bbox.get('Left', 0) * img.width
                            top = bbox.get('Top', 0) * img.height
                            width = bbox.get('Width', 0) * img.width
                            height = bbox.get('Height', 0) * img.height
                            
                            # Draw rectangle
                            rect = patches.Rectangle(
                                (left, top), width, height,
                                linewidth=2, edgecolor='red', facecolor='none'
                            )
                            ax.add_patch(rect)
                            
                            # Add label text
                            label_text = f"{label['Name']} ({label['Confidence']:.1f}%)"
                            plt.text(
                                left, top - 5, label_text,
                                color='red', fontsize=10, weight='bold',
                                bbox=dict(facecolor='white', alpha=0.8, edgecolor='red')
                            )
            
            plt.title(f"AWS Rekognition Analysis Results\n{results.get('total_labels', 0)} labels detected", 
                     fontsize=14, weight='bold')
            plt.axis('off')
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                print(f"💾 Visualization saved to: {save_path}")
            
            plt.show()
            print("✅ Visualization completed!")
            
        except Exception as e:
            print(f"❌ Visualization failed: {str(e)}")
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get summary of all analyses performed."""
        if not self.analysis_history:
            return {'message': 'No analyses performed yet'}
        
        total_images = len(self.analysis_history)
        total_labels = sum(analysis['total_labels'] for analysis in self.analysis_history)
        avg_labels = total_labels / total_images if total_images > 0 else 0
        
        return {
            'total_analyses': total_images,
            'total_labels_detected': total_labels,
            'average_labels_per_image': round(avg_labels, 2),
            'analysis_history': self.analysis_history,
            'last_analysis': self.analysis_history[-1] if self.analysis_history else None
        }
    
    def save_results_to_json(self, results: Dict[str, Any], output_file: str) -> bool:
        """Save analysis results to JSON file."""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            print(f"💾 Results saved to: {output_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving results: {str(e)}")
            return False
    
    def export_portfolio_data(self, output_file: str = 'portfolio_rekognition_data.json') -> bool:
        """Export comprehensive data for portfolio demonstration."""
        try:
            portfolio_data = {
                'project_info': {
                    'name': 'AWS Rekognition Image Labeler',
                    'description': 'Professional-grade image analysis system built with AWS Rekognition',
                    'technologies': ['AWS Rekognition', 'AWS S3', 'Python', 'boto3', 'matplotlib', 'PIL'],
                    'features': [
                        'Image label detection',
                        'Advanced analysis (faces, text, celebrities)',
                        'Batch processing',
                        'Result visualization',
                        'Professional error handling'
                    ],
                    'created_date': time.strftime('%Y-%m-%d'),
                    'author': '[Your Name]'
                },
                'analysis_summary': self.get_analysis_summary(),
                'code_samples': {
                    'class_initialization': 'PortfolioRekognition(region_name="us-east-1")',
                    'basic_analysis': 'detect_labels_from_s3(bucket, image_key)',
                    'advanced_analysis': 'analyze_image_advanced(image_data)',
                    'batch_processing': 'batch_process_images(image_list)'
                },
                'aws_services': {
                    'rekognition': 'Image and video analysis',
                    's3': 'Image storage and retrieval',
                    'iam': 'Secure access management'
                }
            }
            
            return self.save_results_to_json(portfolio_data, output_file)
            
        except Exception as e:
            print(f"❌ Error exporting portfolio data: {str(e)}")
            return False


def main():
    """Main demonstration function for portfolio showcase."""
    print("🚀 Portfolio-Ready AWS Rekognition Demo")
    print("=" * 50)
    print("This demo showcases your AWS + Python skills!")
    print("Perfect for portfolio presentation and technical interviews.")
    print("=" * 50)
    
    try:
        # Initialize the system
        rekognition = PortfolioRekognition(region_name='us-east-1')
        
        # Your S3 configuration
        bucket = 'sabelo-aws-rekognition-label-images'
        test_images = [
            'pexels-googledeepmind-17483848.jpg',
            'pexels-googledeepmind-17485633.jpg',
            'pexels-googledeepmind-18069423.jpg'
        ]
        
        print(f"\n🎯 Demo Configuration:")
        print(f"   🪣 S3 Bucket: {bucket}")
        print(f"   🖼️  Test Images: {len(test_images)}")
        print(f"   🌍 AWS Region: us-east-1")
        
        # Demo 1: Basic Analysis
        print(f"\n🔍 Demo 1: Basic Image Analysis")
        print("-" * 40)
        results = rekognition.detect_labels_from_s3(bucket, test_images[0], max_labels=15)
        
        if results['success']:
            print(f"✅ Success! Detected {results['total_labels']} labels")
            
            # Show top labels
            print("\n🏆 Top 5 Labels:")
            for i, label in enumerate(results['labels'][:5], 1):
                print(f"   {i}. {label['Name']} - {label['Confidence']:.1f}%")
            
            # Demo 2: Advanced Analysis
            print(f"\n🧠 Demo 2: Advanced Analysis")
            print("-" * 40)
            advanced_results = rekognition.analyze_image_advanced(results['image_data'])
            
            if advanced_results['success']:
                print(f"✅ Advanced analysis completed!")
                summary = advanced_results['summary']
                print(f"📊 Results: {summary['labels']} labels, {summary['faces']} faces, "
                      f"{summary['text_instances']} text instances, {summary['celebrities']} celebrities")
            
            # Demo 3: Batch Processing
            print(f"\n📦 Demo 3: Batch Processing")
            print("-" * 40)
            image_list = [(bucket, key) for key in test_images]
            batch_results = rekognition.batch_process_images(image_list, max_labels=10)
            
            # Demo 4: Visualization
            print(f"\n🎨 Demo 4: Result Visualization")
            print("-" * 40)
            rekognition.visualize_results(results)
            
            # Demo 5: Export Portfolio Data
            print(f"\n💾 Demo 5: Portfolio Data Export")
            print("-" * 40)
            rekognition.export_portfolio_data()
            
            # Final Summary
            print(f"\n🎉 Portfolio Demo Completed Successfully!")
            print("=" * 50)
            summary = rekognition.get_analysis_summary()
            print(f"📊 Total Analyses: {summary['total_analyses']}")
            print(f"🏷️  Total Labels: {summary['total_labels_detected']}")
            print(f"📈 Average Labels/Image: {summary['average_labels_per_image']}")
            print("\n🚀 Ready for your portfolio!")
            print("💡 Include this output in your portfolio to showcase your skills!")
            
        else:
            print(f"❌ Demo failed: {results['error']}")
            print("💡 Check your AWS credentials and S3 bucket configuration")
        
    except Exception as e:
        print(f"❌ Demo error: {str(e)}")
        print("💡 Ensure your AWS credentials are properly configured")


if __name__ == "__main__":
    main()
