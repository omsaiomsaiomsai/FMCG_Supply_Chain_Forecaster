import os
import boto3
from botocore.exceptions import NoCredentialsError, ClientError

class AWSDataLakeUploader:
    """
    Handles enterprise-grade secure connectivity and automated multi-part uploads
    to Amazon S3 Data Lakes for manufacturing and distribution streaming logs.
    """
    def __init__(self, access_key, secret_key, bucket_name, region="ap-south-1"):
        # Explicit initialization of the AWS SDK (Boto3) client session
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        self.bucket_name = bucket_name

    def upload_raw_landing_zone(self, local_file_path, s3_target_key):
        """
        Uploads local staging data directly to the AWS S3 cloud landing zone bucket.
        """
        print(f"☁️ Establishing secure channel to AWS bucket: '{self.bucket_name}'...")
        print(f"📦 Commencing transmission of target object: {local_file_path} -> s3://{s3_target_key}")
        
        try:
            # Check if file exists locally before running upload logic
            if not os.path.exists(local_file_path):
                print(f"❌ Structural Failure: Local file path '{local_file_path}' cannot be verified.")
                return False

            # Production-grade upload execution
            self.s3_client.upload_file(
                Filename=local_file_path,
                Bucket=self.bucket_name,
                Key=s3_target_key
            )
            print(f"🚀 Cloud Transmission Complete! Destination URI: s3://{self.bucket_name}/{s3_target_key}\n")
            return True

        except NoCredentialsError:
            print("❌ Security Authentication Failure: Cryptographic signature tokens rejected by AWS.")
            return False
        except ClientError as e:
            print(f"❌ Infrastructure Exception Encountered: {e.response['Error']['Message']}")
            return False

if __name__ == "__main__":
    # Local unit testing credentials placeholder
    print("🤖 Core compilation successful. Awaiting runner orchestrator signal...")