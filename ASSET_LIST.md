
# POCI: JALAN PULANG
## Game Asset List & Production Specification

## 1. General Information

- Game: Poci: Jalan Pulang
- Engine: Godot 4
- Genre: 2D Side-Scrolling Platformer
- Platform: Android, iOS, Desktop
- Orientation: Landscape
- Art Style: Hand-drawn Chibi 2D
- Theme: Indonesian Cute Spooky Fantasy
- Base Resolution: 1920x1080
- Tile Size: 64x64 px

### Priority

- P0: Required for playable prototype.
- P1: Required for MVP.
- P2: Required for full release.
- P3: Optional additional content.

### General Asset Rules

- Gunakan aset original.
- Gunakan transparent background untuk sprite.
- Pertahankan konsistensi proporsi karakter.
- Pertahankan konsistensi outline dan shading.
- Jangan mencampur pixel art dengan hand-drawn art.
- Gunakan soft cel shading.
- Hindari realistic horror dan gore.
- Pisahkan setiap komponen aset.
- Jangan menyertakan watermark.
- Jangan menyertakan teks pada aset environment.
- Simpan source asset sebelum optimasi.
- Semua asset harus kompatibel dengan Godot 4.
- Gunakan lowercase snake_case untuk penamaan file.

---

## 2. Asset Directory Structure

assets/
    characters/
        poci/
            concepts/
            expressions/
            animations/
            skins/
        enemies/
            tuyul/
            kuntilanak/
            genderuwo/
            shadow_spirit/
        bosses/
        npcs/
    environments/
        village/
        bamboo_forest/
        cemetery/
        ancient_temple/
        spirit_world/
    backgrounds/
    tilesets/
    platforms/
    props/
    hazards/
    collectibles/
    interactables/
    effects/
    particles/
    ui/
        branding/
        icons/
        buttons/
        panels/
        hud/
        controls/
        maps/
        illustrations/
    audio/
        music/
        ambient/
        sfx/
        ui/
    fonts/
    cutscenes/

---

## 3. Main Character Assets

### 3.1 Poci Character Specification

Poci merupakan pocong chibi kecil dengan
karakteristik visual yang lucu dan ekspresif.

- Kepala besar dan membulat.
- Tubuh pendek dan mungil.
- Kain kafan putih.
- Simpul kain pada kepala dan bagian bawah.
- Mata besar dan ekspresif.
- Pipi sedikit merah muda.
- Tidak memiliki tangan yang terlihat.
- Tidak memiliki kaki yang terlihat.
- Bergerak dengan melompat.
- Silhouette mudah dikenali.
- Tidak menyerupai manusia realistis.

### Color Palette

- Main Cloth: #F5F2E8
- Cloth Shadow: #D5D5DF
- Cloth Highlight: #FFFFFF
- Face: #C5C8D8
- Eyes: #29263C
- Blush: #F1A5B6
- Spirit Glow: #A6EDE2
- Outline: #39354F

### 3.2 Character Concept Sheet

Resolution: 2048x2048 px atau lebih besar.

- [ ] Front view — P0
- [ ] Side view — P0
- [ ] Back view — P1
- [ ] Three-quarter view — P1
- [ ] Character turnaround — P1
- [ ] Character proportions guide — P0
- [ ] Character color palette — P0
- [ ] Character silhouette guide — P0
- [ ] Cloth details — P1
- [ ] Character scale comparison — P1

### 3.3 Character Expressions

Resolution: 512x512 px per expression.

- [ ] Neutral
- [ ] Happy
- [ ] Sad
- [ ] Angry
- [ ] Scared
- [ ] Surprised
- [ ] Confused
- [ ] Curious
- [ ] Sleepy
- [ ] Crying
- [ ] Laughing
- [ ] Determined
- [ ] Dizzy
- [ ] Exhausted
- [ ] Embarrassed
- [ ] Excited

File naming:

char_poci_expression_happy.png
char_poci_expression_sad.png
char_poci_expression_scared.png

### 3.4 Character Animation Sprites

Source frame size: 512x512 px.
Recommended runtime frame size: 256x256 px.

| Animation | Frames | FPS | Loop | Priority |
|---|---:|---:|---|---|
| Idle | 8 | 8 | Yes | P0 |
| Blink | 4 | 12 | No | P1 |
| Hop | 8 | 12 | Yes | P0 |
| Jump Anticipation | 3 | 18 | No | P0 |
| Jump Rise | 4 | 12 | No | P0 |
| Jump Apex | 2 | 8 | No | P0 |
| Fall | 4 | 10 | Yes | P0 |
| Landing | 4 | 18 | No | P0 |
| Double Jump | 6 | 14 | No | P1 |
| Charged Jump | 8 | 12 | Yes | P2 |
| Ghost Dash | 6 | 18 | No | P2 |
| Ground Slam | 6 | 16 | No | P2 |
| Spirit Phase | 8 | 12 | Yes | P2 |
| Hurt | 4 | 14 | No | P0 |
| Knockback | 4 | 12 | No | P0 |
| Death | 10 | 14 | No | P0 |
| Respawn | 10 | 14 | No | P0 |
| Victory | 12 | 12 | No | P1 |
| Interact | 6 | 10 | No | P1 |
| Sleeping | 8 | 6 | Yes | P1 |
| Scared | 6 | 12 | Yes | P1 |
| Celebrate | 12 | 14 | No | P1 |
| Portal Enter | 8 | 14 | No | P1 |

### Animation Rules

- Gunakan consistent pivot point.
- Pivot utama berada di bottom-center tubuh.
- Pertahankan volume karakter saat animasi.
- Gunakan squash and stretch.
- Simpul kain mengikuti momentum.
- Animasi tidak boleh mengubah collision shape.
- Jangan memotong bagian karakter pada frame.
- Jangan menggambar ground shadow pada sprite.
- Arah karakter dapat menggunakan flip horizontal.
- Pisahkan visual effect dari character sprite.

