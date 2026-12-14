#!/usr/bin/env python3
"""
Procedural audio synthesizer for Poci: Jalan Pulang (Phase 1 P0 Prototype).
Synthesizes original, license-free 44.1 kHz audio:
- Indonesian pentatonic (Slendro/Pelog inspired) cozy night village music (OGG Vorbis, seamless loop)
- Main menu theme (OGG Vorbis, seamless loop)
- Tropical village night ambient loop (crickets, gentle breeze, distant owl) (OGG Vorbis, seamless loop)
- Complete P0 SFX pack (player, enemy, collectibles, interactables, UI) (WAV 44.1 kHz)
"""

import array
import math
import os
import random
import subprocess
import wave
from pathlib import Path

SR = 44100
ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
SRC_WAV = ROOT / "_source" / "audio" / "wav"


def clamp(v: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def write_wav_mono(path: Path, samples: list[float], peak: float = 0.85) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mx = max((abs(s) for s in samples), default=1e-6)
    scale = (peak / mx) if mx > 1e-6 else 1.0
    pcm = array.array("h", [int(clamp(s * scale, -0.99, 0.99) * 32767) for s in samples])
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def write_wav_stereo(path: Path, left: list[float], right: list[float], peak: float = 0.85) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mx = max(max((abs(s) for s in left), default=1e-6), max((abs(s) for s in right), default=1e-6))
    scale = (peak / mx) if mx > 1e-6 else 1.0
    interleaved = array.array("h")
    for l, r in zip(left, right):
        interleaved.append(int(clamp(l * scale, -0.99, 0.99) * 32767))
        interleaved.append(int(clamp(r * scale, -0.99, 0.99) * 32767))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())


def wav_to_ogg(wav_path: Path, ogg_path: Path, quality: str = "5") -> None:
    ogg_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(wav_path),
            "-c:a", "libvorbis", "-q:a", quality,
            str(ogg_path),
        ],
        check=True,
    )


def env_ad(t: float, a: float, d: float) -> float:
    if t < 0.0:
        return 0.0
    if t < a:
        return t / max(1e-5, a)
    return math.exp(-(t - a) / max(1e-5, d))


def add_tone_stereo(
    left: list[float],
    right: list[float],
    start_s: float,
    dur_s: float,
    freq: float,
    amp: float,
    pan: float = 0.0,
    instrument: str = "gamelan",
    wrap: bool = True,
) -> None:
    n_total = len(left)
    start_i = int(start_s * SR)
    n_len = int(dur_s * SR)
    l_gain = amp * math.cos((pan + 1.0) * math.pi * 0.25)
    r_gain = amp * math.sin((pan + 1.0) * math.pi * 0.25)
    two_pi = 2.0 * math.pi

    for k in range(n_len):
        t = k / SR
        if instrument == "gamelan":
            # Soft metallic bronze bar / bonang with subtle gamelan shimmer (ombak)
            e = env_ad(t, 0.008, dur_s * 0.34)
            s = (
                0.65 * math.sin(two_pi * freq * t)
                + 0.22 * math.sin(two_pi * (freq * 1.004) * t)
                + 0.14 * math.sin(two_pi * (freq * 2.756) * t) * math.exp(-t * 9.0)
                + 0.07 * math.sin(two_pi * (freq * 5.4) * t) * math.exp(-t * 16.0)
            ) * e
        elif instrument == "suling":
            # Warm bamboo flute with gentle breath & vibrato
            fade_in = min(1.0, t / 0.09)
            fade_out = min(1.0, max(0.0, (dur_s - t) / 0.12))
            vib = 1.0 + 0.006 * math.sin(two_pi * 5.2 * t) * min(1.0, t / 0.25)
            f = freq * vib
            e = fade_in * fade_out
            s = (
                0.78 * math.sin(two_pi * f * t)
                + 0.18 * math.sin(two_pi * 2.0 * f * t)
                + 0.04 * math.sin(two_pi * 3.0 * f * t)
            ) * e
        elif instrument == "gong":
            # Deep cozy kempul / gong pulse
            e = env_ad(t, 0.03, dur_s * 0.45)
            s = (
                0.72 * math.sin(two_pi * freq * t)
                + 0.20 * math.sin(two_pi * (freq * 1.503) * t) * math.exp(-t * 2.5)
                + 0.12 * math.sin(two_pi * (freq * 2.01) * t) * math.exp(-t * 3.5)
            ) * e
        elif instrument == "kendang":
            # Soft muted hand drum tap
            e = env_ad(t, 0.004, 0.085)
            f_drop = freq * (1.0 + 0.45 * math.exp(-t * 35.0))
            s = math.sin(two_pi * f_drop * t) * e
        else:
            e = env_ad(t, 0.01, dur_s * 0.35)
            s = math.sin(two_pi * freq * t) * e

        idx = start_i + k
        if wrap:
            idx %= n_total
        elif idx >= n_total:
            break
        left[idx] += s * l_gain
        right[idx] += s * r_gain


