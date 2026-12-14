#!/usr/bin/env python3
"""
Step 7: Synthesizes all remaining Music tracks (14 OGG Vorbis seamless loops),
Ambient loops (13 OGG Vorbis seamless loops), and Sound Effects (41 WAV 44.1kHz
files across Player, Enemy/Boss, Collectible, Interaction, and UI) per
ASSET_LIST.md Section 20.
"""

import math
import random
import sys
from pathlib import Path

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source/audio"))
from generate_audio import SR, SRC_WAV, add_tone_stereo, env_ad, wav_to_ogg, write_wav_mono, write_wav_stereo


def save_music_track(name: str, bpm: float, beats: int, scale: list[float], style: str) -> None:
    beat = 60.0 / bpm
    dur = beats * beat
    n = int(dur * SR)
    left = [0.0] * n
    right = [0.0] * n

    bars = beats // 4
    is_boss = "boss" in style
    is_slow = style in ("emotional", "cemetery", "ending")

    for bar in range(bars):
        base_b = bar * 4.0
        root = scale[bar % min(4, len(scale))] * 0.5
        add_tone_stereo(left, right, base_b * beat, 3.0 * beat, root, 0.20, pan=0.0, instrument="gong")

        # Gamelan / bonang ostinato
        step = 0.25 if is_boss else (1.0 if is_slow else 0.5)
        k = 0
        t_off = 0.0
        while t_off < 4.0 - 1e-5:
            idx = (bar * 3 + k * (2 if is_boss else 1)) % len(scale)
            pan = -0.32 if k % 2 == 0 else 0.32
            add_tone_stereo(left, right, (base_b + t_off) * beat, 1.2 * beat, scale[idx], 0.14, pan=pan, instrument="gamelan")
            t_off += step
            k += 1

        # Suling bamboo flute phrase
        m1 = scale[(bar * 2 + 2) % len(scale)] * (2.0 if not is_boss else 1.5)
        m2 = scale[(bar * 2 + 4) % len(scale)] * (2.0 if not is_boss else 1.5)
        add_tone_stereo(left, right, (base_b + 0.5) * beat, 1.5 * beat, m1, 0.17, pan=0.12, instrument="suling")
        add_tone_stereo(left, right, (base_b + 2.5) * beat, 1.2 * beat, m2, 0.16, pan=-0.10, instrument="suling")

        # Kendang light percussion
        if not is_slow:
            hits = [(0.0, 115.0, 0.15), (1.0, 170.0, 0.10), (2.0, 125.0, 0.13), (3.0, 185.0, 0.10)]
            if is_boss:
                hits += [(0.5, 195.0, 0.09), (1.5, 155.0, 0.11), (2.5, 205.0, 0.10), (3.5, 165.0, 0.11)]
            for off, kf, ka in hits:
                add_tone_stereo(left, right, (base_b + off) * beat, 0.16, kf, ka, pan=-0.15, instrument="kendang")

    wav_p = SRC_WAV / f"{name}.wav"
    ogg_p = ROOT / "audio/music" / f"{name}.ogg"
    write_wav_stereo(wav_p, left, right, peak=0.76)
    wav_to_ogg(wav_p, ogg_p)


def build_all_music() -> None:
    pelog = [261.63, 277.18, 329.63, 392.00, 415.30, 523.25]
    slendro = [261.63, 293.66, 349.23, 392.00, 440.00, 523.25]
    mystic = [220.00, 246.94, 293.66, 329.63, 392.00, 440.00]
    bright = [293.66, 329.63, 392.00, 440.00, 523.25, 587.33]

    tracks = [
        ("music_world_map", 88.0, 24, slendro, "map"),
        ("music_world_bamboo_forest", 92.0, 24, slendro, "forest"),
        ("music_world_cemetery", 76.0, 24, pelog, "cemetery"),
        ("music_world_ancient_temple", 84.0, 24, pelog, "temple"),
        ("music_world_spirit", 86.0, 24, bright, "spirit"),
        ("music_boss_raja_tuyul", 128.0, 32, pelog, "boss_tuyul"),
        ("music_boss_forest", 124.0, 32, slendro, "boss_forest"),
        ("music_boss_cemetery", 120.0, 32, mystic, "boss_cemetery"),
        ("music_boss_temple", 126.0, 32, pelog, "boss_temple"),
        ("music_boss_final", 132.0, 32, bright, "boss_final"),
        ("music_victory", 116.0, 16, bright, "victory"),
        ("music_story_emotional", 72.0, 24, mystic, "emotional"),
        ("music_ending", 80.0, 24, slendro, "ending"),
        ("music_credits", 104.0, 24, bright, "credits"),
    ]
    for name, bpm, beats, sc, st in tracks:
        save_music_track(name, bpm, beats, sc, st)
    print(f"Built {len(tracks)} OGG music tracks.")