### File Examples

char_poci_idle_01.png
char_poci_idle_02.png
char_poci_hop_01.png
char_poci_jump_01.png
char_poci_land_01.png
char_poci_death_01.png

---

## 4. Character Skin Assets

Setiap skin menggunakan proporsi dan silhouette
yang sama dengan karakter utama.

### Default Skins

- [ ] Classic Poci — P0
- [ ] Moonlight Poci — P1
- [ ] Pastel Poci — P1
- [ ] Batik Poci — P2
- [ ] Sakura Poci — P2
- [ ] Golden Poci — P2
- [ ] Shadow Poci — P2
- [ ] Pumpkin Poci — P3
- [ ] Cloud Poci — P3
- [ ] Galaxy Poci — P3
- [ ] Cyber Poci — P3
- [ ] Bamboo Poci — P3

### Cosmetic Components

- [ ] Cloth color variations
- [ ] Cloth patterns
- [ ] Head knot variations
- [ ] Facial expressions
- [ ] Spiritual aura
- [ ] Jump trails
- [ ] Dash trails
- [ ] Landing effects

Gunakan palette swapping atau shader untuk
skin yang hanya berbeda warna.

Jangan menduplikasi seluruh sprite sheet
jika perubahan hanya berupa warna.

---

## 5. Enemy Assets

### 5.1 Tuyul

Priority: P0

Small mischievous chibi ground enemy.

- [ ] Character concept
- [ ] Idle — 6 frames
- [ ] Walk — 8 frames
- [ ] Run — 8 frames
- [ ] Attack Anticipation — 4 frames
- [ ] Attack — 6 frames
- [ ] Steal Spirit — 6 frames
- [ ] Hurt — 4 frames
- [ ] Stunned — 6 frames
- [ ] Death — 8 frames
- [ ] Alert expression

Source frame size: 256x256 px.

### 5.2 Kuntilanak

Priority: P1

Floating ghost with long stylized hair.

- [ ] Character concept
- [ ] Floating Idle — 8 frames
- [ ] Floating Movement — 8 frames
- [ ] Attack Anticipation — 6 frames
- [ ] Attack — 8 frames
- [ ] Chase — 6 frames
- [ ] Hurt — 4 frames
- [ ] Death — 8 frames
- [ ] Hair movement effect
- [ ] Ghost trail

Source frame size: 512x512 px.

### 5.3 Bayangan Arwah

Priority: P1

Small shadow creature with glowing eyes.

- [ ] Character concept
- [ ] Spawn — 8 frames
- [ ] Idle — 6 frames
- [ ] Crawl — 8 frames
- [ ] Chase — 8 frames
- [ ] Attack — 6 frames
- [ ] Hurt — 4 frames
- [ ] Dissolve — 8 frames
- [ ] Shadow mist effect

### 5.4 Genderuwo

Priority: P2

Large, rounded and heavy chibi creature.

- [ ] Character concept
- [ ] Idle — 8 frames
- [ ] Walk — 8 frames
- [ ] Charge — 8 frames
- [ ] Attack Anticipation — 6 frames
- [ ] Slam Attack — 8 frames
- [ ] Hurt — 4 frames
- [ ] Stunned — 6 frames
- [ ] Death — 10 frames
- [ ] Ground impact effect

Source frame size: 512x512 px.

### 5.5 Additional Enemies

Priority: P2

- [ ] Kelelawar Arwah
- [ ] Api Biru
- [ ] Jamur Hidup
- [ ] Boneka Bambu
- [ ] Patung Candi Hidup
- [ ] Wewe Gombel
- [ ] Leak Fantasy Creature
- [ ] Spirit Guardian
- [ ] Corrupted Lantern

---

## 6. Boss Assets

### 6.1 Raja Tuyul

World: Kampung Sunyi
Priority: P1

- [ ] Boss concept sheet
- [ ] Boss portrait
- [ ] Idle — 8 frames
- [ ] Walk — 8 frames
- [ ] Jump — 6 frames
- [ ] Landing — 4 frames
- [ ] Attack Anticipation — 6 frames
- [ ] Ground Slam — 8 frames
- [ ] Summon Minions — 10 frames
- [ ] Phase Transition — 12 frames
- [ ] Stunned — 6 frames
- [ ] Hurt — 4 frames
- [ ] Defeated — 12 frames
- [ ] Boss aura
- [ ] Boss attack particles
- [ ] Boss arena decorations

Source frame size: 1024x1024 px.

### 6.2 Additional Bosses

Priority: P2

- [ ] Penjaga Hutan Bambu
- [ ] Ratu Kuntilanak
- [ ] Penjaga Candi
- [ ] Raja Arwah

Setiap boss membutuhkan:

- Character concept.
- Portrait.
- Animation set.
- Minimum tiga attack patterns.
- Attack telegraph.
- Phase transition.
- Defeat animation.
- Unique visual effects.
- Arena environment.

---

## 7. NPC Assets

NPC menggunakan gaya chibi yang konsisten
dengan karakter utama.

### NPC Characters

- [ ] Kakek Pocong — P1
- [ ] Nenek Arwah — P1
- [ ] Kuntilanak Baik — P1
- [ ] Pedagang Tuyul — P2
- [ ] Penjaga Lentera — P1
- [ ] Arwah Kucing — P2
- [ ] Arwah Anak — P2
- [ ] Penjaga Candi — P2
- [ ] Spirit Guide — P1

### Required NPC Assets

- Idle animation.
- Talking animation.
- Happy expression.
- Sad expression.
- Surprised expression.
- Dialogue portrait.
- Interaction indicator.

