
# POCI: JALAN PULANG
## Game Design, Art Direction & UI/UX Brief

## 1. Design Vision

Buat identitas visual game mobile 2D platformer
yang menggabungkan karakter pocong chibi dengan
dunia fantasi mistis khas Indonesia.

Game harus terasa:

- Cute.
- Playful.
- Magical.
- Mysterious.
- Cozy.
- Atmospheric.
- Expressive.
- Adventurous.
- Polished.

Hindari visual horror realistis, gore,
jump scare, dan atmosfer yang terlalu menyeramkan.

Target visual adalah cute spooky fantasy adventure
dengan kualitas polished indie game.

## 2. Visual Direction

### Art Style

- Stylized 2D illustration.
- Chibi character proportions.
- Hand-drawn environment.
- Soft cel shading.
- Rounded silhouette.
- Expressive character animation.
- Layered environment.
- Atmospheric lighting.
- Soft glow.
- Subtle texture.
- Parallax background.
- Organic platform shapes.

Gunakan original visual identity.

Referensi kualitas dan karakteristik visual:

- Ori: atmospheric environment.
- Hollow Knight: environment depth.
- Rayman Legends: expressive animation.
- Kirby: approachable character design.
- Super Mario: platform readability.

Jangan menyalin karakter, asset, environment,
atau identitas visual dari game referensi.

## 3. Design Principles

### Character First

Poci harus menjadi fokus utama visual.

Karakter selalu mudah terlihat meskipun
environment memiliki banyak detail.

### Gameplay Readability

Pemain harus dapat membedakan:

- Walkable platform.
- Decorative environment.
- Dangerous object.
- Enemy.
- Collectible.
- Interactable object.
- Hidden passage.

### Less Interface, More World

HUD minimal dan tidak mendominasi gameplay.

Gunakan contextual UI ketika dibutuhkan.

### Cohesive Art Direction

Seluruh karakter, environment, menu, icon,
particle, dan typography harus terlihat
berasal dari dunia permainan yang sama.

### Expressive Feedback

Setiap interaksi memberikan feedback melalui:

- Animation.
- Sound.
- Particle.
- Scale.
- Color.
- Optional haptic feedback.

## 4. Main Character Design

### Character Name

Poci

### Character Concept

Pocong kecil yang polos, lucu, sedikit penakut,
tetapi memiliki rasa ingin tahu yang tinggi.

### Character Proportion

- Super deformed chibi.
- Head approximately 45% dari total tinggi.
- Small rounded body.
- No visible arms.
- No visible legs.
- Short upper cloth knot.
- Small lower cloth knot.
- Soft cloth folds.
- Large expressive eyes.
- Small mouth.
- Subtle cheek blush.
- Rounded silhouette.

### Character Movement

Poci bergerak dengan melompat.

Jangan membuat animasi berjalan seperti manusia.

Movement harus terasa:

- Elastic.
- Bouncy.
- Soft.
- Lightweight.
- Responsive.
- Slightly clumsy.

### Character Personality

- Curious.
- Friendly.
- Brave when necessary.
- Easily surprised.
- Innocent.
- Expressive.
- Occasionally mischievous.

### Default Character Palette

- Main shroud: #F5F2E8
- Cloth shadow: #D5D5DF
- Cloth highlight: #FFFFFF
- Face: #C5C8D8
- Eye: #29263C
- Cheek blush: #F1A5B6
- Spirit glow: #A6EDE2

Gunakan outline gelap berwarna ungu atau biru,
bukan outline hitam pekat yang terlalu keras.

## 5. Character Animation

Gunakan squash and stretch sebagai karakteristik
utama animasi Poci.

### Required Animation

- Idle.
- Idle blink.
- Idle curious.
- Idle sleeping.
- Hop anticipation.
- Hop movement.
- Jump.
- Double jump.
- Fall.
- Landing.
- Charged jump.
- Ghost dash.
- Ground slam.
- Spirit phase.
- Hurt.
- Knockback.
- Death.
- Respawn.
- Victory.
- Interaction.
- Surprise.
- Fear.
- Happy.

