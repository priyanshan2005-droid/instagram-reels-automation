import os
import time
import shutil
import requests
import cloudinary
import cloudinary.uploader
import re
from dotenv import load_dotenv
load_dotenv("cred.env")

IG_USER_ID = os.getenv("IG_USER_ID")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")

cloudinary.config( 
  cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME"), 
  api_key = os.getenv("CLOUDINARY_API_KEY"), 
  api_secret = os.getenv("CLOUDINARY_API_SECRET") 
)

# --- FOLDERS ---
QUEUE_FOLDER = "/run/media/priyan/Data/Queue"
POSTED_FOLDER = "/run/media/priyan/Data/Posted"
CAPTION = """👾
.
.
.
Dekhiye #BiggBoss20 ka naya episode, har roz raat 9 baje #JioHotstar par aur 10:30 baje #Colors par.

#BiggBoss20 #BiggBossOnJioHotstar"""

# 1. Get all mp4 files
videos = [f for f in os.listdir(QUEUE_FOLDER) if f.endswith('.mp4')]

# 2. Sort them numerically so reel2 comes before reel10
def get_number(filename):
    match = re.search(r'reel(\d+)\.mp4', filename, re.IGNORECASE)
    return int(match.group(1)) if match else 0

videos.sort(key=get_number)

if not videos:
    print("No videos left in the Queue folder.")
    exit()
    
video_name = videos[0]
video_path = os.path.join(QUEUE_FOLDER, video_name)

print(f"Processing: {video_name}...")

try:
    # 2. Upload to Cloudinary
    print("Uploading to Cloudinary...")
    upload_result = cloudinary.uploader.upload(video_path, resource_type="video")
    public_url = upload_result['secure_url']
    
    # --- NEW: Get the Public ID for deletion later ---
    public_id = upload_result['public_id'] 
    
    print(f"Safe URL generated: {public_url}")

    # 3. Send to Instagram
    print("Sending to Instagram Official API...")
    create_url = f"https://graph.facebook.com/v20.0/{IG_USER_ID}/media"
    payload = {
        "media_type": "REELS",
        "video_url": public_url,
        "caption": CAPTION,
        "access_token": ACCESS_TOKEN
    }
    response = requests.post(create_url, data=payload).json()
    
    if "id" not in response:
        raise Exception(f"Instagram API Error: {response}")
        
    creation_id = response["id"]
    print(f"Container created (ID: {creation_id}). Polling for readiness...")

    # 4. Wait for Instagram to process
    status_url = f"https://graph.facebook.com/v20.0/{creation_id}"
    for attempt in range(20):
        time.sleep(15)
        status_response = requests.get(status_url, params={"fields": "status_code", "access_token": ACCESS_TOKEN}).json()
        status_code = status_response.get("status_code")
        print(f"Attempt {attempt + 1}: {status_code}")
        
        if status_code == "FINISHED":
            break
        elif status_code in ("ERROR", "EXPIRED"):
            raise Exception(f"Container failed: {status_code}")

    # 5. Publish
    print("Publishing...")
    publish_url = f"https://graph.facebook.com/v20.0/{IG_USER_ID}/media_publish"
    publish_response = requests.post(publish_url, data={"creation_id": creation_id, "access_token": ACCESS_TOKEN}).json()

    if "id" in publish_response:
        print(f"Success! Video posted. Media ID: {publish_response['id']}")
        
        # 6. MOVE THE FILE to the Posted folder
        new_path = os.path.join(POSTED_FOLDER, video_name)
        shutil.move(video_path, new_path)
        print(f"Moved {video_name} to the Posted folder.")
        
        # --- NEW: DELETE FROM CLOUDINARY ---
        print("Cleaning up Cloudinary storage...")
        try:
            cloudinary.uploader.destroy(public_id, resource_type="video")
            print("✅ Cloudinary video deleted successfully.")
        except Exception as e:
            print(f"⚠️ Could not delete from Cloudinary: {e}")
            
    else:
        print(f"Publish failed: {publish_response}")

except Exception as e:
    print(f"Error: {e}")