def generate_village_music() -> None:
    """Cozy Indonesian pentatonic Kampung Sunyi loop (32 beats @ 96 BPM = 20.0s exact seamless loop)."""
    bpm = 96.0
    beat = 60.0 / bpm  # 0.625s
    beats = 32
    dur = beats * beat  # 20.0s
    n = int(dur * SR)
    left = [0.0] * n
    right = [0.0] * n

    # Soft Pelog-inspired cozy minor/mystical scale (D, Eb, F, A, Bb, C, D5, Eb5, F5, A5)
    notes = {
        "D3": 146.83, "A2": 110.00, "F3": 174.61, "G3": 196.00,
        "D4": 293.66, "E4": 329.63, "F4": 349.23, "A4": 440.00, "Bb4": 466.16, "C5": 523.25,
        "D5": 587.33, "E5": 659.25, "F5": 698.46, "A5": 880.00,
    }

    # Soft gamelan ostinato pattern (2-bar repeating cozy arpeggio)
    ostinato = [
        ("D4", 0.0, -0.35), ("A4", 0.5, 0.30), ("F4", 1.0, -0.20), ("A4", 1.5, 0.35),
        ("Bb4", 2.0, -0.30), ("A4", 2.5, 0.25), ("F4", 3.0, -0.25), ("E4", 3.5, 0.20),
    ]
    for bar in range(8):
        base = bar * 4.0
        for note, off, pan in ostinato:
            add_tone_stereo(left, right, (base + off) * beat, 1.4, notes[note], 0.16, pan=pan, instrument="gamelan")

    # Warm gong / kempul roots on bars
    gong_seq = [("D3", 0), ("A2", 4), ("Bb4", 8), ("A2", 12), ("D3", 16), ("F3", 20), ("A2", 24), ("D3", 28)]
    for note, b in gong_seq:
        f = notes[note] if note != "Bb4" else 116.54
        add_tone_stereo(left, right, b * beat, 3.2, f, 0.20, pan=0.0, instrument="gong")

    # Gentle bamboo flute (suling) melody
    melody = [
        ("A4", 1.0, 1.5), ("C5", 2.5, 0.5), ("D5", 3.0, 2.0), ("C5", 5.5, 0.5), ("A4", 6.0, 1.5),
        ("F4", 8.0, 1.5), ("A4", 9.5, 0.5), ("Bb4", 10.0, 1.5), ("A4", 11.5, 0.5), ("F4", 12.0, 2.5),
        ("A4", 16.0, 1.0), ("D5", 17.0, 1.5), ("F5", 18.5, 1.0), ("E5", 19.5, 0.5), ("D5", 20.0, 2.0),
        ("C5", 22.5, 0.5), ("A4", 23.0, 1.5), ("Bb4", 25.0, 1.0), ("A4", 26.0, 1.5), ("F4", 27.5, 1.0), ("D4", 29.0, 2.5),
    ]
    for note, start_b, len_b in melody:
        add_tone_stereo(left, right, start_b * beat, len_b * beat, notes[note], 0.22, pan=0.15, instrument="suling")

    # Soft playful kendang percussion pulse
    for bar in range(8):
        base = bar * 4.0
        for off, f, a in [(0.0, 115.0, 0.14), (1.5, 165.0, 0.09), (2.0, 130.0, 0.11), (3.5, 185.0, 0.08)]:
            add_tone_stereo(left, right, (base + off) * beat, 0.18, f, a, pan=-0.15, instrument="kendang")

    wav_path = SRC_WAV / "music_world_village.wav"
    ogg_path = ROOT / "audio" / "music" / "music_world_village.ogg"
    write_wav_stereo(wav_path, left, right, peak=0.78)
    wav_to_ogg(wav_path, ogg_path)
    print("Generated:", ogg_path)