def build_all_ambient() -> None:
    ambients = [
        ("ambient_night_crickets", 8.0, 0.985, 4200.0, "crickets"),
        ("ambient_gentle_wind", 8.0, 0.992, 0.0, "wind"),
        ("ambient_bamboo_movement", 8.0, 0.988, 620.0, "bamboo"),
        ("ambient_tree_leaves", 8.0, 0.960, 0.0, "leaves"),
        ("ambient_night_birds", 8.0, 0.985, 1450.0, "birds"),
        ("ambient_distant_owl", 8.0, 0.990, 380.0, "owl"),
        ("ambient_river_flowing", 8.0, 0.930, 0.0, "water"),
        ("ambient_waterfall", 8.0, 0.880, 0.0, "water"),
        ("ambient_light_rain", 8.0, 0.820, 0.0, "rain"),
        ("ambient_spiritual_whisper", 8.0, 0.988, 528.0, "spirit"),
        ("ambient_magical_forest", 8.0, 0.980, 880.0, "spirit"),
        ("ambient_ancient_temple", 8.0, 0.993, 220.0, "spirit"),
        ("ambient_spirit_world", 8.0, 0.986, 660.0, "spirit"),
    ]
    for idx, (name, dur, alpha_lp, tone_f, mode) in enumerate(ambients):
        rng = random.Random(300 + idx)
        n = int(dur * SR)
        left, right = [0.0] * n, [0.0] * n
        lpl = lpr = 0.0
        for i in range(n):
            t = i / SR
            swell = 0.70 + 0.30 * math.sin(2.0 * math.pi * t / dur)
            lpl = alpha_lp * lpl + (1.0 - alpha_lp) * rng.uniform(-1.0, 1.0)
            lpr = alpha_lp * lpr + (1.0 - alpha_lp) * rng.uniform(-1.0, 1.0)
            left[i] = lpl * 0.25 * swell
            right[i] = lpr * 0.25 * swell

        if mode == "crickets":
            for s in (0.6, 2.2, 4.1, 6.0):
                si = int(s * SR)
                for k in range(int(0.22 * SR)):
                    t = k / SR
                    v = math.sin(2 * math.pi * tone_f * t) * math.sin(2 * math.pi * 36 * t) * math.sin(math.pi * k / (0.22 * SR)) * 0.08
                    left[(si + k) % n] += v
                    right[(si + k) % n] += v * 0.8
        elif mode == "bamboo":
            for s, f in [(1.2, 580.0), (1.36, 640.0), (4.8, 540.0), (5.0, 610.0)]:
                add_tone_stereo(left, right, s, 0.22, f, 0.14, pan=0.2, instrument="kendang")
        elif mode in ("birds", "owl"):
            for s, f in [(1.8, tone_f), (2.25, tone_f * 0.92), (5.5, tone_f * 0.96)]:
                add_tone_stereo(left, right, s, 0.35, f, 0.12, pan=-0.25, instrument="suling")
        elif mode == "rain":
            for _ in range(95):
                si = rng.randint(0, n - 1)
                f = rng.uniform(1200.0, 2800.0)
                for k in range(int(0.018 * SR)):
                    v = math.sin(2 * math.pi * f * (k / SR)) * math.exp(-k / (0.004 * SR)) * 0.05
                    left[(si + k) % n] += v
                    right[(si + k) % n] += v
        elif mode == "spirit":
            for b, mul in [(0.5, 1.0), (2.5, 1.25), (4.5, 1.5), (6.5, 1.25)]:
                add_tone_stereo(left, right, b, 2.4, tone_f * mul, 0.09, pan=0.15, instrument="suling")

        wav_p = SRC_WAV / f"{name}.wav"
        ogg_p = ROOT / "audio/ambient" / f"{name}.ogg"
        write_wav_stereo(wav_p, left, right, peak=0.52)
        wav_to_ogg(wav_p, ogg_p)
    print(f"Built {len(ambients)} OGG ambient loops.")


