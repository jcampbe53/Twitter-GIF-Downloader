"""Download an authorized public X post and convert its first video to a GIF."""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit


def canonical_url(value):
    try:
        parsed = urlsplit(value.strip())
        if parsed.scheme != 'https' or parsed.netloc.lower() not in {
            'x.com', 'www.x.com', 'twitter.com', 'www.twitter.com', 'mobile.twitter.com'
        }:
            raise ValueError()
        match = re.fullmatch(r'/(?:[A-Za-z0-9_]+/status|i/web/status|i/status)/(\d{1,25})(?:/(?:video|photo)/\d+)?/?', parsed.path)
        if not match:
            raise ValueError()
        return f'https://x.com/i/status/{match.group(1)}'
    except ValueError:
        raise ValueError('Enter a valid HTTPS X/Twitter post link.') from None


def convert(source, output, width=480, fps=15):
    if width not in (320, 480, 720) or fps not in (10, 15, 20):
        raise ValueError('Invalid quality settings.')
    graph = f"fps={fps},scale='min({width},iw)':-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a"
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source), '-t', '30', '-filter_complex_threads', '1', '-filter_complex', graph, '-an', '-loop', '0', str(output)], check=True, timeout=120, capture_output=True)
    if Path(output).stat().st_size > 50 * 1024 * 1024:
        Path(output).unlink()
        raise ValueError('GIF exceeds 50 MB; select a lower quality.')


def download(url, output, width=480, fps=15):
    url = canonical_url(url)
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([sys.executable, '-m', 'yt_dlp', '--ignore-config', '--no-playlist', '--playlist-items', '1', '--max-filesize', '50M', '--socket-timeout', '15', '--retries', '1', '-f', 'best[ext=mp4]/best', '-o', str(tmp / 'source.%(ext)s'), '--', url], check=True, timeout=120, capture_output=True)
        files = [p for p in tmp.glob('source.*') if p.is_file() and p.suffix not in ('.part', '.ytdl')]
        if not files:
            raise ValueError('No downloadable video found, or source exceeded 50 MB.')
        convert(files[0], output, width, fps)
    return output


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('url')
    p.add_argument('-o', '--output', default='output.gif')
    p.add_argument('--width', type=int, choices=[320, 480, 720], default=480)
    p.add_argument('--fps', type=int, choices=[10, 15, 20], default=15)
    args = p.parse_args()
    try:
        print(download(args.url, args.output, args.width, args.fps))
    except (ValueError, subprocess.SubprocessError, OSError) as exc:
        print(f'Download failed: {exc}', file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr.decode(errors='replace')[-2000:], file=sys.stderr)
        sys.exit(1)