### Animation Behavior

Idle:
- Subtle breathing.
- Occasional blink.
- Gentle body movement.
- Cloth knot movement.

Jump:
- Compress sebelum melompat.
- Stretch ketika bergerak ke atas.
- Cloth knot mengikuti momentum.
- Body tilt mengikuti arah gerakan.

Landing:
- Brief squash.
- Small dust particle.
- Quick recovery.

Dash:
- Elongated silhouette.
- Spiritual trail.
- Directional particles.

Hurt:
- Brief visual flash.
- Surprised expression.
- Short knockback animation.

Victory:
- Multiple happy hops.
- Sparkle particles.
- Happy facial expression.

Animation tidak boleh menunda respons input.

Pisahkan visual squash and stretch dari collision shape.

## 6. Enemy Art Direction

Semua enemy menggunakan pendekatan chibi
dan cute spooky.

### Tuyul

- Small mischievous creature.
- Rounded head.
- Expressive eyes.
- Small body.
- Playful running animation.
- Green or teal accent.

### Kuntilanak

- Floating chibi ghost.
- Long stylized hair.
- White dress.
- Purple shadow.
- Cute intimidating expression.

### Genderuwo

- Large rounded body.
- Thick stylized fur.
- Small glowing eyes.
- Heavy movement.
- Warm dark brown palette.

### Bayangan Arwah

- Shadow-like body.
- Rounded silhouette.
- Glowing eyes.
- Purple mist.
- Elastic movement.

### Boss Characters

- Larger silhouette.
- Distinctive visual identity.
- Clear attack anticipation.
- Strong expression.
- Unique visual effects.

Enemy harus memiliki bentuk yang dapat dikenali
tanpa bergantung pada warna saja.

## 7. Environment Art Direction

Environment menggunakan layered composition.

### Background Layers

1. Far sky.
2. Distant landscape.
3. Background environment.
4. Midground environment.
5. Gameplay layer.
6. Foreground decorations.
7. Atmospheric effects.

Gunakan parallax dengan kecepatan berbeda
untuk menciptakan kedalaman.

Foreground tidak boleh menutupi karakter
atau gameplay-critical objects.

## 8. World Visual Identity

### World 1: Kampung Sunyi

Theme:
- Kampung tradisional Indonesia saat malam hari.

Environment:
- Rumah kayu.
- Genteng.
- Lampu minyak.
- Jalan tanah.
- Pohon pisang.
- Jembatan bambu.
- Sawah.
- Sumur tua.

Color:
- Midnight blue.
- Muted green.
- Warm amber.
- Soft lavender.

Mood:
- Cozy, mysterious, welcoming.

### World 2: Hutan Bambu

Environment:
- Bambu tinggi.
- Lumut.
- Batu.
- Sungai kecil.
- Kunang-kunang.
- Jamur bercahaya.
- Kabut tipis.

Color:
- Emerald.
- Deep teal.
- Moss green.
- Moonlight blue.

Mood:
- Magical, calm, adventurous.

### World 3: Pemakaman Tua

Environment:
- Batu nisan.
- Pohon kamboja.
- Lentera.
- Kabut.
- Bunga liar.
- Jalan batu.
- Spiritual wisps.

Color:
- Muted purple.
- Dark navy.
- Silver.
- Soft cyan.

Mood:
- Quiet, mysterious, emotional.

### World 4: Candi Terlarang

Environment:
- Candi batu.
- Relief.
- Pilar.
- Tanaman merambat.
- Ancient mechanism.
- Spiritual symbols.
- Ruined platforms.

Color:
- Warm sandstone.
- Dark moss.
- Antique gold.
- Deep turquoise.

Mood:
- Ancient, majestic, adventurous.

### World 5: Alam Arwah

Environment:
- Floating islands.
- Spiritual waterfalls.
- Crystal formations.
- Glowing portals.
- Celestial sky.
- Floating lanterns.
- Magical clouds.

Color:
- Violet.
- Indigo.
- Cyan.
- Pale gold.

