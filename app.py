import os
from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

def pick_format(formats, max_height):
    best_url = ""
    for f in formats:
        if f.get('vcodec') != 'none' and f.get('acodec') != 'none' and f.get('ext') == 'mp4':
            h = f.get('height') or 0
            if h <= max_height:
                best_url = f.get('url', best_url)
    return best_url

@app.route('/extract', methods=['GET'])
def extract():
    video_url = request.args.get('url')
    if not video_url:
        return jsonify({"error": "URL missing"}), 400
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extractor_args': {
                'youtube': {
                    'player_client': ['android_vr', 'tv', 'ios']
                }
            }
        }
        if os.path.exists('cookies.txt'):
            ydl_opts['cookiefile'] = 'cookies.txt'

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            formats = info.get('formats', [])
            default_url = info.get('url', '')

            audio_url = ""
            for f in formats:
                if f.get('vcodec') == 'none' and f.get('acodec') != 'none':
                    audio_url = f.get('url', audio_url)

            return jsonify({
                "title": info.get("title", "video"),
                "url_4k": pick_format(formats, 2160) or default_url,
                "url_1080p": pick_format(formats, 1080) or default_url,
                "url_720p": pick_format(formats, 720) or default_url,
                "url_480p": pick_format(formats, 480) or default_url,
                "url_audio": audio_url or default_url
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