NPC tidak perlu memiliki full combat animation.

---

## 8. Environment Assets

## 8.1 World 1 — Kampung Sunyi

Priority: P0/P1

### Background Layers

- [ ] Night sky
- [ ] Moon
- [ ] Distant clouds
- [ ] Distant mountains
- [ ] Distant village silhouettes
- [ ] Rice field silhouettes
- [ ] Distant trees
- [ ] Midground houses
- [ ] Foreground grass
- [ ] Foreground leaves
- [ ] Fog layer

### Terrain Assets

- [ ] Grass top tile
- [ ] Dirt center tile
- [ ] Dirt edge left
- [ ] Dirt edge right
- [ ] Inner corner left
- [ ] Inner corner right
- [ ] Outer corner left
- [ ] Outer corner right
- [ ] Dirt bottom tile
- [ ] Grass variation 01
- [ ] Grass variation 02
- [ ] Stone terrain
- [ ] Mud terrain
- [ ] Wooden platform
- [ ] Bamboo platform

### Buildings

- [ ] Traditional wooden house 01
- [ ] Traditional wooden house 02
- [ ] Traditional wooden house 03
- [ ] Abandoned house
- [ ] Village gate
- [ ] Small wooden hut
- [ ] Wooden bridge
- [ ] Bamboo bridge
- [ ] Old well

### Vegetation

- [ ] Banana tree
- [ ] Coconut tree
- [ ] Frangipani tree
- [ ] Small bush
- [ ] Large bush
- [ ] Tall grass
- [ ] Small grass
- [ ] Wild flowers
- [ ] Fallen leaves

### Decorative Props

- [ ] Oil lantern
- [ ] Hanging lantern
- [ ] Wooden fence
- [ ] Bamboo fence
- [ ] Wooden crate
- [ ] Clay pot
- [ ] Water jar
- [ ] Wooden barrel
- [ ] Broken cart
- [ ] Wooden sign
- [ ] Small rocks
- [ ] Large rocks
- [ ] Tree stump
- [ ] Broken roof
- [ ] Cobweb

---

## 8.2 World 2 — Hutan Bambu

Priority: P2

### Background

- [ ] Moonlit sky
- [ ] Distant bamboo forest
- [ ] Dense bamboo silhouettes
- [ ] Forest fog
- [ ] Moonlight rays
- [ ] Foreground bamboo leaves

### Terrain

- [ ] Moss-covered ground
- [ ] Forest dirt tileset
- [ ] Stone platform
- [ ] Root platform
- [ ] Bamboo platform
- [ ] Riverbank
- [ ] Shallow water
- [ ] Waterfall

### Props

- [ ] Bamboo tree variations
- [ ] Fallen bamboo
- [ ] Glowing mushrooms
- [ ] Ancient stones
- [ ] Hanging vines
- [ ] Tree roots
- [ ] Firefly clusters
- [ ] Small flowers
- [ ] Forest shrine decoration

---

## 8.3 World 3 — Pemakaman Tua

Priority: P2

### Background

- [ ] Purple night sky
- [ ] Distant cemetery
- [ ] Fog silhouettes
- [ ] Moonlight clouds
- [ ] Foreground tree branches

### Terrain

- [ ] Cemetery ground tileset
- [ ] Stone path
- [ ] Old brick platform
- [ ] Moss-covered stone
- [ ] Cracked ground
- [ ] Underground passage

### Props

- [ ] Stylized gravestone variations
- [ ] Frangipani tree
- [ ] Wild flowers
- [ ] Old stone gate
- [ ] Hanging lantern
- [ ] Fallen branches
- [ ] Decorative iron fence
- [ ] Stone pillar
- [ ] Broken stone wall
- [ ] Spirit flames

Gunakan pendekatan fantasi yang menghormati
konteks budaya dan pemakaman.

---

## 8.4 World 4 — Candi Terlarang

Priority: P2

### Background

- [ ] Ancient temple silhouettes
- [ ] Distant mountains
- [ ] Moonlit clouds
- [ ] Temple courtyard
- [ ] Mystical fog

### Terrain

- [ ] Sandstone tileset
- [ ] Temple brick tileset
- [ ] Cracked stone tiles
- [ ] Ancient stairs
- [ ] Ruined platform
- [ ] Mechanical platform

### Props

- [ ] Stone pillar
- [ ] Decorative relief
- [ ] Fantasy guardian statue
- [ ] Ancient mechanism
- [ ] Stone gate
- [ ] Glowing crystal
- [ ] Hanging roots
- [ ] Stone lantern
- [ ] Broken statue
- [ ] Decorative arch

---

## 8.5 World 5 — Alam Arwah

Priority: P2

### Background

- [ ] Celestial sky
- [ ] Distant floating islands
- [ ] Spiritual clouds
- [ ] Magical waterfalls
- [ ] Aurora
- [ ] Floating particles
- [ ] Foreground spirit mist

### Terrain

- [ ] Floating island tileset
- [ ] Crystal platform
- [ ] Spiritual platform
- [ ] Cloud platform
- [ ] Ethereal stone
- [ ] Energy bridge

### Props

- [ ] Spirit tree
- [ ] Floating crystal
- [ ] Magical lantern
- [ ] Soul flower
- [ ] Ancient portal
- [ ] Floating stone
- [ ] Celestial arch
- [ ] Spirit waterfall

---

## 9. Platform Assets

### Static Platforms

- [ ] Grass platform — P0
- [ ] Dirt platform — P0
- [ ] Wooden platform — P0
- [ ] Bamboo platform — P1
- [ ] Stone platform — P1
- [ ] Floating island platform — P2
- [ ] Crystal platform — P2

### Interactive Platforms