Mood:
- Ethereal, emotional, magical.

## 9. Global Design System

### Core Color Palette

- Background Dark: #171A2C
- Background Secondary: #252940
- Surface: #30354C
- Surface Elevated: #3C4059
- Primary Spirit: #A6EDE2
- Secondary Lavender: #BAA4EB
- Accent Gold: #F4CE85
- Accent Pink: #EDA6BF
- Text Primary: #F7F4EE
- Text Secondary: #B3B6CA
- Success: #91D6AD
- Danger: #EF8D9D

### Color Usage

Spirit Cyan:
- Primary action.
- Spiritual ability.
- Checkpoint.
- Interactive magical object.

Gold:
- Reward.
- Collectible.
- Achievement.

Lavender:
- Secondary action.
- Decorative element.
- Cosmetic.

Pink:
- Health.
- Damage indication.
- Character emotion.

Red harus digunakan secara terbatas
untuk warning dan dangerous objects.

## 10. Typography

Gunakan typography yang playful tetapi readable.

### Recommended Direction

- Heading: rounded display typeface.
- Body: friendly rounded sans-serif.
- Numeric: clean rounded typeface.
- Dialogue: readable sans-serif.

### Font References

- Fredoka.
- Baloo 2.
- Nunito.

Pastikan font memiliki lisensi yang sesuai
untuk distribusi game.

### Typography Hierarchy

- Game logo.
- Screen title.
- Section title.
- Button label.
- Body text.
- Caption.
- Numeric HUD.

Hindari penggunaan terlalu banyak font.

Gunakan maksimal dua font families.

## 11. UI Component Style

UI menggunakan organic rounded fantasy style.

### Components

- Primary button.
- Secondary button.
- Icon button.
- Toggle.
- Slider.
- Modal.
- Tooltip.
- Notification.
- Reward card.
- Level card.
- World node.
- Progress indicator.
- Health indicator.
- Ability indicator.
- Dialogue box.
- Inventory item.
- Cosmetic preview.

### Visual Properties

- Rounded corner.
- Soft shadow.
- Subtle gradient.
- Slightly raised surface.
- Organic border details.
- Soft inner highlight.
- Minimal glow.

Jangan membuat seluruh UI seperti dashboard web.

UI harus terasa seperti bagian dari dunia game,
bukan kumpulan generic application components.

## 12. Button Design

### Primary Button

- Large rounded shape.
- Spirit cyan atau warm gold.
- Clear readable label.
- Soft shadow.
- Slight depth.
- Pressed animation.

### Secondary Button

- Muted purple surface.
- Subtle border.
- Smaller emphasis.

### Icon Button

- Circular atau rounded organic shape.
- Minimal decoration.
- Clear icon silhouette.
- Adequate touch area.

### Button Interaction

Default:
- Gentle elevation.

Pressed:
- Scale down sekitar 5%.
- Reduce elevation.
- Play soft click sound.

Released:
- Smooth spring animation.

Disabled:
- Muted color.
- No glow.
- Clear unavailable state.

## 13. Splash Screen

### Composition

- Dark atmospheric background.
- Studio logo.
- Small animated spiritual particle.
- Fade in.
- Fade out.

Splash screen harus singkat.

Hindari splash screen yang terlalu panjang
atau tidak dapat dilewati tanpa alasan teknis.

## 14. Main Menu

### Visual Concept

Poci berada di tengah environment malam hari.

Gunakan animated environment sebagai background,
bukan static image jika performance memungkinkan.

### Layout

Top Left:
- Game logo.

Top Right:
- Settings button.

Center:
- Poci character.
- Animated environment.
- Floating spirits.

Bottom Center:
- Continue / Play button.
- Adventure button jika diperlukan.
- Wardrobe button.

Bottom Corner:
- Version information.

### Background Animation

- Poci idle movement.
- Floating particles.
- Fireflies.
- Moving fog.
- Grass movement.
- Slow cloud movement.
- Subtle parallax.

Primary Play button harus menjadi elemen UI
yang paling mudah ditemukan.

