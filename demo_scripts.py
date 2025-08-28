#!/usr/bin/env python3
"""
Demo Scripts for Enhanced Rekognition

This module provides demonstration scripts for all the new features:
- Video analysis demo
- Real-time detection demo
- Batch processing demo
- Advanced analysis demo

Author: AI Assistant
Created: 2024
"""

import time
import json
from enhanced_rekognition import EnhancedRekognition


def demo_basic_functionality():
    """Demonstrate basic image analysis functionality."""
    print("🎯 Demo 1: Basic Image Analysis")
    print("=" * 50)
    
    try:
        # Initialize Rekognition
        rekognition = EnhancedRekognition(region_name='us-east-1')
        print("✅ Enhanced Rekognition initialized successfully!")
        
        # Test with your S3 image
        bucket = 'sabelo-aws-rekognition-label-images'
        image_key = 'pexels-googledeepmind-17483848.jpg'
        
        print(f"\n📸 Analyzing image: {image_key}")
        print(f"🪣 From bucket: {bucket}")
        
        # Basic label detection
        results = rekognition.detect_labels_from_s3(bucket, image_key, max_labels=15)
        
        if results['success']:
            print(f"✅ Successfully detected {results['total_labels']} labels!")
            
            # Display top labels
            print("\n🏆 Top 5 Labels:")
            for i, label in enumerate(results['labels'][:5], 1):
                print(f"  {i}. {label['Name']} - {label['Confidence']:.2f}%")
            
            return results
        else:
            print(f"❌ Detection failed: {results['error']}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def demo_advanced_analysis():
    """Demonstrate advanced image analysis features."""
    print("\n🚀 Demo 2: Advanced Image Analysis")
    print("=" * 50)
    
    try:
        rekognition = EnhancedRekognition(region_name='us-east-1')
        
        # Get image data first
        bucket = 'sabelo-aws-rekognition-label-images'
        image_key = 'pexels-googledeepmind-17483848.jpg'
        
        print(f"🔍 Performing advanced analysis on: {image_key}")
        
        basic_results = rekognition.detect_labels_from_s3(bucket, image_key)
        if not basic_results['success']:
            print(f"❌ Failed to get image data: {basic_results['error']}")
            return None
        
        # Advanced analysis
        print("🧠 Running advanced analysis...")
        advanced_results = rekognition.analyze_image_advanced(basic_results['image_data'])
        
        if advanced_results['success']:
            print(f"✅ Advanced analysis completed!")
            print(f"📊 Features analyzed: {advanced_results['total_analyses']}")
            
            # Display results summary
            for feature, results in advanced_results['results'].items():
                if isinstance(results, list) and len(results) > 0:
                    print(f"\n🔹 {feature.capitalize()}: {len(results)} detected")
                    if feature == 'labels':
                        for label in results[:3]:  # Show top 3
                            print(f"   - {label['Name']} ({label['Confidence']:.1f}%)")
            
            return advanced_results
        else:
            print(f"❌ Advanced analysis failed: {advanced_results['error']}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def demo_batch_processing():
    """Demonstrate batch processing of multiple images."""
    print("\n📦 Demo 3: Batch Processing")
    print("=" * 50)
    
    try:
        rekognition = EnhancedRekognition(region_name='us-east-1')
        
        # Define images to process
        bucket = 'sabelo-aws-rekognition-label-images'
        image_list = [
            (bucket, 'pexels-googledeepmind-17483848.jpg'),
            (bucket, 'pexels-googledeepmind-17485633.jpg'),
            (bucket, 'pexels-googledeepmind-18069423.jpg')
        ]
        
        print(f"🔄 Processing {len(image_list)} images in batch...")
        print("📋 Images to process:")
        for _, key in image_list:
            print(f"   - {key}")
        
        # Start batch processing
        start_time = time.time()
        results = rekognition.batch_process_images(image_list, max_labels=10)
        end_time = time.time()
        
        # Display results
        print(f"\n✅ Batch processing completed in {end_time - start_time:.2f} seconds!")
        
        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        
        print(f"📊 Results Summary:")
        print(f"   ✅ Successful: {successful}")
        print(f"   ❌ Failed: {failed}")
        
        # Show detailed results
        for i, result in enumerate(results, 1):
            status = "✅" if result['success'] else "❌"
            print(f"\n{status} Image {i}: {result['image_key']}")
            
            if result['success']:
                print(f"   Labels detected: {result['total_labels']}")
                if result['labels']:
                    top_label = result['labels'][0]
                    print(f"   Top label: {top_label['Name']} ({top_label['Confidence']:.1f}%)")
            else:
                print(f"   Error: {result['error']}")
        
        return results
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def demo_realtime_detection():
    """Demonstrate real-time detection capabilities."""
    print("\n🎥 Demo 4: Real-time Detection")
    print("=" * 50)
    
    try:
        rekognition = EnhancedRekognition(region_name='us-east-1')
        
        print("📹 Real-time detection demo")
        print("⚠️  Note: This will open your webcam")
        print("💡 Press 'q' to quit the detection window")
        
        # Ask user if they want to proceed
        response = input("\n🤔 Do you want to start real-time detection? (y/n): ").lower()
        
        if response in ['y', 'yes']:
            print("🚀 Starting real-time detection...")
            print("📷 Opening camera...")
            
            # Start detection
            rekognition.start_realtime_detection(camera_index=0, detection_interval=2.0)
            
            print("🎯 Detection is running! Look at the camera window.")
            print("⏹️  Press 'q' in the camera window to stop.")
            
            # Wait for user to stop
            input("⏸️  Press Enter when you want to stop detection...")
            
            # Stop detection
            rekognition.stop_realtime_detection()
            print("🛑 Real-time detection stopped.")
            
        else:
            print("⏭️  Skipping real-time detection demo.")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def demo_video_analysis():
    """Demonstrate video analysis capabilities."""
    print("\n🎬 Demo 5: Video Analysis")
    print("=" * 50)
    
    print("📹 Video analysis demo")
    print("ℹ️  This feature requires:")
    print("   - A video file to upload")
    print("   - AWS Rekognition Video service access")
    print("   - S3 bucket permissions")
    
    print("\n⚠️  Note: Video analysis can take several minutes depending on video length")
    
    # Ask user if they want to proceed
    response = input("\n🤔 Do you want to test video analysis? (y/n): ").lower()
    
    if response in ['y', 'yes']:
        video_path = input("📁 Enter path to video file: ").strip()
        
        if video_path and os.path.exists(video_path):
            try:
                rekognition = EnhancedRekognition(region_name='us-east-1')
                
                bucket = 'sabelo-aws-rekognition-label-images'
                video_key = f"video_analysis_{int(time.time())}.mp4"
                
                print(f"🎬 Starting video analysis...")
                print(f"📁 Video: {video_path}")
                print(f"🪣 Uploading to S3: {bucket}/{video_key}")
                
                # Start video analysis
                results = rekognition.detect_video_labels(video_path, bucket, video_key)
                
                if results['success']:
                    print(f"✅ Video analysis completed!")
                    print(f"🎯 Job ID: {results['job_id']}")
                    print(f"📊 Total frames: {results['total_frames']}")
                    print(f"🏷️  Labels detected: {len(results['labels'])}")
                    
                    # Show some labels
                    if results['labels']:
                        print("\n🏆 Top labels detected:")
                        for i, label in enumerate(results['labels'][:5], 1):
                            print(f"   {i}. {label['Name']}")
                    
                    return results
                else:
                    print(f"❌ Video analysis failed: {results['error']}")
                    return None
                    
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                return None
        else:
            print("❌ Invalid video file path")
            return None
    else:
        print("⏭️  Skipping video analysis demo.")
        return None


def demo_save_results():
    """Demonstrate saving results to files."""
    print("\n💾 Demo 6: Save Results")
    print("=" * 50)
    
    try:
        # Get some results to save
        print("📊 Getting analysis results to save...")
        results = demo_basic_functionality()
        
        if results:
            filename = f"demo_results_{int(time.time())}.json"
            print(f"💾 Saving results to: {filename}")
            
            success = rekognition.save_results_to_json(results, filename)
            
            if success:
                print(f"✅ Results saved successfully to {filename}")
                print(f"📁 File size: {os.path.getsize(filename)} bytes")
                
                # Verify the saved file
                with open(filename, 'r') as f:
                    saved_data = json.load(f)
                
                print(f"🔍 Verification: File contains {len(saved_data)} top-level keys")
                return filename
            else:
                print("❌ Failed to save results")
                return None
        else:
            print("❌ No results to save")
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def run_all_demos():
    """Run all demonstration scripts."""
    print("🚀 Enhanced Rekognition - Complete Feature Demo")
    print("=" * 60)
    print("This demo will showcase all the new features:")
    print("1. Basic Image Analysis")
    print("2. Advanced Image Analysis")
    print("3. Batch Processing")
    print("4. Real-time Detection")
    print("5. Video Analysis")
    print("6. Save Results")
    print("=" * 60)
    
    # Run demos
    demo_basic_functionality()
    demo_advanced_analysis()
    demo_batch_processing()
    demo_realtime_detection()
    demo_video_analysis()
    demo_save_results()
    
    print("\n🎉 All demos completed!")
    print("🚀 Your Enhanced Rekognition system is ready!")


def main():
    """Main demo function."""
    print("🎯 Enhanced Rekognition Demo Menu")
    print("=" * 40)
    print("1. Basic Image Analysis")
    print("2. Advanced Image Analysis")
    print("3. Batch Processing")
    print("4. Real-time Detection")
    print("5. Video Analysis")
    print("6. Save Results")
    print("7. Run All Demos")
    print("0. Exit")
    print("=" * 40)
    
    while True:
        try:
            choice = input("\n🤔 Select a demo (0-7): ").strip()
            
            if choice == '0':
                print("👋 Goodbye!")
                break
            elif choice == '1':
                demo_basic_functionality()
            elif choice == '2':
                demo_advanced_analysis()
            elif choice == '3':
                demo_batch_processing()
            elif choice == '4':
                demo_realtime_detection()
            elif choice == '5':
                demo_video_analysis()
            elif choice == '6':
                demo_save_results()
            elif choice == '7':
                run_all_demos()
            else:
                print("❌ Invalid choice. Please select 0-7.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Demo interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    import os
    main()
