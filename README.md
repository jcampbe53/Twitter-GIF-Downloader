# X GIF Downloader — GitHub Pages edition

Upload index.html, app.js, manifest.webmanifest, service-worker.js, icon-192.png and icon-512.png to the **root** of your GitHub repository. In Settings → Pages, select Deploy from a branch → main → /(root) → Save. Open the Pages URL. On iPhone, use Safari → Share → Add to Home Screen.

Try a public X post directly. If blocked by cross-origin restrictions, create a separate Cloudflare Worker, replace its default code with cloudflare-worker.js, configure a text variable ALLOWED_ORIGIN to your Pages **origin** (e.g. https://YOURNAME.github.io, no repo path or trailing slash), and deploy. Paste the Worker URL into Connection settings in the app. The Worker source is not executed by GitHub Pages. The Worker is deliberately restricted to FxEmbed lookup and video.twimg.com MP4s; origin checks are not authentication. Monitor usage, keep the Worker within account limits, and add rate limiting/authentication if sharing widely.

Local video selection provides a fallback if post lookup fails. GIF conversion uses the pinned gifenc 1.0.3 module from jsDelivr and runs on the device. An internet connection is needed to load that library; the app shell alone is cached. Limits: 50 MB input, 15 seconds output, up to 640 pixels and 15 FPS. Reduce quality if phone memory is limited. Public post retrieval depends on the third-party FxEmbed API and X's availability; private/login-required posts are not supported. No API key is stored in the page. Use media you are allowed to download.

Syntax checks performed; live X lookup, browser conversion, iOS installation and Worker deployment have not been verified in this environment.