## 15. World Map

Gunakan illustrated world map.

Jangan gunakan world selection berupa
generic rectangular card grid.

### Layout

- Panoramic illustrated environment.
- Connected world locations.
- Curved adventure path.
- Animated current location.
- Poci sebagai map marker.

### World States

Unlocked:
- Full color.
- Interactive.

Current:
- Soft spiritual glow.
- Poci marker.

Locked:
- Reduced saturation.
- Mist overlay.
- Small lock icon.

Completed:
- Golden accent.
- Completion marker.

### Interaction

- Horizontal pan.
- Smooth camera transition.
- Tap world to enter.
- Optional zoom jika dibutuhkan.
- Auto-focus current world.

## 16. Level Selection

Gunakan level nodes yang mengikuti jalur petualangan.

### Level Node

Menampilkan:

- Level number.
- Completion state.
- Star rating.
- Secret collectible indicator.

### Special Node

- Boss arena.
- Secret level.
- Challenge level.

### Current Level

- Animated glow.
- Small bouncing Poci marker.

### Level Preview

Ketika level dipilih, tampilkan:

- Level name.
- Environment preview.
- Collected stars.
- Collectible progress.
- Best time.
- Play button.

Gunakan compact preview panel.

Hindari modal besar yang menutupi seluruh map
tanpa alasan.

## 17. Gameplay Screen

Gameplay menggunakan landscape fullscreen.

### HUD Layout

Top Left:
- Health hearts.
- Spirit energy counter.
- Meter Sukma di bawah hati. Gunakan bentuk tetes cyan dan penanda
  biaya pemulihan. Pertahankan ikon dan angka Spirit Energy untuk mata uang.

Top Center:
- Contextual objective.
- Boss health bar ketika boss encounter.

Top Right:
- Pause button.

Bottom Left:
- Move left.
- Move right.

Bottom Right:
- Primary jump button.
- Secondary ability button.
- Contextual interaction.

### HUD Rules

- Minimal.
- No large solid background panel.
- No unnecessary borders.
- No permanent text labels pada control buttons.
- Avoid covering important gameplay areas.
- Smooth appearance and disappearance.
- Maintain contrast against environment.
- Respect device safe areas.

### Petunjuk kemampuan

- **Poci Pogo** memberi tanda pantul pada target aman. Saat kontak,
  tubuh Poci memipih sesaat lalu meregang mengikuti arah pantulan.
- **Tali Kafan** menyorot satu pengait yang bisa dicapai. Garis pendek
  menunjukkan arah tarikan sebelum pemain menekan tombol.
- **Lepas Sukma** menyisakan tubuh dengan simpul redup. Tampilkan
  lingkaran waktu di sekitar roh dan penunjuk arah ke tubuh.
- **Dua Alam** membedakan jalur aktif lewat siluet utuh dan jalur
  nonaktif lewat garis putus-putus agar tetap terbaca tanpa warna.
- **Buka Ikatan** menampilkan kain yang terurai, mata cyan dan
  indikator durasi. Jaga agar efek tidak menutupi serangan boss.

### Jimat di checkpoint

Tampilkan slot terpakai, kapasitas, ikon, biaya slot dan efek jimat.
Pemain dapat memasang atau melepas jimat dan melihat perubahan slot
sebelum mengonfirmasi. Jika kapasitas kurang, pertahankan susunan lama
dan tampilkan jumlah slot yang dibutuhkan.

## 18. Mobile Control Design

### Movement Controls

Gunakan dua directional buttons.

Style:
- Rounded.
- Semi-transparent.
- Soft border.
- Large directional icons.
- Pressed feedback.

### Jump Button

Jump merupakan primary gameplay action.

- Largest action button.
- Distinctive jump icon.
- Spirit cyan accent.
- Clear pressed state.
- Optional charge indicator.
- Tahan saat mendarat di target Pogo untuk memantul lebih tinggi.

### Ability Button

