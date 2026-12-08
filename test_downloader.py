import tempfile
import subprocess
import unittest
from pathlib import Path
from downloader import canonical_url, convert

class Tests(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(canonical_url('https://twitter.com/foo/status/123?s=20'), 'https://x.com/i/status/123')
        for value in ['https://x.com.evil.org/foo/status/123', 'https://x.com@evil.org/foo/status/123', 'http://x.com/foo/status/123', 'https://x.com/foo']:
            with self.assertRaises(ValueError):
                canonical_url(value)
    def test_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'sample.mp4'
            output = Path(tmp) / 'sample.gif'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=160x120:rate=15','-t','1','-pix_fmt','yuv420p',str(source)], check=True)
            convert(source, output)
            self.assertEqual(output.read_bytes()[:6], b'GIF89a')
            frames = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames','-of','default=nw=1:nk=1',str(output)], text=True)
            self.assertGreater(int(frames.strip()), 1)

if __name__ == '__main__':
    unittest.main()