- [ ] Moving platform — P1
- [ ] Falling platform — P1
- [ ] Breakable platform — P1
- [ ] Bounce platform — P1
- [ ] Rotating platform — P2
- [ ] Disappearing platform — P2
- [ ] Spirit phase platform — P2
- [ ] Timed platform — P2
- [ ] Switch-controlled platform — P2

### Required Platform States

- Default.
- Activated.
- Warning.
- Damaged.
- Broken.
- Respawning.

### Technical Specification

- Base tile: 64x64 px.
- Seamless horizontal edges.
- Collision-friendly silhouette.
- Clear distinction from background.
- Include edge and corner variations.

---

## 10. Hazard Assets

### Basic Hazards

- [ ] Thorn bush — P0
- [ ] Ground spikes — P0
- [ ] Deep water — P1
- [ ] Falling rocks — P1
- [ ] Rolling stone — P2
- [ ] Ghost flame — P1
- [ ] Poison mist — P2
- [ ] Swinging log — P2
- [ ] Falling bamboo — P2
- [ ] Spiritual laser — P2
- [ ] Corrupted ground — P2
- [ ] Energy barrier — P2
- [ ] Moving saw-like fantasy trap — P2

### Hazard States

- Inactive.
- Warning.
- Active.
- Cooldown.

Hazard harus memiliki visual warning sebelum aktif.

---

## 11. Collectible Assets

Source size: 128x128 px per frame.

| Asset | Animation Frames | Priority |
|---|---:|---|
| Spirit Energy | 8 | P0 |
| Small Spirit Energy | 6 | P0 |
| Large Spirit Energy | 8 | P1 |
| Healing Heart | 6 | P0 |
| Lantern Fragment | 8 | P1 |
| Memory Fragment | 8 | P1 |
| Secret Soul | 8 | P1 |
| Golden Soul | 8 | P2 |
| Ancient Key | 6 | P1 |
| Cosmetic Token | 6 | P2 |

### Collectible Effects

- [ ] Idle glow
- [ ] Floating animation
- [ ] Collection sparkle
- [ ] Collection burst
- [ ] Energy trail
- [ ] Rare item glow
- [ ] Reward reveal effect

Setiap collectible harus mudah dibedakan
berdasarkan bentuk, bukan hanya warna.

---

## 12. Interactable Assets

### Checkpoint Lantern

Priority: P0

- [ ] Inactive lantern
- [ ] Activation animation
- [ ] Active lantern
- [ ] Spiritual flame
- [ ] Respawn effect

### Exit Portal

Priority: P0

- [ ] Closed portal
- [ ] Opening animation
- [ ] Active portal
- [ ] Portal vortex
- [ ] Portal particles
- [ ] Enter transition

### Other Interactables

- [ ] Wooden door
- [ ] Locked gate
- [ ] Treasure chest
- [ ] Wooden switch
- [ ] Stone pressure plate
- [ ] Spiritual switch
- [ ] Ancient lever
- [ ] Dialogue marker
- [ ] Quest marker
- [ ] Hidden passage
- [ ] Breakable crate
- [ ] Pushable stone
- [ ] Teleportation stone
- [ ] Hint sign

### Required States

- Default.
- Available.
- Interacting.
- Activated.
- Locked.
- Disabled.
- Destroyed if applicable.

---

## 13. Visual Effect Assets

### Player Movement

- [ ] Hop dust — P0
- [ ] Jump dust — P0
- [ ] Landing dust — P0
- [ ] Double jump ring — P1
- [ ] Charged jump aura — P2
- [ ] Ghost dash trail — P2
- [ ] Ground slam shockwave — P2
- [ ] Spirit phase aura — P2

### Combat Effects

- [ ] Hit spark
- [ ] Damage flash mask
- [ ] Enemy defeat particles
- [ ] Knockback streak
- [ ] Stun stars
- [ ] Ground impact
- [ ] Attack warning ring
- [ ] Boss energy wave

### Spiritual Effects

- [ ] Spirit flame
- [ ] Floating soul particles
- [ ] Magical circle
- [ ] Spirit mist
- [ ] Respawn particles
- [ ] Death dissolve
- [ ] Portal vortex
- [ ] Teleportation burst
- [ ] Lantern glow
- [ ] Spirit energy trail

### Environment Effects

- [ ] Fireflies
- [ ] Falling leaves
- [ ] Floating dust
- [ ] Light rain
- [ ] Water ripple
- [ ] Water splash
- [ ] Fog
- [ ] Smoke
- [ ] Wind particles
- [ ] Light rays

### UI Effects

- [ ] Button sparkle
- [ ] Reward burst
- [ ] Star reveal
- [ ] Achievement reveal
- [ ] Level unlock effect
- [ ] World unlock effect
- [ ] Cosmetic unlock effect

Gunakan Godot particle systems dan shaders
untuk efek yang dapat dibuat secara procedural.

Jangan membuat sprite sheet besar untuk efek
yang cukup dibuat menggunakan particle texture.

---

## 14. UI Branding Assets

Priority: P1

- [ ] Primary game logo
- [ ] Secondary game logo
- [ ] Monochrome logo
- [ ] Game title illustration
- [ ] Poci mascot icon
- [ ] Application icon
- [ ] Android adaptive icon foreground
- [ ] Android adaptive icon background
- [ ] iOS application icon
- [ ] Splash screen illustration
- [ ] Studio logo
- [ ] Promotional key art
- [ ] Loading mascot

### Asset Resolution

- Game logo: 2048x1024 px.
- App icon master: 1024x1024 px.
- Key art: 3840x2160 px.
- Splash illustration: 1920x1080 px.
- Mascot icon: 512x512 px.

---

## 15. UI Design System Assets

### 15.1 Buttons