- Smaller than jump button.
- Positioned near jump button.
- Displays active ability icon.
- Cooldown visualization.
- Clear unavailable state.
- Di Phase 2, ketuk untuk Lesat Sukma dan tahan saat di tanah untuk
  memulihkan satu hati. Tampilkan progres pemulihan. Setelah ambang
  tahan terlewati, melepas tombol tidak memicu dash.

### Contextual Button

Muncul hanya ketika Poci berada dekat:

- NPC.
- Door.
- Switch.
- Portal.
- Interactable object.
- Pengait Tali Kafan, titik Lepas Sukma dan titik perpindahan Dua Alam.

Saat mengendalikan roh, sediakan aksi kembali ke tubuh setiap saat.

### Control Requirements

- Support thumb reach.
- Support adjustable size.
- Support adjustable opacity.
- Support left-handed mode.
- Avoid accidental touch overlap.
- Support simultaneous button presses.
- Adapt to various mobile aspect ratios.

## 19. Health Indicator

Health menggunakan heart-shaped spirit icons.

### Full Health

- Filled heart.
- Soft glow.
- Subtle idle movement.

### Lost Health

- Empty heart.
- Reduced color.
- Short damage animation.

### Low Health

- Gentle pulse.
- Optional subtle warning sound.

Hindari flashing cepat atau efek berlebihan.

## 20. Collectible Visual Design

### Spirit Energy

- Small floating flame.
- Warm gold or cyan.
- Gentle glow.
- Small idle motion.

### Lantern Fragment

- Larger crystal-like spiritual object.
- Stronger glow.
- Distinct visual effect.

### Memory Fragment

- Floating translucent object.
- Lavender particles.
- Soft circular aura.

### Collection Animation

- Object contracts.
- Small particle burst.
- Counter updates.
- Optional energy trail toward HUD.

Collection feedback harus cepat dan satisfying.

## 21. Dialogue System UI

Gunakan visual novel-inspired compact dialogue.

### Layout

- Character portrait.
- Character name.
- Dialogue text.
- Continue indicator.
- Skip button jika memungkinkan.

### Visual Style

- Rounded organic speech panel.
- Semi-transparent dark surface.
- Soft border.
- Character-specific accent.

### Behavior

- Optional typewriter effect.
- Tap to reveal full dialogue.
- Tap again to continue.
- Support automatic advance.
- Support localization.
- Keep text highly readable.

Dialogue tidak boleh terlalu sering
mengganggu gameplay.

## 22. Pause Menu

Tampilkan overlay yang mempertahankan
konteks environment di belakang.

### Content

- Resume.
- Restart Level.
- Settings.
- Return to Map.

### Visual

- Dimmed gameplay background.
- Optional lightweight blur.
- Poci sleeping atau sitting-like idle pose.
- Compact central menu.

Restart dan Return to Map memerlukan confirmation
jika terdapat progress yang akan hilang.

## 23. Level Complete Screen

Buat rewarding completion experience.

### Composition

- Poci happy animation.
- Three-star result.
- Spirit particle celebration.
- Completion statistics.

### Statistics

- Spirit energy collected.
- Secret collectibles.
- Completion time.
- Best time indicator.

### Actions

- Next Level: primary.
- Replay: secondary.
- Return to Map: tertiary.

Gunakan staggered reveal yang singkat.

Pemain dapat mempercepat animasi reward
dengan tap pada layar.

## 24. Death and Respawn Screen

Jangan gunakan game over screen yang menyeramkan.

### Animation

- Poci berubah menjadi kumpulan spirit particles.
- Screen fade.
- Poci muncul kembali pada checkpoint.

Optional messages:

- "Coba lagi!"
- "Poci belum menyerah!"
- "Sedikit lagi!"

Hindari terlalu banyak popup.

Respawn harus cepat agar flow gameplay
tidak terganggu.

## 25. Wardrobe Screen

Buat character customization sebagai
pengalaman visual yang menyenangkan.

### Layout

Left:
- Large live Poci preview.
- Animated environment preview.

Right:
- Cosmetic categories.
- Cosmetic item grid.
- Item information.
- Equip / Unlock button.