def generate_main_menu_music() -> None:
    """Gentle dreamy main menu lullaby loop (16.0s exact seamless loop)."""
    beat = 0.75  # 80 BPM
    beats = 24
    dur = beats * beat  # 18.0s
    n = int(dur * SR)
    left = [0.0] * n
    right = [0.0] * n

    chords = [
        (0, [293.66, 349.23, 440.00, 587.33]),
        (6, [233.08, 293.66, 349.23, 466.16]),
        (12, [261.63, 329.63, 392.00, 523.25]),
        (18, [220.00, 293.66, 349.23, 440.00]),
    ]
    for start_b, freqs in chords:
        for i, f in enumerate(freqs):
            add_tone_stereo(left, right, (start_b + i * 0.75) * beat, 3.6, f, 0.14, pan=(i - 1.5) * 0.25, instrument="gamelan")
        add_tone_stereo(left, right, start_b * beat, 4.2, freqs[0] * 0.5, 0.18, pan=0.0, instrument="gong")

    lead = [(2.0, 587.33, 2.0), (4.5, 523.25, 1.5), (8.0, 466.16, 2.0), (10.5, 440.00, 1.5),
            (14.0, 523.25, 2.0), (16.5, 587.33, 1.5), (20.0, 440.00, 3.0)]
    for sb, f, lb in lead:
        add_tone_stereo(left, right, sb * beat, lb * beat, f, 0.18, pan=0.1, instrument="suling")

    wav_path = SRC_WAV / "music_main_menu.wav"
    ogg_path = ROOT / "audio" / "music" / "music_main_menu.ogg"
    write_wav_stereo(wav_path, left, right, peak=0.75)
    wav_to_ogg(wav_path, ogg_path)
    print("Generated:", ogg_path)


def generate_ambient_night() -> None:
    """Seamless 14-second Indonesian village night ambience: soft breeze + gentle crickets + distant owl."""
    rng = random.Random(42)
    dur = 14.0
    n = int(dur * SR)
    left = [0.0] * n
    right = [0.0] * n

    # Soft low-pass filtered breeze
    lp_l = 0.0
    lp_r = 0.0
    for i in range(n):
        t = i / SR
        swell = 0.65 + 0.35 * math.sin(2.0 * math.pi * t / dur)
        nl = rng.uniform(-1.0, 1.0)
        nr = rng.uniform(-1.0, 1.0)
        lp_l = 0.985 * lp_l + 0.015 * nl
        lp_r = 0.985 * lp_r + 0.015 * nr
        left[i] += lp_l * 0.18 * swell
        right[i] += lp_r * 0.18 * swell

    # Gentle tropical crickets (wrap-safe)
    cricket_events = [
        (0.5, 4180.0, -0.6), (1.8, 4220.0, 0.55), (3.4, 4150.0, -0.45),
        (5.1, 4310.0, 0.65), (7.0, 4190.0, -0.55), (9.2, 4260.0, 0.5),
        (11.3, 4170.0, -0.6), (12.8, 4240.0, 0.45),
    ]
    for start_s, f_c, pan in cricket_events:
        l_g = math.cos((pan + 1.0) * math.pi * 0.25)
        r_g = math.sin((pan + 1.0) * math.pi * 0.25)
        for pulse in range(3):
            p_start = start_s + pulse * 0.18
            p_len = int(0.11 * SR)
            s_idx = int(p_start * SR)
            for k in range(p_len):
                t = k / SR
                env = math.sin(math.pi * k / p_len) ** 1.5
                chirp = math.sin(2.0 * math.pi * f_c * t) * (0.6 + 0.4 * math.sin(2.0 * math.pi * 42.0 * t))
                idx = (s_idx + k) % n
                left[idx] += chirp * env * 0.045 * l_g
                right[idx] += chirp * env * 0.045 * r_g

    # Distant soft owl hoot around t=6.2s
    for h_start, h_dur, f0 in [(6.0, 0.22, 390.0), (6.35, 0.45, 365.0)]:
        h_len = int(h_dur * SR)
        s_idx = int(h_start * SR)
        for k in range(h_len):
            t = k / SR
            env = math.sin(math.pi * k / h_len) ** 1.4
            f = f0 * (1.0 - 0.06 * (k / h_len))
            val = math.sin(2.0 * math.pi * f * t) * env * 0.09
            idx = (s_idx + k) % n
            left[idx] += val * 0.75
            right[idx] += val * 0.45

    wav_path = SRC_WAV / "ambient_village_night.wav"
    ogg_path = ROOT / "audio" / "ambient" / "ambient_village_night.ogg"
    write_wav_stereo(wav_path, left, right, peak=0.55)
    wav_to_ogg(wav_path, ogg_path)
    print("Generated:", ogg_path)


