import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SLACK_TOKEN = os.getenv("SLACK_BOT_TOKEN")
if SLACK_TOKEN:
    client = WebClient(token=SLACK_TOKEN)
else:
    client = None

def validate_token():
    """Checks if the Slack token is valid."""
    if not client:
        return False, "No SLACK_BOT_TOKEN found in .env"
    try:
        client.auth_test()
        return True, "Token is valid"
    except SlackApiError as e:
        return False, f"Error: {e.response['error']}"

def send_text_to_user(user_id, message):
    """Sends a text message to a specific user."""
    if not client: return False, "Client not initialized"
    try:
        response = client.chat_postMessage(channel=user_id, text=message)
        return True, "Sent successfully"
    except SlackApiError as e:
        return False, f"Text Error: {e.response['error']}"

def send_file_to_user(user_id, file_path, message="Here is your file"):
    """
    Uploads a file using the robust 2-step process:
    1. Resolve User ID (U...) to DM Channel ID (D...)
    2. Upload to that specific DM Channel.
    """
    if not client: return False, "Client not initialized"
    
    if not os.path.exists(file_path):
        return False, f"File NOT found at: {file_path}"

    try:
        # --- STEP 1: GET THE REAL DM CHANNEL ID ---
        # files_upload_v2 fails with "invalid_arguments" if you use a User ID ("U...")
        # We must open a conversation to get the direct message ID ("D...")
        conv_open = client.conversations_open(users=user_id)
        dm_channel_id = conv_open['channel']['id']

        # --- STEP 2: UPLOAD TO THE DM ID ---
        response = client.files_upload_v2(
            channel=dm_channel_id,  # Use the 'D' ID, not the 'U' ID
            file=file_path,         # Pass string path directly
            title=os.path.basename(file_path),
            initial_comment=message
        )
        return True, "File sent successfully"

    except SlackApiError as e:
        # Detailed error logging
        error_code = e.response['error']
        print(f"Slack API Error: {error_code}")
        return False, f"Slack API Error: {error_code}"
    except Exception as e:
        print(f"General Error: {e}")
        return False, f"Error: {str(e)}"

def send_face_with_caption(user_id, face_path, caption):
    """Sends an image specifically with a caption."""
    return send_file_to_user(user_id, face_path, message=caption)