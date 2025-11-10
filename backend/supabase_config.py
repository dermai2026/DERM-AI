import os
import logging
from supabase import create_client, Client

log = logging.getLogger("skin-ai")

# 1. Get credentials from environment variables (MANDATORY for security)
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# 2. Initialize Supabase client
supabase: Optional[Client] = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        log.info("Supabase client successfully initialized.")
    except Exception as e:
        log.error(f"Failed to initialize Supabase client: {e}")
else:
    log.warning("SUPABASE_URL or SUPABASE_KEY environment variables not set. Supabase logging disabled.")

def get_supabase_client() -> Optional[Client]:
    """Returns the initialized Supabase client."""
    return supabase

def log_prediction_result(
    user_id: str, 
    image_url: str, 
    results: dict, 
    timing: dict
) -> None:
    """Inserts a prediction result into a Supabase table (e.g., 'predictions')."""
    client = get_supabase_client()
    if not client:
        log.warning("Supabase not initialized, skipping prediction logging.")
        return

    try:
        data = {
            "user_id": user_id,
            "image_url": image_url,
            "final_label": results.get("top1", {}).get("fused", {}).get("label"),
            "final_confidence": results.get("top1", {}).get("fused", {}).get("confidence"),
            "full_results": results, # Store the full JSON output
            "timing_seconds": timing.get("total_seconds")
        }
        # Assuming you have a table named 'predictions' in Supabase
        response = client.table("predictions").insert(data).execute()
        
        # Check for insertion errors
        if response.get("error"):
            log.error(f"Supabase insert error: {response['error']}")
        else:
            log.info(f"Prediction result logged to Supabase for user: {user_id}")
            
    except Exception as e:
        log.error(f"Error logging prediction to Supabase: {e}")