def synth_sfx() -> None:
    rng = random.Random(101)

    def save_sfx(rel_path: str, samples: list[float], peak: float = 0.82) -> None:
        out = ROOT / "audio" / rel_path
        src = SRC_WAV / Path(rel_path).name
        write_wav_mono(src, samples, peak=peak)
        write_wav_mono(out, samples, peak=peak)
        print("Generated:", out)

    # 1. Poci hop variations 01-03 (cute soft bouncy boing-puff)
    for i, base_f in enumerate([240.0, 265.0, 225.0], 1):
        dur = 0.14
        n = int(dur * SR)
        s = []
        phase = 0.0
        for k in range(n):
            t = k / SR
            f = base_f + 160.0 * (1.0 - math.exp(-t * 28.0))
            phase += 2.0 * math.pi * f / SR
            env = env_ad(t, 0.008, 0.045)
            puff = rng.uniform(-0.12, 0.12) * math.exp(-t * 45.0)
            s.append((math.sin(phase) * 0.85 + math.sin(phase * 2.0) * 0.15 + puff) * env)
        save_sfx(f"sfx/player/sfx_poci_hop_0{i}.wav", s)

    # 2. Poci jump variations 01-03 (elastic upward jump sweep)
    for i, base_f in enumerate([270.0, 295.0, 255.0], 1):
        dur = 0.24
        n = int(dur * SR)
        s = []
        phase = 0.0
        for k in range(n):
            t = k / SR
            f = base_f * (1.0 + 1.45 * (t / dur) ** 0.75)
            phase += 2.0 * math.pi * f / SR
            env = env_ad(t, 0.01, 0.08)
            s.append((math.sin(phase) * 0.8 + math.sin(phase * 1.5) * 0.2) * env)
        save_sfx(f"sfx/player/sfx_poci_jump_0{i}.wav", s)

    # 3. Poci landing soft & hard
    for name, dur, f0, noise_amt in [("sfx_poci_land_soft.wav", 0.12, 135.0, 0.25), ("sfx_poci_land_hard.wav", 0.20, 105.0, 0.40)]:
        n = int(dur * SR)
        s = []
        lp = 0.0
        phase = 0.0
        for k in range(n):
            t = k / SR
            f = f0 * (0.55 + 0.45 * math.exp(-t * 32.0))
            phase += 2.0 * math.pi * f / SR
            lp = 0.85 * lp + 0.15 * rng.uniform(-1.0, 1.0)
            env = env_ad(t, 0.004, dur * 0.28)
            s.append((math.sin(phase) * 0.75 + lp * noise_amt) * env)
        save_sfx(f"sfx/player/{name}", s)

    # 4. Poci hurt (cute surprised downward squeak + soft bump)
    dur = 0.28
    n = int(dur * SR)
    s, phase = [], 0.0
    for k in range(n):
        t = k / SR
        f = 580.0 * math.exp(-t * 5.5) + 140.0
        phase += 2.0 * math.pi * f / SR
        env = env_ad(t, 0.008, 0.09)
        s.append((math.sin(phase) * 0.75 + math.sin(phase * 2.0) * 0.25) * env)
    save_sfx("sfx/player/sfx_poci_hurt.wav", s)

    # 5. Poci death (gentle descending ghostly chime poof)
    dur = 0.65
    n = int(dur * SR)
    s = [0.0] * n
    for idx_n, (st, f) in enumerate([(0.0, 523.25), (0.11, 440.0), (0.22, 349.23), (0.34, 261.63)]):
        si = int(st * SR)
        for k in range(int(0.28 * SR)):
            if si + k >= n:
                break
            t = k / SR
            env = env_ad(t, 0.01, 0.11)
            s[si + k] += (math.sin(2.0 * math.pi * f * t) + 0.25 * math.sin(2.0 * math.pi * f * 2.0 * t)) * env * 0.45
    save_sfx("sfx/player/sfx_poci_death.wav", s)

    # 6. Poci respawn (magical ascending spirit chime)
    dur = 0.62
    n = int(dur * SR)
    s = [0.0] * n
    for st, f in [(0.0, 349.23), (0.09, 440.0), (0.18, 523.25), (0.27, 698.46)]:
        si = int(st * SR)
        for k in range(int(0.32 * SR)):
            if si + k >= n:
                break
            t = k / SR
            env = env_ad(t, 0.008, 0.12)
            s[si + k] += (math.sin(2.0 * math.pi * f * t) + 0.3 * math.sin(2.0 * math.pi * f * 2.0 * t)) * env * 0.45
    save_sfx("sfx/player/sfx_poci_respawn.wav", s)

    # 7. Tuyul alert & laugh & enemy hurt/defeat
    dur = 0.22
    n = int(dur * SR)
    s, phase = [], 0.0
    for k in range(n):
        t = k / SR
        f = 520.0 if t < 0.09 else 760.0
        phase += 2.0 * math.pi * f / SR
        env = env_ad(t if t < 0.09 else t - 0.09, 0.005, 0.04)
        s.append(math.sin(phase) * env)
    save_sfx("sfx/enemy/sfx_tuyul_alert.wav", s)

    # Tuyul mischievous giggle
    dur = 0.45
    n = int(dur * SR)
    s = [0.0] * n
    for j, st in enumerate([0.0, 0.11, 0.22, 0.33]):
        si = int(st * SR)
        f0 = 620.0 + j * 45.0
        for k in range(int(0.095 * SR)):
            if si + k >= n:
                break
            t = k / SR
            f = f0 * (1.0 + 0.25 * math.sin(math.pi * t / 0.095))
            env = math.sin(math.pi * t / 0.095)
            s[si + k] += (0.7 * math.sin(2.0 * math.pi * f * t) + 0.3 * math.sin(4.0 * math.pi * f * t)) * env * 0.6
    save_sfx("sfx/enemy/sfx_tuyul_laugh.wav", s)

    # Enemy hurt (poppy bonk)
    dur = 0.16
    n = int(dur * SR)
    s, phase = [], 0.0
    for k in range(n):
        t = k / SR
        f = 340.0 * math.exp(-t * 16.0) + 110.0
        phase += 2.0 * math.pi * f / SR
        s.append(math.sin(phase) * env_ad(t, 0.004, 0.045))
    save_sfx("sfx/enemy/sfx_enemy_hurt.wav", s)

    # Enemy defeat (poof pop)
    dur = 0.36
    n = int(dur * SR)
    s, phase = [], 0.0
    for k in range(n):
        t = k / SR
        f = 420.0 * math.exp(-t * 7.0) + 95.0
        phase += 2.0 * math.pi * f / SR
        puff = rng.uniform(-0.35, 0.35) * math.exp(-t * 14.0)
        s.append((math.sin(phase) * 0.7 + puff) * env_ad(t, 0.005, 0.11))
    save_sfx("sfx/enemy/sfx_enemy_defeat.wav", s)

    # 8. Collectibles: Spirit pickup & Heart pickup
    dur = 0.34
    n = int(dur * SR)
    s = [0.0] * n
    for st, f in [(0.0, 880.0), (0.055, 1174.66), (0.11, 1396.91)]:
        si = int(st * SR)
        for k in range(int(0.22 * SR)):
            if si + k >= n:
                break
            t = k / SR
            env = env_ad(t, 0.005, 0.075)
            s[si + k] += (math.sin(2.0 * math.pi * f * t) + 0.25 * math.sin(4.0 * math.pi * f * t)) * env * 0.45
    save_sfx("sfx/collectible/sfx_spirit_collect_01.wav", s)

    dur = 0.42
    n = int(dur * SR)
    s = [0.0] * n
    for st, f in [(0.0, 523.25), (0.07, 659.25), (0.14, 783.99), (0.21, 1046.50)]:
        si = int(st * SR)
        for k in range(int(0.24 * SR)):
            if si + k >= n:
                break
            t = k / SR
            env = env_ad(t, 0.006, 0.09)
            s[si + k] += (math.sin(2.0 * math.pi * f * t) + 0.2 * math.sin(4.0 * math.pi * f * t)) * env * 0.42
    save_sfx("sfx/collectible/sfx_heart_collect_01.wav", s)

    # 9. Interactions: Checkpoint activate, Portal open, Portal enter
    dur = 0.75
    n = int(dur * SR)
    s = [0.0] * n
    for st, f in [(0.0, 440.0), (0.08, 587.33), (0.16, 698.46), (0.24, 880.0), (0.34, 1174.66)]:
        si = int(st * SR)
        for k in range(int(0.42 * SR)):
            if si + k >= n:
                break
            t = k / SR
            env = env_ad(t, 0.01, 0.16)
            s[si + k] += (math.sin(2.0 * math.pi * f * t) + 0.2 * math.sin(2.0 * math.pi * f * 2.75 * t) * math.exp(-t * 10.0)) * env * 0.35
    save_sfx("sfx/interaction/sfx_checkpoint_activate.wav", s)

    dur = 0.85
    n = int(dur * SR)
    s = []
    for k in range(n):
        t = k / SR
        env = math.sin(math.pi * t / dur) ** 1.1
        f = 220.0 + 340.0 * (t / dur)
        val = (
            0.5 * math.sin(2.0 * math.pi * f * t)
            + 0.3 * math.sin(2.0 * math.pi * (f * 1.5) * t)
            + 0.2 * math.sin(2.0 * math.pi * (f * 2.02) * t)
        ) * env
        s.append(val)
    save_sfx("sfx/interaction/sfx_portal_open.wav", s)

    dur = 0.72
    n = int(dur * SR)
    s = [0.0] * n
    for idx_n, f in enumerate([392.0, 493.88, 587.33, 783.99, 987.77, 1174.66]):
        si = int(idx_n * 0.075 * SR)
        for k in range(int(0.28 * SR)):
            if si + k >= n:
                break
            t = k / SR
            env = env_ad(t, 0.008, 0.10)
            s[si + k] += math.sin(2.0 * math.pi * f * t) * env * 0.35
    save_sfx("sfx/interaction/sfx_portal_enter.wav", s)

    # 10. UI SFX: Click, Back, Confirm
    for name, f0, f1, dur in [
        ("ui/sfx_ui_click_01.wav", 680.0, 520.0, 0.065),
        ("ui/sfx_ui_back_01.wav", 480.0, 320.0, 0.08),
    ]:
        n = int(dur * SR)
        s, phase = [], 0.0
        for k in range(n):
            t = k / SR
            f = f0 + (f1 - f0) * (t / dur)
            phase += 2.0 * math.pi * f / SR
            s.append(math.sin(phase) * env_ad(t, 0.003, 0.02))
        save_sfx(name, s)

    dur = 0.22
    n = int(dur * SR)
    s = [0.0] * n
    for st, f in [(0.0, 587.33), (0.065, 880.0)]:
        si = int(st * SR)
        for k in range(int(0.14 * SR)):
            if si + k >= n:
                break
            t = k / SR
            s[si + k] += math.sin(2.0 * math.pi * f * t) * env_ad(t, 0.004, 0.045) * 0.6
    save_sfx("ui/sfx_ui_confirm_01.wav", s)


if __name__ == "__main__":
    generate_village_music()
    generate_main_menu_music()
    generate_ambient_night()
    synth_sfx()
    print("All P0 audio assets generated successfully.")