def build_remaining_sfx() -> None:
    rng = random.Random(777)

    def save_sfx(rel_path: str, samples: list[float], peak: float = 0.80) -> None:
        out = ROOT / "audio" / rel_path
        src = SRC_WAV / Path(rel_path).name
        write_wav_mono(src, samples, peak=peak)
        write_wav_mono(out, samples, peak=peak)

    def sweep_sfx(f0: float, f1: float, dur: float, noise: float = 0.0, vib: float = 0.0) -> list[float]:
        n = int(dur * SR)
        out, ph, lp = [], 0.0, 0.0
        for k in range(n):
            t = k / SR
            u = t / dur
            f = (f0 + (f1 - f0) * (u ** 0.8)) * (1.0 + vib * math.sin(2 * math.pi * 18.0 * t))
            ph += 2.0 * math.pi * f / SR
            lp = 0.88 * lp + 0.12 * rng.uniform(-1.0, 1.0)
            out.append((math.sin(ph) * 0.78 + math.sin(ph * 2.0) * 0.22 + lp * noise) * env_ad(t, 0.006, dur * 0.36))
        return out

    def chime_sfx(notes: list[tuple[float, float]], dur: float) -> list[float]:
        n = int(dur * SR)
        out = [0.0] * n
        for st, f in notes:
            si = int(st * SR)
            for k in range(n - si):
                t = k / SR
                e = env_ad(t, 0.006, 0.14)
                out[si + k] += (math.sin(2 * math.pi * f * t) + 0.25 * math.sin(4 * math.pi * f * t)) * e * 0.45
        return out

    # 20.3 Player SFX
    save_sfx("sfx/player/sfx_poci_double_jump.wav", chime_sfx([(0.0, 392.0), (0.06, 587.33), (0.12, 783.99)], 0.34))
    save_sfx("sfx/player/sfx_poci_charged_jump.wav", sweep_sfx(180.0, 820.0, 0.42, noise=0.12))
    save_sfx("sfx/player/sfx_poci_dash.wav", sweep_sfx(520.0, 210.0, 0.22, noise=0.45))
    save_sfx("sfx/player/sfx_poci_ground_slam.wav", sweep_sfx(240.0, 65.0, 0.38, noise=0.55))
    save_sfx("sfx/player/sfx_poci_spirit_phase.wav", sweep_sfx(340.0, 680.0, 0.40, vib=0.04))
    save_sfx("sfx/player/sfx_poci_victory.wav", chime_sfx([(0.0, 523.25), (0.10, 659.25), (0.20, 783.99), (0.32, 1046.5)], 0.75))
    save_sfx("sfx/player/sfx_poci_expr_happy.wav", chime_sfx([(0.0, 659.25), (0.08, 880.0)], 0.28))
    save_sfx("sfx/player/sfx_poci_expr_surprised.wav", sweep_sfx(420.0, 940.0, 0.20))
    save_sfx("sfx/player/sfx_poci_expr_scared.wav", sweep_sfx(620.0, 360.0, 0.32, vib=0.08))

    # 20.4 Enemy & Boss SFX
    save_sfx("sfx/enemy/sfx_enemy_attack.wav", sweep_sfx(440.0, 175.0, 0.22, noise=0.28))
    save_sfx("sfx/enemy/sfx_kuntilanak_voice.wav", sweep_sfx(740.0, 580.0, 0.48, vib=0.05))
    save_sfx("sfx/enemy/sfx_genderuwo_grunt.wav", sweep_sfx(145.0, 88.0, 0.34, noise=0.25))
    save_sfx("sfx/enemy/sfx_shadow_spirit_move.wav", sweep_sfx(280.0, 420.0, 0.28, noise=0.40))
    save_sfx("sfx/enemy/sfx_boss_roar.wav", sweep_sfx(190.0, 78.0, 0.68, noise=0.38, vib=0.04))
    save_sfx("sfx/enemy/sfx_boss_attack_warning.wav", chime_sfx([(0.0, 740.0), (0.12, 740.0), (0.24, 987.77)], 0.48))
    save_sfx("sfx/enemy/sfx_boss_phase_transition.wav", sweep_sfx(160.0, 880.0, 0.85, noise=0.22, vib=0.03))
    save_sfx("sfx/enemy/sfx_boss_defeat.wav", sweep_sfx(480.0, 68.0, 0.95, noise=0.35, vib=0.05))

    # 20.5 Collectible SFX
    save_sfx("sfx/collectible/sfx_spirit_large_collect.wav", chime_sfx([(0.0, 659.25), (0.06, 880.0), (0.12, 1174.66), (0.18, 1567.98)], 0.50))
    save_sfx("sfx/collectible/sfx_secret_discovered.wav", chime_sfx([(0.0, 523.25), (0.09, 659.25), (0.18, 783.99), (0.27, 987.77), (0.36, 1318.5)], 0.80))
    save_sfx("sfx/collectible/sfx_lantern_fragment_collect.wav", chime_sfx([(0.0, 587.33), (0.08, 880.0), (0.16, 1174.66)], 0.55))
    save_sfx("sfx/collectible/sfx_memory_fragment_collect.wav", chime_sfx([(0.0, 493.88), (0.10, 739.99), (0.20, 987.77), (0.30, 1479.98)], 0.68))
    save_sfx("sfx/collectible/sfx_key_collect.wav", chime_sfx([(0.0, 1046.5), (0.05, 1396.91)], 0.34))
    save_sfx("sfx/collectible/sfx_cosmetic_unlock.wav", chime_sfx([(0.0, 587.33), (0.07, 739.99), (0.14, 880.0), (0.22, 1174.66)], 0.62))

    # 20.6 Interaction SFX
    save_sfx("sfx/interaction/sfx_wooden_door_open.wav", sweep_sfx(210.0, 145.0, 0.36, noise=0.32))
    save_sfx("sfx/interaction/sfx_stone_gate_open.wav", sweep_sfx(115.0, 75.0, 0.62, noise=0.48))
    save_sfx("sfx/interaction/sfx_switch_activate.wav", chime_sfx([(0.0, 420.0), (0.05, 680.0)], 0.22))
    save_sfx("sfx/interaction/sfx_pressure_plate_activate.wav", sweep_sfx(240.0, 150.0, 0.18, noise=0.22))
    save_sfx("sfx/interaction/sfx_treasure_chest_open.wav", chime_sfx([(0.0, 392.0), (0.09, 523.25), (0.18, 659.25), (0.28, 1046.5)], 0.68))
    save_sfx("sfx/interaction/sfx_crate_break.wav", sweep_sfx(280.0, 95.0, 0.28, noise=0.65))
    save_sfx("sfx/interaction/sfx_platform_break.wav", sweep_sfx(230.0, 82.0, 0.34, noise=0.60))

    # 20.7 UI SFX
    save_sfx("ui/sfx_ui_disabled.wav", chime_sfx([(0.0, 240.0), (0.08, 195.0)], 0.22))
    save_sfx("ui/sfx_ui_menu_open.wav", sweep_sfx(340.0, 620.0, 0.16))
    save_sfx("ui/sfx_ui_menu_close.wav", sweep_sfx(580.0, 310.0, 0.16))
    save_sfx("ui/sfx_ui_toggle_on.wav", chime_sfx([(0.0, 520.0), (0.04, 780.0)], 0.14))
    save_sfx("ui/sfx_ui_toggle_off.wav", chime_sfx([(0.0, 680.0), (0.04, 440.0)], 0.14))
    save_sfx("ui/sfx_ui_slider.wav", sweep_sfx(540.0, 590.0, 0.045))
    save_sfx("ui/sfx_ui_notification.wav", chime_sfx([(0.0, 659.25), (0.08, 987.77)], 0.30))
    save_sfx("ui/sfx_ui_star_reveal.wav", chime_sfx([(0.0, 783.99), (0.06, 1046.5), (0.12, 1567.98)], 0.45))
    save_sfx("ui/sfx_ui_level_unlock.wav", chime_sfx([(0.0, 523.25), (0.08, 659.25), (0.16, 1046.5)], 0.50))
    save_sfx("ui/sfx_ui_world_unlock.wav", chime_sfx([(0.0, 440.0), (0.10, 587.33), (0.20, 739.99), (0.30, 880.0), (0.42, 1174.66)], 0.85))
    save_sfx("ui/sfx_ui_achievement.wav", chime_sfx([(0.0, 587.33), (0.08, 739.99), (0.16, 880.0), (0.26, 1174.66)], 0.65))
    print("Built all 41 remaining WAV sound effects.")


if __name__ == "__main__":
    build_all_music()
    build_all_ambient()
    build_remaining_sfx()