### Categories

- Shroud.
- Expression.
- Knot.
- Aura.
- Jump Effect.
- Dash Effect.
- Lantern.

### Interaction

- Tap item to preview.
- Preview animation.
- Equip feedback.
- Clear locked state.
- Clear equipped state.

Cosmetic harus tetap mempertahankan
silhouette utama karakter Poci.

## 26. Settings Screen

Gunakan compact grouped settings.

### Audio

- Master volume.
- Music volume.
- Sound effects volume.
- Ambient volume.

### Controls

- Button size.
- Button opacity.
- Control layout.
- Haptic feedback.
- Gamepad settings jika tersedia.

### Display

- Frame rate.
- Visual effects quality.
- Screen shake.
- Reduced motion.

### General

- Language.
- Credits.
- Privacy information.
- Reset progress.

Gunakan live preview untuk control customization.

Jangan gunakan nested modal berlebihan.

## 27. Tutorial Design

Tutorial disampaikan melalui gameplay.

### Rules

- Introduce one mechanic at a time.
- Avoid long instruction paragraphs.
- Use animated visual guidance.
- Use contextual control highlight.
- Pause only when necessary.
- Allow tutorial replay.

### Example

Movement:
- Directional button highlights.
- Small animated directional indicator.

Jump:
- Jump button pulses gently.
- Nearby obstacle demonstrates its purpose.

Double Jump:
- Show simple visual jump trajectory.
- Provide safe practice area.

Tutorial harus menghilang setelah pemain
berhasil melakukan action.

## 28. Loading Screen

### Visual Concept

Poci melompat secara berulang
sambil membawa lentera.

### Elements

- Animated Poci.
- Minimal progress indicator.
- Short gameplay tip.
- Atmospheric background.

Gunakan actual loading progress jika tersedia.

Untuk loading singkat, gunakan transition
tanpa dedicated loading screen.

## 29. Scene Transition

Gunakan thematic transition.

### Transition Examples

- Spiritual mist.
- Floating lantern particles.
- Circular spirit portal.
- Soft fade.
- Poci hop transition.

Transition harus singkat,
konsisten, dan tidak menghambat navigation.

## 30. Visual Effects

### Movement Effects

- Dust puff.
- Landing particles.
- Jump trail.
- Cloth movement.

### Spiritual Effects

- Glow.
- Floating wisps.
- Magical rings.
- Ethereal particles.
- Dash trail.
- Portal distortion.

### Combat Effects

- Hit spark.
- Soft impact wave.
- Brief hit flash.
- Enemy spirit dissolution.

### Environmental Effects

- Fog.
- Fireflies.
- Falling leaves.
- Water ripple.
- Light rays.
- Ambient dust.
- Wind animation.

Visual effects tidak boleh mengurangi
gameplay readability.

## 31. Responsive Layout

### Base Design Resolution

- 1920 x 1080.
- Landscape 16:9.

### Supported Aspect Ratio

- 16:9.
- 18:9.
- 19.5:9.
- 20:9.
- Tablet landscape.

### Requirements

- Responsive Control nodes.
- Proper anchors and containers.
- Device safe areas.
- Notch awareness.
- Touch target minimal 48 dp
  atau ukuran fisik yang setara.
- Prevent UI overlap.
- Preserve gameplay visibility.
- Avoid unnecessary black bars.

Jangan mengandalkan absolute positioning
untuk seluruh UI.

Gameplay camera harus menyesuaikan aspect ratio
tanpa memberikan advantage yang berlebihan.

## 32. Asset Production Specification

### Character Assets

- Transparent PNG.
- Consistent pivot.
- Consistent character scale.
- Sprite atlas.
- Separate animation sequences.
- Source file retained.

### Environment Assets

- Modular tilesets.
- Seamless textures.
- Background layers.
- Foreground decorations.
- Platform variants.
- Environment props.

### UI Assets

- Scalable icons.
- Nine-patch compatible panels.
- Button states.
- Consistent icon stroke.
- Transparent backgrounds.
- Texture atlas where appropriate.

