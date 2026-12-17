# The Morning Tech Gazette

An automated 3-page daily tech briefing published at **07:00 AM IST**, built with **Next.js**, **Python**, and **GitHub Actions**.

## Pages
1. **Page 1 (`/`):** Morning Tech News (lead story, 1-minute digest, key numbers, top stories)
2. **Page 2 (`/voice-ai`):** Voice AI across **India** and the **World**
3. **Page 3 (`/new-tech`):** Newly trending libraries & tools with copy-ready automation code

## Local Setup

```bash
# 1. Start the Next.js dashboard
npm install
npm run dev
```

Open `http://localhost:3000`.

### Running the Python Generator Locally
```bash
pip install -r scripts/requirements.txt
# Set your Gemini API key:
# PowerShell: $env:GEMINI_API_KEY="your-key"
python scripts/generate_brief.py
```

## Deploying (Free)
1. Push this folder to a GitHub repository.
2. In **GitHub → Settings → Secrets and variables → Actions**, add `GEMINI_API_KEY`.
3. Import the repo into **Vercel**—every morning at 07:00 AM IST, GitHub Actions commits `data/YYYY-MM-DD.json` and Vercel automatically updates the live site.
