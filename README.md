# X GIF Downloader

Download a public X/Twitter post's first video and convert it to a looping GIF with yt-dlp and FFmpeg. Use only media you have permission to download. No X credentials are collected.

## Use directly on GitHub (no local installation)

1. Create a new GitHub repository, preferably private.
2. Unzip this project and push its contents (including the hidden `.github/workflows/download.yml` file) into the repository's default branch.
3. Open **Actions → Download GIF → Run workflow**. Enable workflows if prompted.
4. Paste the X post URL, choose width and frame rate, and run the workflow.
5. Open the completed run and download **twitter-gif** under Artifacts. Unzip it to get `twitter.gif`.

GitHub Actions usage limits and charges may apply. URLs and downloaded media may be visible to people with access to the repository and its workflow runs. Artifacts are retained for one day.

## Local web interface

Install Python 3.10+ and FFmpeg (available on PATH). Then run:

```sh
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8000. Paste a link and press Download GIF. This local server is intended for personal use, not exposure on the public Internet. GitHub Pages cannot run this Python backend. A public deployment would need authentication, rate limiting, resource quotas and a Python hosting service with FFmpeg installed.

## Command line

```sh
python downloader.py 'https://x.com/example/status/123456789' --width 480 --fps 15 -o twitter.gif
```

## Limitations

- Public posts only; X may require authentication or block automated requests. Updating yt-dlp can help when the site changes. No live X retrieval has been verified for this project.
- Converts the first video; trims to 30 seconds; limits source and result to approximately 50 MB (source size checking depends on extractor metadata). Removes audio and loops forever. The width setting is a maximum; original aspect ratio is preserved.
- GitHub downloads artifacts as ZIP files; extract the GIF before saving to your phone.

## Test

With FFmpeg installed, run `python -m unittest discover -v` to check URL validation and offline conversion.