- [ ] Primary button
- [ ] Secondary button
- [ ] Tertiary button
- [ ] Circular icon button
- [ ] Small button
- [ ] Navigation button
- [ ] Danger button
- [ ] Reward button
- [ ] Locked button
- [ ] Back button
- [ ] Close button

### Button States

- Default.
- Pressed.
- Focused.
- Disabled.
- Selected.

Gunakan NinePatchRect atau StyleBox
untuk reusable scalable UI.

### 15.2 Panels

- [ ] Standard panel
- [ ] Floating panel
- [ ] Dialogue panel
- [ ] Reward panel
- [ ] Inventory panel
- [ ] Confirmation dialog
- [ ] Pause menu panel
- [ ] Tooltip background
- [ ] Notification background
- [ ] Level preview panel
- [ ] Settings panel

### 15.3 Form Controls

- [ ] Toggle on
- [ ] Toggle off
- [ ] Slider track
- [ ] Slider fill
- [ ] Slider thumb
- [ ] Checkbox checked
- [ ] Checkbox unchecked
- [ ] Radio selected
- [ ] Radio unselected
- [ ] Progress bar frame
- [ ] Progress bar fill
- [ ] Scrollbar
- [ ] Tab active
- [ ] Tab inactive

---

## 16. UI Icon Library

Recommended source: SVG or 128x128 px PNG.

### Navigation Icons

- [ ] Home
- [ ] Play
- [ ] Continue
- [ ] Back
- [ ] Close
- [ ] Pause
- [ ] Restart
- [ ] World Map
- [ ] Level Selection
- [ ] Wardrobe
- [ ] Settings
- [ ] Information
- [ ] Credits
- [ ] Exit

### Gameplay Icons

- [ ] Heart
- [ ] Empty heart
- [ ] Half heart
- [ ] Spirit energy
- [ ] Lantern fragment
- [ ] Memory fragment
- [ ] Secret collectible
- [ ] Key
- [ ] Checkpoint
- [ ] Timer
- [ ] Trophy
- [ ] Star
- [ ] Empty star
- [ ] Lock
- [ ] Unlock
- [ ] Warning

### Ability Icons

- [ ] Hop
- [ ] Jump
- [ ] Double Jump
- [ ] Charged Jump
- [ ] Ghost Dash
- [ ] Ground Slam
- [ ] Spirit Phase
- [ ] Interact

### Settings Icons

- [ ] Music
- [ ] Sound
- [ ] Sound muted
- [ ] Ambient sound
- [ ] Vibration
- [ ] Gamepad
- [ ] Touch control
- [ ] Graphics
- [ ] Language
- [ ] Accessibility
- [ ] Save
- [ ] Reset

---

## 17. Gameplay HUD Assets

Priority: P0/P1

### Health Indicator

- [ ] Heart full
- [ ] Heart empty
- [ ] Heart damage animation
- [ ] Heart heal animation
- [ ] Low health pulse effect

### Collectible Counter

- [ ] Spirit energy icon
- [ ] Counter background
- [ ] Counter gain effect
- [ ] Secret collectible indicator

### Boss Health Bar

- [ ] Health bar frame
- [ ] Health fill
- [ ] Delayed damage fill
- [ ] Boss portrait frame
- [ ] Boss name decoration
- [ ] Phase marker

### Mobile Controls

- [ ] Move left button
- [ ] Move right button
- [ ] Jump button
- [ ] Ability button
- [ ] Interact button
- [ ] Cooldown ring
- [ ] Charge progress ring
- [ ] Touch pressed effect
- [ ] Tutorial highlight ring

### Control Design

- Semi-transparent.
- Rounded organic shape.
- Clear icon silhouette.
- Large touch area.
- Minimal decoration.
- Adjustable opacity.
- Adjustable scale.

Control labels dan angka dirender melalui
Godot UI nodes, bukan bagian dari sprite.

---

## 18. Game Screen Assets

### 18.1 Main Menu

- [ ] Animated background layers
- [ ] Poci idle animation
- [ ] Game logo
- [ ] Foreground vegetation
- [ ] Floating spirit particles
- [ ] Menu button decorations

### 18.2 World Map

- [ ] Illustrated panoramic map
- [ ] Kampung Sunyi location
- [ ] Hutan Bambu location
- [ ] Pemakaman Tua location
- [ ] Candi Terlarang location
- [ ] Alam Arwah location
- [ ] Adventure path
- [ ] Current location marker
- [ ] Poci map marker
- [ ] Locked world fog
- [ ] World complete marker

### 18.3 Level Selection

- [ ] Level node default
- [ ] Level node unlocked
- [ ] Level node completed
- [ ] Level node locked
- [ ] Level node current
- [ ] Boss level node
- [ ] Secret level node
- [ ] Adventure path segments
- [ ] Level thumbnail frame
- [ ] Star rating icons

### 18.4 Pause Menu

- [ ] Pause panel
- [ ] Poci sleeping illustration
- [ ] Menu decorations
- [ ] Confirmation panel

### 18.5 Level Complete

- [ ] Poci victory animation
- [ ] Result panel
- [ ] Star reveal animation
- [ ] Reward background
- [ ] Celebration particles
- [ ] Best time indicator

### 18.6 Wardrobe

- [ ] Character preview background
- [ ] Cosmetic slot
- [ ] Selected cosmetic frame
- [ ] Locked cosmetic frame
- [ ] Equipped indicator
- [ ] Cosmetic rarity decoration
- [ ] Category icons

### 18.7 Loading Screen

- [ ] Loading background
- [ ] Poci hopping animation
- [ ] Loading progress frame
- [ ] Loading progress fill
- [ ] Floating lantern animation

### 18.8 Tutorial

- [ ] Direction arrow
- [ ] Touch gesture icon
- [ ] Tap indicator
- [ ] Hold indicator
- [ ] Jump trajectory illustration
- [ ] Tutorial speech bubble
- [ ] Highlight mask

