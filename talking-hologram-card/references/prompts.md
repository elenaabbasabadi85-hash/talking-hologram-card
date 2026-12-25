# Prompts

Replace the parts in [brackets]. Attach the person's photo or sheet as the reference image each time.

## Character sheet

> Character sheet of the person in the reference photo. Keep the exact face, age, skin and hair. Four full-body views side by side: front, three-quarter, side, back, plus two head close-ups: calm and smiling. Outfit: [fitted navy suit, white shirt, simple heels], neat and professional. Natural proportions, realistic skin, even studio light, plain light background. No text, no logo.

## Keyframe on black

> Full-body front photo of the same person, standing, both shoes fully visible, small gap above the head and below the feet. Hands relaxed in front. Warm, confident look at the camera. Same outfit as the reference. Pure black #000000 background, no floor, no shadow, no reflection. Soft key light with a thin [orange] rim light so dark clothes separate from the black. Vertical 9:16, realistic photo.

A dark outfit on black needs that rim light, otherwise the cut-out loses its edges.

## Talking video

Inputs: the keyframe as image reference, `voice.wav` as audio reference.

> The person in the image speaks to the camera. Lips match the attached audio exactly, word for word, in [Persian]. Friendly and confident, small natural hand gestures, gentle head movement, normal blinking. Locked camera: no zoom, no pan, no cut. Whole body and both shoes stay in frame the whole time. Background stays pure black. Face, hair and outfit do not change. No music, no text, no extra objects.

Settings: vertical, at least as long as the voice, 720p is enough because the page shows the person about 390 px wide. Start with the cheapest model that accepts audio.

If the result is wrong, change one thing, state the cost again, and wait for a yes.
