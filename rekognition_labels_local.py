import boto3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image
from io import BytesIO

def detect_labels_local(photo, bucket):
    """
    Download image from S3 and analyze with Rekognition using bytes method
    """
    # Download image from S3 first
    s3 = boto3.resource('s3', region_name='eu-north-1')
    obj = s3.Object(bucket, photo)
    img_data = obj.get()['Body'].read()
    
    # Create Rekognition client
    client = boto3.client('rekognition', region_name='us-east-1')

    # Detect labels using image bytes instead of S3 reference
    response = client.detect_labels(
        Image={'Bytes': img_data},
        MaxLabels=10)

    print('Detected labels for ' + photo) 
    print()   

    # Print label information
    for label in response['Labels']:
        print("Label:", label['Name'])
        print("Confidence:", label['Confidence'])
        print()

    # Load the image for display
    img = Image.open(BytesIO(img_data))

    # Display the image
    plt.imshow(img)
    ax = plt.gca()

    # Plot bounding boxes
    for label in response['Labels']:
        for instance in label.get('Instances', []):
            bbox = instance['BoundingBox']
            left = bbox['Left'] * img.width
            top = bbox['Top'] * img.height
            width = bbox['Width'] * img.width
            height = bbox['Height'] * img.height

            rect = patches.Rectangle((left, top), width, height, linewidth=1, edgecolor='r', facecolor='none')
            ax.add_patch(rect)

            label_text = label['Name'] + ' (' + str(round(label['Confidence'], 2)) + '%)'
            plt.text(left, top - 2, label_text, color='r', fontsize=8, bbox=dict(facecolor='white', alpha=0.7))

    plt.show()

    return len(response['Labels'])

def main():
    # Your actual S3 bucket and image configuration
    photo = 'pexels-googledeepmind-17483848.jpg'  # Change to test different images
    bucket = 'sabelo-aws-rekognition-label-images'
    
    # Available images in your bucket:
    # - pexels-googledeepmind-17483848.jpg
    # - pexels-googledeepmind-17485633.jpg
    # - pexels-googledeepmind-18069423.jpg
    
    try:
        print(f"Analyzing image: {photo}")
        print(f"From bucket: {bucket}")
        print("-" * 50)
        
        label_count = detect_labels_local(photo, bucket)
        print("-" * 50)
        print("Labels detected:", label_count)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
