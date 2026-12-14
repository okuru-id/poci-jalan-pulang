
# POCI: JALAN PULANG
## Game System & Development Brief

## 1. Project Overview

Kembangkan game mobile 2D side-scrolling platformer dengan
karakter utama berupa pocong chibi bernama Poci.

Game menggabungkan petualangan, platforming, puzzle,
eksplorasi, komedi, dan mitologi Indonesia.

Game tidak berorientasi pada horror menyeramkan,
melainkan cute spooky adventure yang dapat dinikmati
berbagai kelompok usia.

### Project Information

- Title: Poci: Jalan Pulang
- Genre: 2D Adventure Platformer
- Subgenre: Puzzle, Action, Exploration
- Platform: Android dan iOS
- Orientation: Landscape
- Game Mode: Single Player
- Connectivity: Offline First
- Engine: Godot 4
- Language: GDScript
- Rendering: 2D
- Target FPS: 60 FPS
- Target Audience: Casual dan platformer players

## 2. Core Game Philosophy

- Easy to learn, challenging to master.
- Responsive dan satisfying movement.
- Simple mobile controls.
- Gameplay berpusat pada kemampuan melompat.
- Setiap level memiliki tantangan yang berbeda.
- Tidak menggunakan sistem pay-to-win.
- Tidak memerlukan koneksi internet untuk bermain.
- Mengutamakan gameplay dibandingkan kompleksitas sistem.

## 3. Story

Poci adalah pocong kecil yang terbangun di sebuah
pemakaman tanpa mengetahui identitas dan masa lalunya.

Poci menemukan lentera misterius yang kehilangan
pecahan cahaya spiritualnya.

Untuk menemukan jalan pulang, Poci harus menjelajahi
berbagai wilayah, membantu arwah tersesat, mengumpulkan
pecahan cahaya, dan mengungkap misteri dunia arwah.

Cerita disampaikan melalui:

- Environmental storytelling.
- Dialog NPC.
- Short cutscene.
- Collectible memory fragments.
- Boss encounter.
- Story progression antar-world.

## 4. Core Gameplay Loop

1. Select world.
2. Select level.
3. Explore environment.
4. Jump dan melewati rintangan.
5. Collect spirit energy.
6. Defeat atau avoid enemies.
7. Solve environmental puzzles.
8. Discover hidden areas.
9. Reach checkpoint.
10. Complete level.
11. Receive rewards.
12. Unlock next level.

## 5. Player Controller

Karakter utama tidak berjalan seperti manusia.

Poci bergerak menggunakan lompatan kecil yang menjadi
identitas utama permainan.

### Basic Movement

- Move left.
- Move right.
- Continuous small hopping saat bergerak.
- Stop movement.
- Jump.
- Double jump.
- Air movement control.
- Fall.
- Land.

### Advanced Movement

- Charged jump.
- Ghost dash.
- Ground slam.
- Spirit phase.

Advanced movement dibuka secara bertahap melalui
story progression.

### Movement Quality

Implementasikan:

- Acceleration.
- Deceleration.
- Coyote time.
- Jump buffering.
- Variable jump height.
- Smooth air control.
- Adjustable gravity.
- Ground detection.
- Ceiling detection.
- Knockback.
- Invulnerability frames.

### Initial Movement Configuration

Gunakan nilai awal berikut sebagai tuning reference:

- Movement speed: 220 px/s.
- Jump velocity: -460 px/s.
- Gravity: 1200 px/s².
- Coyote time: 120 ms.
- Jump buffer: 150 ms.
- Maximum air jumps: 1.
- Dash duration: 180 ms.

Seluruh konfigurasi harus dapat diubah melalui
Godot Resource atau Inspector.

Jangan hardcode gameplay configuration.

## 6. Player State Machine

Implementasikan finite state machine.

### States

- Idle
- Hop
- Jump
- DoubleJump
- Fall
- Land
- Dash
- ChargeJump
- GroundSlam
- SpiritPhase
- Hurt
- Knockback
- Interact
- Dead
- Respawn

Setiap state harus memiliki lifecycle:

- Enter
- Exit
- Update
- PhysicsUpdate

Pisahkan movement logic, animation logic,
input handling, dan damage handling.

## 7. Mobile Control System

### Left Screen

- Move left button.
- Move right button.

### Right Screen

- Primary jump button.
- Secondary ability button.
- Contextual interaction button.

### Control Behavior

- Support multi-touch.
- Support simultaneous movement and jump.
- Hold movement untuk continuous hopping.
- Tap jump untuk small jump.
- Hold jump untuk higher jump.
- Tap ability untuk menggunakan active ability.
- Support configurable button opacity.
- Support adjustable button size.
- Support left-handed layout.
- Support haptic feedback.
- Support physical gamepad.

