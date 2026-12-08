from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import SubprocessError
from threading import BoundedSemaphore
from flask import Flask, render_template, request, send_file
from downloader import download

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 8192
slots = BoundedSemaphore(1)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('index.html')
    if not slots.acquire(blocking=False):
        return render_template('index.html', error='Another download is in progress. Try again shortly.'), 429
    try:
        width = int(request.form.get('width', '480'))
        fps = int(request.form.get('fps', '15'))
        if width not in (320, 480, 720) or fps not in (10, 15, 20):
            raise ValueError('Invalid quality settings.')
        with TemporaryDirectory() as tmp:
            path = download(request.form.get('url', ''), Path(tmp) / 'animation.gif', width, fps)
            result = BytesIO(path.read_bytes())
        return send_file(result, mimetype='image/gif', as_attachment=True, download_name='twitter.gif')
    except ValueError as exc:
        return render_template('index.html', error=str(exc)), 400
    except (SubprocessError, OSError):
        return render_template('index.html', error='Could not retrieve or convert the media. Check that the post is public, and try again.'), 502
    finally:
        slots.release()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=False)
