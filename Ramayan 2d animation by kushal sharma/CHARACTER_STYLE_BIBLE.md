# Universal Character Style Bible — Ramayan 2D Animation by Kushal Sharma

## 1. Core Visual Language (Animated-Series Standard)
- **Aesthetic:** Stylized 2D storybook-anime cutout puppet animation.
- **Proportions:** ~5.5–6 heads tall; slightly expressive head-to-body ratio for clear mobile readability and emotional acting.
- **Outlines:** Clean, delicate dark-umber ink (`#3A241B`, ~2.4px at 1.0 scale), round caps/joins—never harsh thick pure black.
- **Color & Soft Cel-Shading:** Warm linear/radial gradients on skin, robes, and hair paired with a single soft shadow crescent and subtle warm rim-light on the illuminated side.
- **Articulated Cutout Joints:** Subtle rounded joint caps at shoulders, elbows, hips, and knees so limbs bend organically across walking, flying, kneeling, and fighting poses.

## 2. Face, Eyes & Expressions
- **Eyes:** Large expressive almond-oval eyes with upper lash curve, colored/dark iris, deep pupil, and crisp white specular highlight glint.
- **Brows & Mouth:** Expressive curved brows carrying emotion (`calm`, `sad`, `determined`, `angry`, `surprised`, `warm`) + animated mouth shapes (`closed`, `smile`, `sad`, `open`, `talk`).
- **Live Motion:** Natural 0.14s blinks every 3–4s, subtle pupil gaze shifts, breathing torso scale (`1 + sin(t*2.2)*0.012`), and gentle head sway.

## 3. Character Identity & Multi-Genre Universality
Every character shares the same rendering language while maintaining a **unique silhouette, facial structure, hairstyle/headgear, costume, palette, and props**:
- **Mythology / Ramayan:** `rama` (teal-blue skin, jata/mukut, bow & quiver, saffron/gold dhoti), `lakshman` (warm fair-tan skin, jata/mukut, copper-saffron dhoti, bow), `hanuman` (golden-tan vanara features, curved tail, ornate mukut, crimson dhoti, gada), `ravana` (imposing broad build, dark bronze skin, 10-head/grand crown motif, dark-gold armor & sword), `sita` (graceful proportions, expressive lashes, gold-bordered crimson/yellow saree, floral/gold ornaments).
- **Universal Genres:** The same `CharacterSpec` dataclass adapts cleanly to **Historical** (turbans, armor, tunics), **Panchatantra / Children's** (expressive storybook humans/animals), **Fantasy** (cloaks, staves, robes), **Motivational / Modern** (jackets, shirts, casual wear).