---

## 19. Story & Cutscene Assets

Priority: P1/P2

Gunakan illustrated story scenes dengan
limited animation untuk mengurangi biaya produksi.

### Opening Story

- [ ] Night cemetery illustration
- [ ] Poci waking up
- [ ] Poci looking confused
- [ ] Mysterious lantern appears
- [ ] Lantern loses spiritual light
- [ ] Poci begins adventure

### World Transitions

- [ ] Leaving Kampung Sunyi
- [ ] Entering Hutan Bambu
- [ ] Discovering Pemakaman Tua
- [ ] Discovering Candi Terlarang
- [ ] Entering Alam Arwah

### Ending

- [ ] Lantern restored
- [ ] Spirit portal opens
- [ ] Poci discovers his memories
- [ ] Final emotional farewell
- [ ] End credits illustration

### Technical Specification

- Resolution: 1920x1080 px minimum.
- Separate background and character layers.
- Separate atmospheric effects.
- No embedded dialogue text.
- Support parallax and camera movement.
- Support localized subtitle overlay.

---

## 20. Audio Assets

## 20.1 Music

Format: OGG Vorbis.
Music harus seamless loop jika diperlukan.

- [ ] Main menu theme — P1
- [ ] World map theme — P1
- [ ] Kampung Sunyi theme — P0
- [ ] Hutan Bambu theme — P2
- [ ] Pemakaman Tua theme — P2
- [ ] Candi Terlarang theme — P2
- [ ] Alam Arwah theme — P2
- [ ] Raja Tuyul boss theme — P1
- [ ] Forest boss theme — P2
- [ ] Cemetery boss theme — P2
- [ ] Temple boss theme — P2
- [ ] Final boss theme — P2
- [ ] Victory theme — P1
- [ ] Emotional story theme — P1
- [ ] Ending theme — P2
- [ ] Credits theme — P2

### Music Direction

- Magical.
- Playful.
- Mysterious.
- Cozy.
- Indonesian-inspired.
- Light percussion.
- Bamboo flute.
- Soft gamelan-inspired melodies.
- Ambient orchestration.

Hindari musik horror yang terlalu intens.

## 20.2 Ambient Audio

- [ ] Night crickets
- [ ] Gentle wind
- [ ] Bamboo movement
- [ ] Tree leaves
- [ ] Night birds
- [ ] Distant owl
- [ ] River flowing
- [ ] Waterfall
- [ ] Light rain
- [ ] Spiritual whisper ambience
- [ ] Magical forest ambience
- [ ] Ancient temple ambience
- [ ] Spirit world ambience

## 20.3 Player Sound Effects

- [ ] Hop variations 01–03
- [ ] Jump variations 01–03
- [ ] Double jump
- [ ] Landing soft
- [ ] Landing hard
- [ ] Charged jump
- [ ] Dash
- [ ] Ground slam
- [ ] Spirit phase
- [ ] Hurt
- [ ] Death
- [ ] Respawn
- [ ] Victory
- [ ] Happy expression
- [ ] Surprised expression
- [ ] Scared expression

## 20.4 Enemy Sound Effects

- [ ] Enemy alert
- [ ] Enemy attack
- [ ] Enemy hurt
- [ ] Enemy defeat
- [ ] Tuyul laugh
- [ ] Kuntilanak cute ghost voice
- [ ] Genderuwo grunt
- [ ] Shadow spirit movement
- [ ] Boss roar
- [ ] Boss attack warning
- [ ] Boss phase transition
- [ ] Boss defeat

## 20.5 Collectible Sound Effects

- [ ] Spirit pickup
- [ ] Large spirit pickup
- [ ] Healing pickup
- [ ] Secret discovered
- [ ] Lantern fragment pickup
- [ ] Memory fragment pickup
- [ ] Key pickup
- [ ] Cosmetic unlock

## 20.6 Interaction Sound Effects

- [ ] Checkpoint activation
- [ ] Portal opening
- [ ] Portal entering
- [ ] Wooden door opening
- [ ] Stone gate opening
- [ ] Switch activation
- [ ] Pressure plate activation
- [ ] Treasure chest opening
- [ ] Crate breaking
- [ ] Platform breaking

## 20.7 UI Sound Effects

- [ ] Button click
- [ ] Button back
- [ ] Button disabled
- [ ] Menu open
- [ ] Menu close
- [ ] Toggle on
- [ ] Toggle off
- [ ] Slider adjustment
- [ ] Notification
- [ ] Star reveal
- [ ] Level unlock
- [ ] World unlock
- [ ] Achievement
- [ ] Reward confirmation

### Audio Technical Rules

- Music: OGG Vorbis.
- Ambient: OGG Vorbis.
- Short SFX: WAV or OGG.
- Source master: WAV.
- Sample rate: 44.1 or 48 kHz.
- Mono untuk positional SFX jika sesuai.
- Stereo untuk music dan ambient.
- Hindari audio clipping.
- Gunakan consistent perceived loudness.
- Pastikan seluruh audio memiliki lisensi valid.

---

## 21. Font Assets

- [ ] Display font
- [ ] Body font
- [ ] Numeric HUD font
- [ ] Font license files

### Recommended Fonts

- Fredoka: heading dan game title.
- Nunito: body, dialogue, dan UI.

Gunakan maksimal dua font families.

### Character Support

- Indonesian.
- English.
- Numbers.
- Punctuation.
- Basic Latin extended characters.

Format: TTF or OTF.

---

## 22. Technical Asset Specification

