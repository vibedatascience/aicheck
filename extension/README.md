# aicheck for LinkedIn (Chrome extension)

Adds a badge to each LinkedIn feed post: likely AI / can't tell / likely human, scored by your aicheck server (Open Pangram int8 on Render).

Install: chrome://extensions > Developer mode on > Load unpacked > pick this folder. Click the extension icon > Settings > paste the server password > Save > Test. Reload LinkedIn.

- 75+ words: normal badge. 40-74 words: dashed "low confidence" badge. Under 40: grey "short".
- Posts are scored as they come near the screen, one at a time (about 2 s each), cached by text.
- Popup: share of posts read as likely AI on the page, and the 5 most AI-sounding posts (click to jump).
- Post text goes only to the server set in Settings. Personal, non-commercial use (model license CC BY-NC-SA 4.0).
- Selectors (Nov 2026 LinkedIn): posts `[role="listitem"][componentkey]`, text `[data-testid="expandable-text-box"]`, with fallbacks for the older `.feed-shared-update-v2` layout. If the popup says "No posts found", LinkedIn changed its markup.
