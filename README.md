# Jyotish Cosmos (ஜோதிட பிரபஞ்சம்)

Bilingual Tamil/English Gamified AR/VR Vedic Astro-Psychology App + Detailed PDF Report.

## Vision
A web app that teaches South Indian Vedic astrology + astro-psychology. The user enters birth details and plays through an interactive 3D/AR/VR experience standing at the centre of their own birth sky. They also get a detailed, plain-language PDF report.

## Setup

### Requirements
- Python 3.11+
- Node 20 (via nvm)

### Backend
1. Activate virtual environment: `source .venv/bin/activate`
2. Install dependencies: `pip install -r requirements.txt` (or refer to setup script)
3. Run the server: `cd backend && uvicorn api.main:app --reload`

### Frontend
1. Use node 20: `nvm use 20`
2. Install dependencies: `cd frontend && npm install`
3. Run development server: `npm run dev`

### Device Testing (HTTPS)
Use Cloudflare tunnels for device testing:
```bash
cloudflared tunnel --url http://localhost:5173
```

## Disclaimer
This is a reflective/educational tool; not medical, legal, or financial advice. Astrology is a belief-based framework.
