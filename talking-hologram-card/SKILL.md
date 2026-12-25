---
name: talking-hologram-card
description: Builds a talking hologram business card - scan a QR code on a printed card and a 3D page opens where the person rises out of the card and introduces themselves in their own voice, with call, website, social and save-contact buttons. Use whenever someone wants a talking, hologram, 3D, AR-style, video or interactive business card, an NFC or QR card that "comes alive", a digital card with their avatar or voice, or says کارت ویزیت هولوگرامی, کارت ویزیت سخنگو, کارت ویزیت زنده or کارت ویزیت سه‌بعدی, even if they only share a reel of such a card and ask for the same.
---

# Talking hologram business card

Result: a static web page (any host, no outside service), a print-ready PDF card with a QR code, and optionally a promo reel. Everything personal lives in one `config.json`; the scripts do the rest. Persian (RTL) and English both work.

Talk to the person in their language and in plain words. Many are not technical, so take one step at a time and show each result before the next.

## Before starting

Collect: name, one-line role, up to 4 services, up to 3 contact links, a photo or character sheet, a 15-25 second voice recording, colours, and where the page will live. Ask only for what is missing.

- **Face and voice**: use only the person's own, or those of someone who agreed. A card that speaks as someone else is impersonation.
- **Cost**: image and video generators charge credits. State the exact cost and wait for a yes before every paid generation, retries included. Pick the cheapest model that accepts a reference image and an audio file. Steps 1, 4, 5, 6 and 7 cost nothing.
- **Secrets**: never ask for a password or token in the chat. Use a connector, or let the person do that step.

Setup: `pip install -r requirements.txt`, plus ffmpeg and Google Chrome (`CHROME_PATH` if it is not found; `make_print.py` also takes `--chrome`). Run scripts from the person's working folder, not inside the skill.

## 1. Script and voice

Write about 45-60 spoken words: who I am, the problem I solve, the services in the same order as the config, "my number is right below, save it", closing line. Let the person record it on a phone in a quiet room.

```
python scripts/clean_voice.py recording.m4a voice.wav
```

It prints when each phrase starts and ends. Match those to the script lines to fill `subtitles` and each service's `at` in the config. Let the person hear the result before paying for video.

## 2. Character

If there is no full-body image, make a character sheet, then one keyframe: full body, shoes visible, pure black background. Prompts are in `references/prompts.md`. The person approves the likeness before the video.

## 3. Talking video (paid)

Give the keyframe and `voice.wav` to an image-plus-audio-to-video model. The prompt is in `references/prompts.md`. Check before moving on: whole body in frame throughout, background stays black, camera never moves, clip at least as long as the voice.

## 4. Hologram clip

```
python scripts/make_video.py generated.mp4 voice.wav card.mp4 --model rvm.onnx --align --portrait portrait.png
```

The model's download address is in the script header. The script frames the body, cuts it out, and puts the clean voice back. Use `--align` when the generator re-timed the speech, which is common; it needs the generated clip to contain its own audio. A reported speed far outside 0.5-2 in the middle of speech usually means the generator changed the words: watch that moment.

## 5. Page

Copy `assets/config.example.json`, fill it in, then:

```
python scripts/build_site.py config.json card.mp4 site/
python scripts/check_site.py site/
```

Look at every `shot-*.png` yourself; a passing check does not mean it looks good. Themes: `ember`, `gold`, `ocean`, `emerald`, `violet`, or `{"accent": "#FF7A2B", "ground": "#0b0504"}`. Icons are listed in `scripts/common.py`. Any interface text can be replaced through `"text"` in the config.

## 6. Hosting

Read `references/hosting.md`. Prefer the person's own domain, for example `card.theirname.com`: the QR code is printed, so its address has to outlive any tool or subscription. Then run `check_site.py https://card.theirname.com`, and have the person open it on their own phone with sound.

## 7. Printed card

Only once the final address works on a real phone:

```
python scripts/make_print.py config.json portrait.png print/ --share site/assets/share.jpg
```

It makes a two-page 85x55 mm PDF with 3 mm bleed and stops if the QR code does not read back correctly. Fix any overlap warning by shortening text. The PDF is RGB: tell the person to ask the print shop for a proof, since glowing colours print duller. Upload the site again, because it now has `share.jpg`, the picture shown when the link is sent in a chat.

For an NFC card, write the same address to the tag with any NFC app; keep the QR code for phones without NFC.

## 8. Promo reel (optional)

Read `references/reel.md`.

## Lessons already paid for

- **Sound needs a tap.** Phones block audio until the visitor presses something, so the page opens with one big button. Do not try to autoplay.
- **iPhone and simple hosts.** Safari refuses to stream from hosts without byte ranges, so the page loads the whole clip first. Keep it under about 4 MB.
- **Stutter** comes from sudden changes in playback speed, not low frame rate. `make_video.py` smooths them.
- **Tinted or pinkish background** came from stacked transparent gradients. The background is one baked image; keep it that way.
- **Old video after an update** is the phone's cache. Each build gives the clip a new address.
- **A person who looks pasted on** usually has cropped feet or a grey background in the source clip.

Say plainly what was only simulated and what was tried on a real phone.
