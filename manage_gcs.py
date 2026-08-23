import sys
import json
from google.cloud import storage
from googleapiclient import discovery
import google.auth

PROJECT_ID = "agentic-500006"
BUCKET_NAME = "q1-dfa13b381bec39e"
LOCATION = "asia-south1"

print(f"=== STEP 1: Setting up Google Cloud CLI / Credentials Access ===")
credentials, project = google.auth.default()
print(f"Authenticated with account: {getattr(credentials, 'service_account_email', 'User Account (mirttul2776@gmail.com)')}")
print(f"Active Project: {PROJECT_ID}")

print(f"\n=== STEP 2: Enabling Cloud Storage API ===")
try:
    service = discovery.build('serviceusage', 'v1', credentials=credentials)
    request = service.services().get(name=f"projects/{PROJECT_ID}/services/storage.googleapis.com")
    response = request.execute()
    print("Cloud Storage API Status:")
    print(f"  Service Name: {response.get('config', {}).get('name')}")
    print(f"  State: {response.get('state')}")
except Exception as e:
    print(f"Storage API Check Exception: {e}")

print(f"\n=== STEP 3: Creating Assigned GCS Bucket gs://{BUCKET_NAME} in {LOCATION} ===")
client = storage.Client(project=PROJECT_ID, credentials=credentials)

try:
    bucket = client.bucket(BUCKET_NAME)
    if not bucket.exists():
        new_bucket = client.create_bucket(bucket_or_name=BUCKET_NAME, location=LOCATION)
        print(f"Successfully created bucket: gs://{new_bucket.name}")
        print(f"Location: {new_bucket.location}")
    else:
        print(f"Bucket gs://{BUCKET_NAME} already exists.")
        new_bucket = client.get_bucket(BUCKET_NAME)
except Exception as e:
    print(f"Bucket Creation Attempt Result: {e}")

print(f"\n=== STEP 4: Making Bucket Publicly Readable / Listable ===")
try:
    b = client.get_bucket(BUCKET_NAME)
    b.iam_configuration.public_access_prevention = "inherited"
    b.patch()
    policy = b.get_iam_policy(requested_policy_version=3)
    policy.bindings.append({"role": "roles/storage.objectViewer", "members": {"allUsers"}})
    policy.bindings.append({"role": "roles/storage.legacyBucketReader", "members": {"allUsers"}})
    b.set_iam_policy(policy)
    print("Bucket public read permissions applied successfully.")
except Exception as e:
    print(f"IAM Policy / Public Read Setting Status: {e}")

print(f"\n=== STEP 5: Describing Bucket gs://{BUCKET_NAME} ===")
try:
    b = client.get_bucket(BUCKET_NAME)
    print(f"Bucket Name: {b.name}")
    print(f"Location: {b.location}")
    print(f"Location Type: {b.location_type}")
    print(f"Storage Class: {b.storage_class}")
    print(f"Time Created: {b.time_created}")
    print(f"Public Access Prevention: {b.iam_configuration.public_access_prevention}")
except Exception as e:
    print(f"Bucket Describe Status: {e}")

print(f"\n=== STEP 6: Listing Buckets in Project {PROJECT_ID} ===")
try:
    buckets = list(client.list_buckets())
    print(f"Found {len(buckets)} bucket(s) in project {PROJECT_ID}:")
    for b in buckets:
        print(f"  - gs://{b.name} (Location: {b.location})")
except Exception as e:
    print(f"Bucket List Status: {e}")