### Initial Asset Resolution

- Main character source: 512 x 512 px per pose.
- Small enemy source: 256 x 256 px per pose.
- Boss source: 1024 x 1024 px per pose.
- Tile grid: 64 x 64 px.
- UI icon source: 128 x 128 px.
- Background: 1920 x 1080 px atau lebih besar.

Nilai tersebut merupakan production baseline.
Runtime textures harus dioptimalkan sesuai
ukuran tampil dan memory budget.

## 33. Asset Naming Convention

Gunakan lowercase snake_case.

Examples:

char_poci_idle_01.png
char_poci_jump_01.png
char_poci_land_01.png
enemy_tuyul_patrol_01.png
enemy_kuntilanak_attack_01.png
env_village_house_01.png
env_bamboo_tree_01.png
tile_grass_platform_01.png
bg_village_far_01.png
ui_btn_primary_default.png
ui_icon_spirit_energy.png
vfx_spirit_dash_01.png
sfx_poci_jump_01.ogg
music_world_village.ogg

## 34. Motion Design Guidelines

### Micro Interaction

- 80–150 ms.

### Button Animation

- 100–200 ms.

### Panel Transition

- 200–300 ms.

### Screen Transition

- 250–500 ms.

### Reward Animation

- 500–1200 ms.

Gunakan:

- Ease out.
- Soft spring.
- Gentle bounce.
- Staggered entrance.

Hindari animasi berlebihan pada setiap elemen.

Gameplay input tidak boleh menunggu
UI animation selesai.

## 35. Design Deliverables

### Character

- Poci character concept sheet.
- Front view.
- Side view.
- Back view.
- Three-quarter view.
- Expression sheet.
- Animation sprite sheets.
- Cosmetic variations.

### Environment

- World concept art.
- World 1 tileset.
- Modular props.
- Parallax backgrounds.
- Hazard assets.
- Interactive objects.

### User Interface

- Game logo.
- App icon.
- Splash screen.
- Main menu.
- World map.
- Level selection.
- Gameplay HUD.
- Pause menu.
- Dialogue UI.
- Level complete.
- Wardrobe.
- Settings.
- Loading screen.
- Tutorial overlay.

### Visual System

- Color palette.
- Typography.
- Icon library.
- UI component library.
- Animation specification.
- Visual effects library.

## 36. Design Restrictions

DO NOT:

- Use generic SaaS dashboard UI.
- Use excessive glassmorphism.
- Use excessive neon effects.
- Use realistic horror imagery.
- Use gore or disturbing character details.
- Use overly complicated HUD.
- Use excessive gradients.
- Use large permanent UI panels in gameplay.
- Use inconsistent icon styles.
- Use inconsistent character proportions.
- Use excessive screen shake.
- Use unnecessary modal dialogs.
- Use copyrighted assets without permission.
- Use religious elements as objects of ridicule.

DO:

- Prioritize cute spooky identity.
- Maintain strong visual hierarchy.
- Maintain consistent character silhouette.
- Create atmospheric environments.
- Keep gameplay readable.
- Keep mobile controls ergonomic.
- Use expressive character animation.
- Make every screen feel cohesive.
- Respect Indonesian cultural context.
- Optimize visuals for mobile performance.

## 37. Design Acceptance Criteria

- Poci memiliki silhouette yang mudah dikenali.
- Poci terlihat lucu, bukan menyeramkan.
- Seluruh screen memiliki visual identity konsisten.
- Gameplay HUD tidak menutupi area penting.
- Controls nyaman digunakan dengan dua ibu jari.
- Player, enemy, platform, dan collectible
  dapat dibedakan dengan mudah.
- Semua UI memiliki interaction feedback.
- Environment memiliki visual depth.
- UI mendukung berbagai ukuran layar.
- Typography terbaca pada perangkat kecil.
- Animasi tidak mengganggu responsiveness.
- Asset dapat digunakan langsung dalam Godot.
- Hasil akhir terasa seperti polished indie game,
  bukan sekadar technical game prototype.

