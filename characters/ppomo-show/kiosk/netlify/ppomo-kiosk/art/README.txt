2D Ppomo illustrations (drawn by the artist; background cut out + white rim). Transparent PNG:
ppomo-career.png  ppomo-social.png  ppomo-ai.png     ppomo-travel.png
ppomo-love.png    ppomo-stocks.png
Each one is the icon on its FOMO tile and sits on the bottom-right corner of the photo on that FOMO's card. A missing file falls back to the emoji.

ppomo-logo.png is already included for the compact top marquee and photocard footer.

bg-kit/ is the portrait background: the artist's SVG + CSS kit (sizes changed to screen shares, so 4K looks the same as 1080x1920).
ppomo-bg.webp is the artist's original, kept for reference (no longer loaded).

QR codes on the card screen: photo card (Cloudinary), Instagram (?ig=...), survey (?survey=...).
Photo card + Instagram are built in (cloud igi4cpam, preset ppomo_cards, @ppomoisreal); the address only needs ?survey=....
The QR maker is in lib/qrcode.js, so it works even if the CDN is blocked. Press D on a failed card to see why the upload failed.

card.html is the page the photo QR opens: the card, Save, then the survey (?s=) and Instagram.
Put the survey link in the kiosk address (?survey=...) or in DEFAULT_SURVEY inside card.html.
