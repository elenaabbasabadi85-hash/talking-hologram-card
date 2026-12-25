<div dir="rtl">

# کارت ویزیت هولوگرامی سخنگو

یک اسکیل برای Claude: کد روی کارت رو اسکن می‌کنی، صاحب کارت از روی کارت بلند می‌شه و با صدای خودش خودش رو معرفی می‌کنه. زیرش هم دکمه تماس، سایت، شبکه اجتماعی و ذخیره مخاطب هست.

### چی تحویل می‌گیری
- صفحه وب سه‌بعدی، فارسی یا انگلیسی، روی دامنه خودت
- فایل چاپ کارت (۸۵×۵۵ میلی‌متر) با QR
- پرامپت‌های آماده برای کاراکتر و ویدیو
- نقشه ساخت ریلز معرفی

### نصب
**در Claude:** فایل `talking-hologram-card.skill` رو از همین صفحه گیت‌هاب بگیر و در قسمت Skills آپلود کن. اجرای کد باید فعال باشه.

**در Claude Code:** پوشه `talking-hologram-card` رو در `~/.claude/skills/` بذار.

### شروع
به Claude بگو:

> با اسکیل talking-hologram-card برام کارت ویزیت هولوگرامی بساز. عکس و صدام رو هم می‌فرستم.

### چی لازم داری
- یک عکس واضح و ۱۵ تا ۲۵ ثانیه صدای خودت
- یک ابزار ساخت ویدیو که عکس و صدا بگیره، مثل Higgsfield. **این بخش هزینه داره**؛ Claude قبل از ساخت، هزینه رو می‌گه و منتظر تاییدت می‌مونه.
- یک دامنه و هاست؛ هاست معمولی ایرانی هم کافیه. راهنماش در `references/hosting.md` هست

فقط از چهره و صدای خودت، یا کسی که اجازه داده، استفاده کن.

</div>

---

# Talking hologram business card

A skill for Claude. Scan the code on a printed card and its owner rises from the card and introduces themselves in their own voice, above buttons for calling, visiting and saving the contact.

**You get:** a 3D web page (Persian or English) on your own domain, a print-ready 85x55 mm PDF with a QR code, ready prompts for the character and video, and a plan for a promo reel.

**Install:** in Claude, download `talking-hologram-card.skill` from this repository and upload it under Skills, with code execution on. In Claude Code, put the `talking-hologram-card` folder in `~/.claude/skills/`.

**Start:** "Use the talking-hologram-card skill to make my business card. I'll send my photo and voice."

**You need:** a clear photo, 15-25 seconds of your voice, an image-plus-audio-to-video tool such as Higgsfield (paid; Claude states the cost and waits for your OK), and a host or domain. Use only your own face and voice, or those of someone who agreed.

## Credits

Made by [Elena Abbasabadi](https://elenaabbasabadi.ir) with Claude. [See a live card](https://card.elenaabbasabadi.ir). Idea inspired by a reel from tessa.fairbrook on Instagram.

Code: MIT. Fonts Lalezar and Vazirmatn: SIL Open Font License, see `talking-hologram-card/assets/fonts/OFL.txt`. The Robust Video Matting model is GPL-3.0; you download it separately and it is not included here.