Hindari terlalu banyak tombol pada layar.

Contextual action hanya muncul ketika dibutuhkan.

## 8. Health System

Gunakan health berbasis hati.

### Default Configuration

- Maximum health: 3 hearts.
- Enemy damage: 1 heart.
- Hazard damage: configurable.
- Invulnerability setelah terkena damage: 1 detik.
- Knockback feedback.
- Health restoration melalui collectible tertentu.

Ketika health mencapai nol:

1. Play death animation.
2. Fade screen secara singkat.
3. Respawn pada checkpoint terakhir.
4. Restore health.
5. Reset enemy sesuai checkpoint rules.

Tidak menggunakan life limit yang memaksa pemain
mengulang seluruh permainan.

## 9. Ability System

### Hop

Kemampuan dasar untuk bergerak dan melompat.

### Double Jump

Memberikan tambahan satu lompatan saat berada di udara.

### Charged Jump

Menahan tombol jump untuk menghasilkan lompatan tinggi.

### Ghost Dash

Melakukan dash horizontal dengan efek spiritual.

### Ground Slam

Melakukan serangan vertikal ke bawah untuk:

- Mengalahkan enemy tertentu.
- Menghancurkan platform rapuh.
- Mengaktifkan environmental switch.

### Spirit Phase

Memungkinkan Poci menembus objek spiritual tertentu.

Setiap ability memiliki:

- Unlock condition.
- Cooldown.
- Energy cost jika diperlukan.
- Animation.
- Sound effect.
- Visual effect.
- Tutorial event.

## 10. Collectible System

### Spirit Energy

Mata uang utama permainan.

Digunakan untuk:

- Membuka cosmetic.
- Membeli cosmetic item.
- Membuka bonus content.

### Lantern Fragment

Collectible utama yang berkaitan dengan story progression.

### Memory Fragment

Collectible tersembunyi yang membuka cerita masa lalu Poci.

### Healing Soul

Memulihkan health.

### Secret Collectible

Collectible khusus yang meningkatkan level completion.

Gunakan unique ID untuk collectible yang hanya dapat
dikumpulkan satu kali.

## 11. Enemy System

Gunakan reusable enemy component dan state machine.

### Enemy Types

#### Tuyul

- Ground enemy.
- Bergerak secara patrol.
- Dapat mencuri spirit energy dalam jumlah terbatas.

#### Kuntilanak

- Flying enemy.
- Bergerak secara horizontal atau vertikal.
- Melakukan serangan berdasarkan proximity.

#### Bayangan Arwah

- Enemy yang muncul dari area gelap.
- Memiliki pola gerakan sederhana.

#### Genderuwo

- Heavy enemy.
- Bergerak lambat.
- Memiliki area attack.

### Enemy States

- Idle
- Patrol
- Detect
- Chase
- Attack
- Hurt
- Stunned
- Return
- Dead

Setiap enemy harus memiliki attack telegraph
yang mudah dipahami pemain.

Enemy tidak boleh menyerang tanpa visual warning.

## 12. Combat System

Combat harus sederhana dan tidak terlalu dominan.

### Attack Methods

- Jump stomp.
- Ground slam.
- Ghost dash pada enemy tertentu.
- Environmental interaction.

### Combat Feedback

- Hit flash.
- Short hit-stop.
- Knockback.
- Particle effects.
- Sound effects.
- Optional screen shake.
- Enemy defeat animation.

Tidak menggunakan gore atau kekerasan realistis.

## 13. World Structure

### World 1: Kampung Sunyi

- Tutorial.
- Basic movement.
- Basic enemies.
- Jumping challenges.
- Unlock double jump.

### World 2: Hutan Bambu

- Vertical platforming.
- Moving platforms.
- Environmental puzzles.
- Unlock charged jump.

### World 3: Pemakaman Tua

- Hidden passages.
- Haunted platforms.
- Unlock ghost dash.

### World 4: Candi Terlarang

- Mechanical puzzles.
- Ancient traps.
- Destructible platforms.
- Unlock ground slam.

### World 5: Alam Arwah

- Floating islands.
- Spirit platforms.
- Gravity variation.
- Unlock spirit phase.
- Final boss.

Target full release:

- 5 worlds.
- 8–10 levels per world.
- 1 boss per world.
- Secret levels.
- Optional challenge levels.

## 14. Level Design System

Setiap level memiliki:

- Start point.
- Primary route.
- Optional exploration route.
- Collectibles.
- Enemies.
- Environmental hazards.
- Checkpoints.
- Secret area.
- Exit portal.

