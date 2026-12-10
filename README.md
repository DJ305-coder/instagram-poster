# Instagram auto poster (@programmerfriend)

3 posts/day, fully free, runs on GitHub Actions.

## Setup
1. Create a **PUBLIC** GitHub repo, push this folder to it (branch `main`).
2. Repo > Settings > Secrets and variables > Actions > add:
   - `IG_USER_ID`      (Instagram Business account id)
   - `IG_ACCESS_TOKEN` (long-lived token with instagram_basic + instagram_content_publish)
3. Actions tab > "Instagram daily posts" > Run workflow (test once).
4. Done. It posts at 9:00, 13:00, 19:00 IST.

## Add more content
Edit `content.json` (title, lang, code, caption, hashtags). 12 tips = 4 days.
Keep code lines under ~40 chars and max ~10 lines.

## Local test
pip install -r requirements.txt && python main.py generate
