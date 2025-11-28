import boto3
import os
from PIL import Image
import io

s3 = boto3.client("s3")

def lambda_handler(event, context):
    # Read bucket and file info from event
    source_bucket = event['Records'][0]['s3']['bucket']['name']
    file_key = event['Records'][0]['s3']['object']['key']

    if file_key.lower().endswith(('.png', '.jpg', '.jpeg')):
        # Download original image
        image_obj = s3.get_object(Bucket=source_bucket, Key=file_key)
        image_data = image_obj['Body'].read()

        # Open with Pillow
        image = Image.open(io.BytesIO(image_data))

        # Create thumbnail
        image.thumbnail((300, 300))

        # Save thumbnail into bytes
        buffer = io.BytesIO()
        image.save(buffer, "JPEG")
        buffer.seek(0)

        # Upload thumbnail to output bucket
        output_bucket = os.environ['OUTPUT_BUCKET']
        thumb_key = f"thumbnails/{file_key}"

        s3.put_object(
            Bucket=output_bucket,
            Key=thumb_key,
            Body=buffer,
            ContentType='image/jpeg'
        )

        return {"status": "success", "thumbnail_key": thumb_key}

    return {"status": "skipped", "file": file_key}