| Asset Type | Source Size | Runtime Target | Format |
|---|---|---|---|
| Main Character | 512x512 | 256x256 | PNG |
| Small Enemy | 256x256 | 128x128 | PNG |
| Medium Enemy | 512x512 | 256x256 | PNG |
| Boss | 1024x1024 | 512x512 | PNG |
| NPC | 512x512 | 256x256 | PNG |
| Dialogue Portrait | 512x512 | 256x256 | PNG |
| Collectible | 128x128 | 64x64 | PNG |
| Tile | 64x64 | 64x64 | PNG |
| UI Icon | 128x128 | Scalable | SVG/PNG |
| UI Panel | Variable | Scalable | PNG |
| Particle Texture | 128x128 | 32–128 px | PNG |
| Background | 3840x2160 | 1920x1080 | PNG/WebP |
| App Icon | 1024x1024 | Platform specific | PNG |
| Cutscene | 1920x1080+ | Device dependent | PNG/WebP |
| Music | 44.1/48 kHz | Compressed | OGG |
| SFX | 44.1/48 kHz | Optimized | WAV/OGG |

Resolusi tersebut merupakan baseline produksi.
Runtime size harus disesuaikan dengan ukuran sprite
di dalam game dan hasil pengujian perangkat.

### Texture Atlas Rules

- Recommended atlas: 1024x1024 atau 2048x2048.
- Pisahkan atlas berdasarkan kategori dan world.
- Gunakan padding 2–4 px.
- Gunakan edge extrusion jika diperlukan.
- Hindari texture bleeding.
- Pertahankan consistent animation frame size.
- Gunakan texture filtering yang sesuai untuk 2D art.
- Jangan memuat seluruh world atlas secara bersamaan.

---

## 23. Naming Convention

### Characters

char_poci_idle_01.png
char_poci_hop_01.png
char_poci_jump_01.png
char_poci_fall_01.png
char_poci_land_01.png

### Enemies

enemy_tuyul_idle_01.png
enemy_tuyul_attack_01.png
enemy_kuntilanak_float_01.png

### Bosses

boss_raja_tuyul_idle_01.png
boss_raja_tuyul_slam_01.png

### Environment

env_village_house_01.png
env_village_banana_tree_01.png
env_forest_bamboo_01.png

### Background

bg_village_sky.png
bg_village_mountains.png
bg_village_far_houses.png
bg_village_midground.png
bg_village_foreground.png

### Tileset

tileset_village_terrain.png
tileset_forest_terrain.png
tileset_cemetery_terrain.png

### Collectibles

collectible_spirit_01.png
collectible_heart_01.png

### Effects

vfx_jump_dust_01.png
vfx_spirit_dash_01.png
vfx_enemy_dissolve_01.png

### UI

ui_icon_heart_full.png
ui_icon_heart_empty.png
ui_btn_primary_default.png
ui_btn_primary_pressed.png
ui_panel_dialogue.png

### Audio

music_world_village.ogg
music_boss_raja_tuyul.ogg
ambient_village_night.ogg
sfx_poci_jump_01.wav
sfx_spirit_collect_01.wav
sfx_ui_click_01.wav

---

## 24. Asset Manifest

Setiap asset harus terdaftar pada manifest.

Recommended file: assets/manifest.json

Required fields:

- id
- name
- category
- subcategory
- file_path
- source_path
- priority
- status
- width
- height
- format
- animation_frames
- animation_fps
- loop
- pivot
- license
- author
- description

### Asset Status

- planned
- concept
- generated
- in_review
- approved
- optimized
- integrated
- deprecated

Jangan menganggap asset selesai hanya karena
file berhasil dibuat.

Asset dianggap selesai ketika sudah diperiksa
dan digunakan dengan benar di dalam game.

---

## 25. AI Asset Generation Guidelines

### Global Style Prompt

Original hand-drawn 2D game asset,
cute spooky Indonesian fantasy,
super-deformed chibi proportions,
rounded organic silhouette,
soft cel shading,
clean consistent dark purple outlines,
soft atmospheric colors,
expressive character design,
polished indie mobile platformer art,
game-ready illustration,
consistent visual identity.

### Poci Character Prompt

Adorable tiny Indonesian pocong ghost,
super-deformed chibi proportions,
large rounded head,
small rounded body wrapped in white cloth,
short tied cloth knot on top of the head,
small tied cloth knot at the bottom,
large expressive dark eyes,
small cute mouth,
soft pink cheeks,
no visible arms,
no visible legs,
friendly innocent personality,
soft lavender cloth shadows,
clean hand-drawn 2D game sprite,
side view facing right,
full body,
transparent background,
consistent character proportions.

### Sprite Sheet Prompt Rules

- Gunakan approved character reference.
- Pertahankan bentuk kepala dan tubuh.
- Pertahankan detail kain dan warna.
- Pertahankan ukuran frame.
- Pertahankan posisi pivot.
- Gunakan evenly spaced frames.
- Jangan menambahkan frame labels.
- Jangan menambahkan nomor frame.
- Jangan menambahkan background.
- Jangan menambahkan ground shadow.
- Jangan mengubah perspektif kamera.
- Jangan mengubah desain karakter antar-frame.
- Periksa dan rapikan setiap frame secara manual.

### Environment Prompt

Hand-painted 2D side-scrolling platformer
environment inspired by traditional Indonesian
village at night,
cute spooky fantasy atmosphere,
wooden houses,
banana trees,
bamboo fences,
warm glowing lanterns,
deep midnight blue sky,
soft lavender shadows,
muted green vegetation,
layered atmospheric perspective,
readable gameplay silhouettes,
organic shapes,
soft cel shading,
polished indie game environment art.

### UI Prompt

Original fantasy mobile game UI asset,
cute spooky Indonesian adventure theme,
rounded organic shapes,
midnight navy and muted lavender surfaces,
soft spirit cyan highlights,
warm golden accents,
subtle depth,
clean readable silhouette,
hand-crafted fantasy interface,
minimal decoration,
consistent game visual identity,
isolated UI component,
transparent background,
no text.