### Level Components

- Static platform.
- Moving platform.
- Falling platform.
- Breakable platform.
- Spirit platform.
- Bounce platform.
- Switch.
- Moving obstacle.
- Locked gate.
- Portal.
- Hidden passage.
- Damage zone.
- Respawn zone.

### Level Design Rules

- Introduce mechanic secara aman.
- Teach mechanic melalui gameplay.
- Combine mechanic dengan tantangan sebelumnya.
- Reward exploration.
- Hindari blind jump.
- Hindari unfair enemy placement.
- Hindari mandatory pixel-perfect jump.

Target durasi level normal: 3–7 menit.

## 15. Checkpoint System

Gunakan lentera spiritual sebagai checkpoint.

Ketika checkpoint aktif:

- Save checkpoint position.
- Play activation animation.
- Play spiritual sound.
- Update respawn location.
- Store collectible state sesuai rules.

Checkpoint harus mudah dikenali secara visual.

Checkpoint progress disimpan selama sesi level aktif.
Save permanen dilakukan ketika level selesai.

## 16. Boss System

Setiap world memiliki boss dengan karakteristik unik.

### Boss Examples

- Raja Tuyul.
- Penjaga Hutan Bambu.
- Ratu Kuntilanak.
- Penjaga Candi.
- Raja Arwah.

### Boss Requirements

- Multiple attack patterns.
- Clear attack telegraph.
- Vulnerability window.
- Phase transition.
- Boss health indicator.
- Unique arena.
- Unique soundtrack.
- Reward after defeat.

Boss difficulty meningkat secara bertahap.

## 17. Camera System

Gunakan Camera2D dengan konfigurasi:

- Smooth follow.
- Horizontal look-ahead.
- Vertical dead zone.
- Level boundaries.
- Camera limit.
- Contextual zoom.
- Optional screen shake.
- Boss arena camera lock.

Camera tidak boleh terlalu cepat mengikuti
setiap gerakan lompatan kecil Poci.

Prioritaskan kenyamanan visual dan visibility
area di depan pemain.

## 18. Level Progression

Setiap level memiliki informasi:

- Locked / unlocked.
- Completed.
- Completion percentage.
- Spirit energy collected.
- Secret collectibles found.
- Best completion time.
- Star rating.

### Star Rating

- Star 1: Complete level.
- Star 2: Collect target spirit energy.
- Star 3: Discover designated secret collectible.

Level berikutnya terbuka setelah level sebelumnya
berhasil diselesaikan.

Star tidak boleh menjadi hambatan wajib untuk
menyelesaikan main story.

## 19. Cosmetic System

Cosmetic tidak memberikan advantage terhadap gameplay.

### Cosmetic Categories

- Shroud color.
- Face expression.
- Head knot style.
- Ghost aura.
- Jump particle.
- Dash trail.
- Lantern appearance.

### Example Skins

- Classic Poci.
- Poci Pastel.
- Poci Sakura.
- Poci Moonlight.
- Poci Batik.
- Poci Golden.

Setiap cosmetic memiliki:

- Unique ID.
- Preview.
- Unlock condition.
- Price jika diperlukan.
- Equipped state.

## 20. Save System

Gunakan local persistent storage melalui user://.

Data yang disimpan:

- Save version.
- Unlocked worlds.
- Unlocked levels.
- Completed levels.
- Collected spirit energy.
- Collected memory fragments.
- Unlocked abilities.
- Owned cosmetics.
- Equipped cosmetics.
- Best completion times.
- Audio settings.
- Control settings.
- Accessibility settings.

### Requirements

- Automatic saving.
- Atomic save operation.
- Backup save.
- Corrupted save recovery.
- Save data migration.
- Reset progress dengan confirmation.
- Save setelah transaksi dan level completion.

Cloud save dapat ditambahkan pada fase berikutnya.

## 21. Audio System

Pisahkan audio menjadi bus:

- Master.
- Music.
- SFX.
- Ambient.
- UI.

Support:

- Individual volume control.
- Mute.
- Music transition.
- Ambient looping.
- Positional audio jika diperlukan.
- Audio pooling.

Gunakan musik bernuansa Indonesia dengan instrumen
seperti bambu, gamelan ringan, kendang, dan suling.

## 22. Scene Architecture

/scenes
    /boot
    /menu
    /world_map
    /levels
    /player
    /enemies
    /bosses
    /components
    /interactables
    /collectibles
    /ui
    /effects

/scripts
    /core
    /controllers
    /components
    /state_machine
    /services
    /utilities

/resources
    /player
    /enemies
    /abilities
    /levels
    /worlds
    /cosmetics

