"""Low-level HTTP client: curl subprocess + JSON parse + retry."""
import json
import subprocess
import time


def curl_get(url, timeout=20):
    cmd = ["curl", "-s", "--max-time", str(timeout),
           "-H", "User-Agent: Mozilla/5.0", url]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout
    except Exception:
        pass
    return None


def fetch_with_retry(url, source_name, max_retries=3):
    for attempt in range(max_retries):
        resp = curl_get(url)
        if resp:
            try:
                return json.loads(resp)
            except json.JSONDecodeError:
                if "Service unavailable" in resp or "restricted location" in resp:
                    return None
        if attempt < max_retries - 1:
            wait = (attempt + 1) * 3
            time.sleep(wait)
    return None
