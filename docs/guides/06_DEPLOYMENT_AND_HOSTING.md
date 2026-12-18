# 06 · Public Hosting & One-Click Launch Guide (GitHub + Pages + Media)

INVERSE-AV is designed to be launched publicly in **under 5 minutes** with zero server costs:

1. **GitHub Repository** hosts all code, scripts, 246 modular `tasks/<id>/` packages, `REGISTRY.json`, 6-part handbook (`docs/guides/`), ICML paper (`paper/`), evaluated predictions (`outputs/`), and the static website (`site/`).
2. **GitHub Pages** (or **Netlify**) hosts the zero-backend public website (`site/`) automatically on every push to `main` via `.github/workflows/deploy-pages.yml`.
3. **GitHub Releases / Hugging Face Datasets** hosts the 91 MB `inverse-av-v1.1.0-mp4.tar.gz` media archive (every file verified locally against the 444 SHA-256 digests stored in `tasks/*/media_manifest.json`).

---

## Step 1 — Push Repository & Tag to GitHub

Create an empty public GitHub repo (e.g., `https://github.com/<your-org>/inverse-av`), then push from your local workspace:
```bash
cd /path/to/av-inverse-bench
git remote add origin https://github.com/<your-org>/inverse-av.git
git push -u origin main --tags
```
Immediately check the **Actions** tab on GitHub:
- `INVERSE-AV Open Benchmark CI` runs all 5 verification gates automatically (`246/246 PASS` & `246/246 APPROVE`).
- `Deploy Public Website (GitHub Pages)` publishes `site/` automatically.

---

## Step 2 — Enable GitHub Pages (1 Click)

In your GitHub repository:
1. Go to **Settings → Pages**.
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. Within ~30 seconds, your public portal goes live at:
   `https://<your-org>.github.io/inverse-av/`

*(Alternative — Netlify: connect the repo in Netlify and set Publish Directory to `site/`, Build Command to `python3 scripts/build_public_site.py`.)*

---

## Step 3 — Publish the 444-MP4 Media Tarball (GitHub Release or Hugging Face)

Package all 444 verified H.264/AAC MP4 clips into a single deterministic archive (~91 MB):
```bash
cd /path/to/av-inverse-bench
tar -czf inverse-av-v1.1.0-mp4.tar.gz data/mp4_eval/
shasum -a 256 inverse-av-v1.1.0-mp4.tar.gz > inverse-av-v1.1.0-mp4.tar.gz.sha256
```
Upload `inverse-av-v1.1.0-mp4.tar.gz` (and its `.sha256` file) to your GitHub Release `v1.1.0` (or Hugging Face Dataset `datasets/<org>/inverse-av`).

External users reproduce the entire benchmark in 3 lines:
```bash
git clone https://github.com/<your-org>/inverse-av.git && cd inverse-av
curl -L -o mp4.tar.gz https://github.com/<your-org>/inverse-av/releases/download/v1.1.0/inverse-av-v1.1.0-mp4.tar.gz
tar -xzf mp4.tar.gz && bash scripts/validate_all.sh
```
`validate_all.sh` automatically checks **all 444 MP4 SHA-256 digests** against `tasks/*/media_manifest.json` and confirms `246/246 PASS`!

---

## Step 4 — Optional: Run the Full Interactive Local 4D Blind-Test Arena

Visitors who want to submit live **Blind Human Baselines** or upload their own `.mp4`/`.wav` clips for local Vertex AI inference run:
```bash
python3 web/server.py --port 8765
# Open http://127.0.0.1:8765
```