/assets
    /characters
    /environment
    /animations
    /tilesets
    /particles
    /ui
    /audio
    /fonts

/localization

/tests

## 23. Core Architecture

Gunakan modular architecture berbasis:

- Scene composition.
- Reusable components.
- Signals.
- Resource-based configuration.
- State machines.
- Event-driven communication.

### Autoload Services

- GameManager.
- SceneManager.
- SaveManager.
- AudioManager.
- ProgressionManager.
- SettingsManager.
- LocalizationManager.

### Reusable Components

- HealthComponent.
- HitboxComponent.
- HurtboxComponent.
- MovementComponent.
- AbilityComponent.
- InteractionComponent.
- CollectibleComponent.
- CheckpointComponent.
- StateMachine.

Hindari penggunaan singleton untuk setiap gameplay object.

## 24. Data-Driven Configuration

Gunakan custom Godot Resources:

- PlayerConfig.
- EnemyConfig.
- AbilityConfig.
- LevelConfig.
- WorldConfig.
- CollectibleConfig.
- CosmeticConfig.
- BossConfig.

Level, enemy, ability, dan cosmetic baru harus dapat
ditambahkan tanpa mengubah core game system.

## 25. Performance Requirements

- Target 60 FPS pada perangkat target.
- Support fallback 30 FPS jika diperlukan.
- Texture atlas.
- Object pooling untuk frequent effects.
- Efficient collision layers.
- Visibility-based processing.
- Batched rendering.
- Limit transparent overdraw.
- Optimized particle systems.
- Efficient scene loading.
- Monitor memory usage.
- Hindari unnecessary per-frame processing.

Gunakan Compatibility renderer sebagai baseline
dan lakukan pengujian pada perangkat Android target.

## 26. Accessibility

- Adjustable control size.
- Adjustable control opacity.
- Left-handed control layout.
- Screen shake toggle.
- Reduced motion.
- Haptic feedback toggle.
- High visibility mode.
- Subtitle support.
- Indonesian and English localization.
- Informasi penting tidak bergantung pada warna saja.

## 27. Monetization

Game harus tetap nyaman dimainkan tanpa pembelian.

Optional monetization:

- Cosmetic purchases.
- Premium cosmetic bundle.
- Optional rewarded ads.
- One-time ad removal jika iklan ditambahkan.

Restrictions:

- No pay-to-win.
- No forced ads during gameplay.
- No loot boxes.
- No mandatory energy system.
- No paid ability progression.
- No online requirement untuk main campaign.

Monetization bukan prioritas MVP.

## 28. Development Roadmap

### Phase 1: Core Prototype

- Player controller.
- State machine.
- Camera.
- Basic platforms.
- Mobile controls.
- Basic enemy.
- Health system.
- Checkpoint.
- Greybox test level.

### Phase 2: Vertical Slice

- Final Poci character.
- Character animations.
- Complete level.
- Environment art.
- Collectibles.
- Sound effects.
- Gameplay HUD.
- Complete gameplay flow.

### Phase 3: MVP

- World 1.
- 8–10 playable levels.
- 3 enemy types.
- 1 boss.
- Main menu.
- World map.
- Level selection.
- Save system.
- Settings.
- Basic cosmetics.

### Phase 4: Full Release

- Remaining worlds.
- Advanced abilities.
- Additional bosses.
- Secret levels.
- Additional cosmetics.
- Localization.
- Performance optimization.
- Device testing.

## 29. Acceptance Criteria

Game MVP dianggap selesai apabila:

- Player controller responsif dan konsisten.
- Mobile multi-touch berjalan dengan baik.
- Semua level dapat diselesaikan.
- Checkpoint dan respawn berfungsi.
- Save data tetap tersedia setelah restart.
- Tidak terdapat progression blocker.
- Collision dan damage berjalan konsisten.
- Gameplay dapat dimainkan secara offline.
- UI menyesuaikan berbagai screen ratio.
- Performance memenuhi target perangkat.
- Tidak terdapat placeholder pada release assets.

## 30. Development Instructions

- Implement secara bertahap.
- Prioritaskan playable prototype.
- Jangan membangun seluruh world sekaligus.
- Gunakan reusable dan modular components.
- Jangan hardcode level progression.
- Pisahkan gameplay logic dari presentation.
- Dokumentasikan setiap public interface.
- Gunakan placeholder asset pada prototype.
- Ganti placeholder dengan final asset setelah
  gameplay mechanics tervalidasi.
- Lakukan playtesting setiap milestone.
- Pastikan setiap fase menghasilkan build
  yang dapat dimainkan.

