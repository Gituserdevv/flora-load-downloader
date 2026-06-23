from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import re

app = Flask(__name__)
CORS(app)

# यूट्यूब शॉर्ट्स के लिए बिना ब्लॉक होने वाला अल्टरनेटिव इंजन (पब्लिक API)
def fetch_youtube_shorts(url):
    # URL से वीडियो ID निकालना
    video_id_match = re.search(r'(?:shorts/|v=|be/|embed/)([a-zA-Z0-9_-]{11})', url)
    if not video_id_match:
        raise Exception("Invalid YouTube URL")
    
    video_id = video_id_match.group(1)
    
    # Invidious पब्लिक API का इस्तेमाल (यह बिना लॉगिन/बॉट एरर के डेटा देता है)
    invidious_instances = [
        f"https://invidious.nerdvpn.de/api/v1/videos/{video_id}",
        f"https://yewtu.be/api/v1/videos/{video_id}",
        f"https://iv.ggtyler.dev/api/v1/videos/{video_id}"
    ]
    
    for instance_url in invidious_instances:
        try:
            res = requests.get(instance_url, timeout=5).json()
            if "formatStreams" in res:
                # सबसे बेस्ट क्वालिटी वाला वीडियो ढूंढना
                best_stream = res["formatStreams"][-1]
                return {
                    "title": res.get("title", "YouTube Video"),
                    "download_url": best_stream.get("url"),
                    "thumbnail": res.get("videoThumbnails", [{}])[0].get("url")
                }
        except:
            continue # अगर एक इंस्टेंस डाउन है तो दूसरे पर जाओ
            
    raise Exception("YouTube engine is busy, please try again.")

@app.route('/api/fetch', methods=['POST'])
def fetch_media():
    data = request.json
    target_url = data.get('url')
    
    if not target_url:
        return jsonify({"error": "URL missing"}), 400

    try:
        if "youtube.com" in target_url or "youtu.be" in target_url:
            result = fetch_youtube_shorts(target_url)
            return jsonify(result)
        else:
            return jsonify({"error": "Platform wrapper active. Processing metadata."}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)