### Negative Prompt

Photorealistic,
realistic horror,
gore,
disturbing imagery,
visible human anatomy on Poci,
visible human arms,
visible human legs,
pixel art,
3D render,
generic SaaS interface,
excessive neon,
excessive gradients,
inconsistent proportions,
inconsistent lighting,
blurry edges,
watermark,
text,
copyrighted characters,
cropped character,
inconsistent perspective.

---

## 26. Asset Production Roadmap

### Phase 1 — Playable Prototype

Priority: P0

- Poci final concept.
- Basic Poci animations.
- Tuyul basic animations.
- Village terrain tileset.
- Village parallax background.
- Static platform.
- Basic hazards.
- Spirit energy collectible.
- Healing heart.
- Checkpoint lantern.
- Exit portal.
- Basic gameplay HUD.
- Mobile controls.
- Jump and landing effects.
- Basic sound effects.
- One background music track.

Goal:

Satu level yang dapat dimainkan dari start
hingga exit portal.

### Phase 2 — Vertical Slice

- Complete Poci animation set untuk mekanik aktif.
- [ ] Pakai ulang animasi Ghost Dash untuk Lesat Sukma dan cek jejak dash.
- [ ] Animasi pantulan Poci Pogo, penanda target aman, efek kontak dan SFX.
- [ ] Meter Sukma, penanda biaya, animasi pemulihan hati dan SFX pengisian.
- [ ] Petunjuk ketuk dan tahan untuk tutorial dash, Pogo dan pemulihan.
- Final village environment.
- Three enemy types.
- Environment decorations.
- Improved visual effects.
- Final gameplay HUD.
- Main menu.
- Pause menu.
- Level complete screen.
- Dialogue system.
- Tutorial assets.
- Audio polish.

Goal:

Satu level dengan kualitas visual
mendekati final release.

### Phase 3 — MVP

- Complete World 1 assets.
- [ ] Animasi, VFX dan SFX Sundulan Poci serta Bola Sukma.
- [ ] Panel jimat di checkpoint, indikator slot dan ikon Uang Kepeng,
  Bunga Kamboja serta Minyak Kelapa.
- [ ] Animasi simpul pertama terbuka dan ingatan setelah Raja Tuyul.
- 8–10 playable levels.
- Raja Tuyul boss.
- World map.
- Level selection.
- Wardrobe.
- Settings.
- Opening cutscene.
- Additional cosmetics.
- Full World 1 audio.
- Application icon.
- Splash screen.
- Promotional assets.

### Phase 4 — Full Release

- World 2 assets.
- World 3 assets.
- World 4 assets.
- World 5 assets.
- [ ] Pengait, tali yang memanjang, penanda dinding dan efek Pantulan Gaib.
- [ ] Animasi Melayang, Terbang Sukma, Cambuk Kafan dan Putaran Kafan.
- [ ] Tubuh dan roh terpisah, indikator waktu serta arah untuk Lepas Sukma.
- [ ] Pasangan platform dan latar alam manusia dan arwah untuk puzzle Dua Alam.
- [ ] Animasi simpul tersisa, kain terurai dan aura mode Arwah Sejati.
- [ ] VFX dan SFX Gedebuk spiritual, Jeritan Arwah dan Pelindung Gaib.
- [ ] Tujuh ikon jimat tambahan sesuai daftar di GAME_SYSTEM.md bagian 9.
- Additional enemies.
- Additional bosses.
- Complete story cutscenes.
- Additional cosmetics.
- Secret levels.
- Final optimization.

---

## 27. Asset Quality Assurance

### Character QA

- [ ] Character proportions consistent.
- [ ] Character silhouette recognizable.
- [ ] Frame alignment consistent.
- [ ] Pivot position consistent.
- [ ] Animation transitions smooth.
- [ ] No unwanted background.
- [ ] No unwanted visual artifacts.
- [ ] No cropped body parts.
- [ ] No inconsistent outlines.

### Environment QA

- [ ] Tiles connect seamlessly.
- [ ] Platforms are clearly readable.
- [ ] Background does not resemble collision objects.
- [ ] Parallax layers align correctly.
- [ ] Foreground does not block gameplay.
- [ ] Environment colors remain consistent.

### UI QA

- [ ] UI remains readable on small screens.
- [ ] All button states available.
- [ ] Icons use consistent visual style.
- [ ] Touch targets have adequate size.
- [ ] UI assets support scaling.
- [ ] Text is rendered separately.
- [ ] Layout supports device safe areas.

### Audio QA

- [ ] No clipping.
- [ ] No unwanted noise.
- [ ] Loop transitions seamless.
- [ ] Volume levels consistent.
- [ ] Audio licenses documented.

### Performance QA

- [ ] Textures optimized.
- [ ] No unnecessary oversized sprites.
- [ ] Texture atlas configured.
- [ ] No excessive transparent overdraw.
- [ ] Particle effects optimized.
- [ ] Unused assets excluded from export.
- [ ] Tested on target mobile devices.

---

## 28. Definition of Done

Asset dinyatakan selesai apabila:

1. Sesuai dengan approved art direction.
2. Memiliki nama file yang konsisten.
3. Memiliki format dan resolusi yang sesuai.
4. Memiliki source asset jika tersedia.
5. Terdaftar pada asset manifest.
6. Memiliki informasi lisensi.
7. Lulus visual quality assurance.
8. Berhasil diimport ke Godot.
9. Berfungsi pada gameplay sebenarnya.
10. Tidak menimbulkan masalah performance.
11. Tidak memiliki placeholder yang tidak disengaja.

Prioritaskan kualitas dan konsistensi aset
dibandingkan jumlah aset yang diproduksi.

