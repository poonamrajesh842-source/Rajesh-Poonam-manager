# Facebook AI Manager — Starter Web App

यह एक वास्तविक Flask web app starter है, Claude Skill ZIP नहीं। इसमें निजी उपयोग के लिए password gate, Dashboard, Facebook post drafts, Reel project tracker और integration settings शामिल हैं।

## अभी क्या काम करता है
- Login gate (`APP_PASSWORD`)
- Post drafts को SQLite में save करना
- Reel script/project को save करना
- Voice/video की प्रगति अलग-अलग track करना
- `/health` health-check endpoint
- Render Blueprint (`render.yaml`)

## अभी क्या जुड़ा नहीं है
- कोई AI text-generation API नहीं
- Hindi text-to-speech / voice generation नहीं
- Video generation, editing या MP4 export नहीं
- Facebook publishing या account login नहीं

Settings पेज पर दिखने वाले environment variable indicators केवल configuration presence बताते हैं; वे integrations को सक्रिय नहीं करते। वास्तविक integrations के लिए provider-specific API implementation और permissions की अलग जाँच होगी।

## Local run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
`APP_PASSWORD` और `SECRET_KEY` environment variables सेट करें, फिर:
```bash
python app.py
```
Open `http://127.0.0.1:5000`.

## Render deploy
1. ZIP extract करें और पूरी `facebook-ai-manager` directory GitHub repository में upload करें।
2. Render में **New → Blueprint** चुनकर repository connect करें (या Web Service manually बनाएँ)।
3. Manual Web Service values:
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app --bind 0.0.0.0:$PORT`
4. Environment में `APP_PASSWORD` का मजबूत पासवर्ड सेट करें। `SECRET_KEY` भी अनिवार्य है।
5. Deploy के बाद `/health` खोलकर `{"status":"ok"}` देखें।

## Data persistence warning
Starter SQLite database ऐप के local filesystem में बनाता है। Render के ephemeral filesystem पर redeploy/restart के बाद यह data स्थायी नहीं माना जा सकता। वास्तविक उपयोग से पहले persistent disk या managed PostgreSQL जोड़ना होगा। सार्वजनिक इंटरनेट पर इस्तेमाल करने से पहले यह कदम पूरा करें।

## Facebook API note
इस starter में Facebook publishing शामिल नहीं है। Meta Graph API की उपलब्ध publishing सुविधाएँ Page-based हो सकती हैं; personal-profile publishing को उपलब्ध मानकर नहीं चला गया है। केवल अधिकृत और समर्थित API flow जोड़ें। कभी भी Facebook password, OTP, session cookie या access token चैट में साझा न करें।

## Safety / status labels
किसी पोस्ट को ऐप में `Published` चुनना केवल स्थानीय tracking label बदलता है; इससे Facebook पर पोस्ट नहीं जाती।
