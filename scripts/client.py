import json
import urllib.request

payload = {"response_id": "demo", "response": "Acme reported revenue of 18 million euros in 2025.",
           "sources": [{"id": "annual", "text": "Acme reported revenue of 8 million euros in 2025."}]}
request = urllib.request.Request("http://127.0.0.1:8000/api/v1/verify", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
with urllib.request.urlopen(request) as response:
    print(json.dumps(json.load(response), indent=2))
