"""Synthesizes authentic Downwell-style 8-bit chiptune SFX and music loops.

All files are 44100 Hz, 16-bit signed PCM mono WAVs with soft attack/release
envelopes and conservative normalization (zero clipping, zero harsh screech).
"""
import math
import os
import random
import struct
import wave

SR = 44100


def pulse_wave(phase, duty=0.25):
    return 1.0 if (phase % 1.0) < duty else -1.0


def tri_wave(phase):
    p = phase % 1.0
    return 4.0 * p - 1.0 if p < 0.5 else 3.0 - 4.0 * p


def clamp_sample(x):
    return max(-1.0, min(1.0, x))


def apply_fade(samples, attack_ms=3.0, release_ms=6.0):
    att = max(1, int(SR * attack_ms / 1000.0))
    rel = max(1, int(SR * release_ms / 1000.0))
    n = len(samples)
    for i in range(min(att, n)):
        samples[i] *= i / att
    for i in range(min(rel, n)):
        samples[n - 1 - i] *= i / rel
    return samples


def normalize(samples, peak_target=0.68):
    mx = max((abs(s) for s in samples), default=1.0)
    if mx > 1e-6:
        scale = peak_target / mx
        return [s * scale for s in samples]
    return samples


def write_wav(path, samples):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        raw = bytearray()
        for s in samples:
            val = int(round(clamp_sample(s) * 32767.0))
            raw += struct.pack("<h", val)
        wf.writeframes(bytes(raw))


def midi_to_hz(midi):
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def gen_gunboot():
    """Snappy downward 25% pulse sweep (620 -> 140 Hz) + tiny 25ms crunch."""
    dur = 0.12
    n = int(SR * dur)
    out = []
    phase = 0.0
    rng = random.Random(101)
    held_noise = 0.0
    step_div = max(1, SR // 3200)
    for i in range(n):
        t = i / SR
        u = t / dur
        freq = 620.0 * ((140.0 / 620.0) ** (u ** 0.75))
        phase += freq / SR
        tone = pulse_wave(phase, 0.25) * math.exp(-u * 4.2)
        if i % step_div == 0:
            held_noise = rng.uniform(-1.0, 1.0)
        noise_env = max(0.0, 1.0 - t / 0.028)
        out.append(0.75 * tone + 0.35 * held_noise * noise_env)
    return normalize(apply_fade(out, 2.0, 8.0), 0.65)


def gen_explosion():
    """Warm stepped low-frequency 8-bit LFSR noise + bass square drop. Zero screech."""
    dur = 0.30
    n = int(SR * dur)
    out = []
    phase = 0.0
    rng = random.Random(202)
    held_noise = 0.0
    next_hold = 0
    lp = 0.0
    for i in range(n):
        t = i / SR
        u = t / dur
        # Stepped sample-and-hold noise slowing from 3500 Hz down to 1100 Hz
        hold_hz = 3500.0 - 2400.0 * u
        if i >= next_hold:
            held_noise = rng.uniform(-1.0, 1.0)
            next_hold = i + max(1, int(SR / hold_hz))
        # Gentle 1-pole low-pass to remove brittle upper harmonics
        lp = lp * 0.65 + held_noise * 0.35

        # Punchy bass square drop 160 Hz -> 38 Hz
        freq = 160.0 * ((38.0 / 160.0) ** (u ** 0.65))
        phase += freq / SR
        bass = pulse_wave(phase, 0.50) * math.exp(-u * 3.8)
        noise_part = lp * math.exp(-u * 3.0)
        out.append(0.55 * noise_part + 0.55 * bass)
    return normalize(apply_fade(out, 2.5, 18.0), 0.68)


def gen_gem():
    """Sparkly 2-note 8-bit crystal pickup: B5 (988 Hz) -> E6 (1319 Hz)."""
    dur = 0.20
    n = int(SR * dur)
    split = int(SR * 0.065)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 987.77 if i < split else 1318.51
        phase += freq / SR
        env = math.exp(-max(0.0, t - (0.0 if i < split else 0.065)) * 12.0)
        sig = 0.7 * pulse_wave(phase, 0.25) + 0.3 * tri_wave(phase * 2.0)
        out.append(sig * env)
    return normalize(apply_fade(out, 2.0, 12.0), 0.64)


def gen_stomp():
    """Bouncy Downwell head-stomp: 30ms low thump + rising spring bounce (220 -> 660 Hz)."""
    dur = 0.16
    n = int(SR * dur)
    out = []
    phase = 0.0
    rng = random.Random(303)
    held = 0.0
    for i in range(n):
        t = i / SR
        u = t / dur
        if t < 0.032:
            if i % 16 == 0:
                held = rng.uniform(-1.0, 1.0)
            crunch = held * (1.0 - t / 0.032) * 0.6
        else:
            crunch = 0.0
        freq = 220.0 + 440.0 * (u ** 0.85)
        phase += freq / SR
        spring = (0.65 * tri_wave(phase) + 0.35 * pulse_wave(phase, 0.25)) * math.exp(-u * 2.8)
        out.append(crunch + spring)
    return normalize(apply_fade(out, 2.0, 10.0), 0.66)


def gen_upgrade():
    """Triumphant 4-note 8-bit powerup arpeggio: C5 -> E5 -> G5 -> C6."""
    notes = [72, 76, 79, 84]
    durs = [0.085, 0.085, 0.085, 0.195]
    out = []
    phase_p = 0.0
    phase_t = 0.0
    for midi, nd in zip(notes, durs):
        f = midi_to_hz(midi)
        cnt = int(SR * nd)
        for i in range(cnt):
            u = i / cnt
            phase_p += f / SR
            phase_t += (f * 0.5) / SR
            env = math.exp(-u * (2.6 if nd > 0.12 else 1.4))
            sig = 0.68 * pulse_wave(phase_p, 0.25) + 0.32 * tri_wave(phase_t)
            out.append(sig * env)
    return normalize(apply_fade(out, 3.0, 18.0), 0.66)


def gen_gameover():
    """Retro descending 4-note defeat riff: E4 -> Eb4 -> D4 -> C4 with vibrato."""
    notes = [64, 63, 62, 60]
    durs = [0.14, 0.14, 0.14, 0.30]
    out = []
    phase = 0.0
    for idx, (midi, nd) in enumerate(zip(notes, durs)):
        base_f = midi_to_hz(midi)
        cnt = int(SR * nd)
        for i in range(cnt):
            t = i / SR
            u = i / cnt
            vib = 1.0 + (0.015 * math.sin(2.0 * math.pi * 6.5 * t) if idx == 3 else 0.0)
            phase += (base_f * vib) / SR
            env = math.exp(-u * (2.5 if idx == 3 else 1.2))
            sig = 0.72 * pulse_wave(phase, 0.50) + 0.28 * tri_wave(phase * 0.5)
            out.append(sig * env)
    return normalize(apply_fade(out, 3.0, 24.0), 0.65)


def gen_reload():
    """Tiny crisp 2-blip recharge chirp: G5 -> C6."""
    notes = [79, 84]
    durs = [0.045, 0.055]
    out = []
    phase = 0.0
    for midi, nd in zip(notes, durs):
        f = midi_to_hz(midi)
        cnt = int(SR * nd)
        for i in range(cnt):
            u = i / cnt
            phase += f / SR
            env = math.exp(-u * 2.5)
            out.append(pulse_wave(phase, 0.25) * env)
    return normalize(apply_fade(out, 2.0, 8.0), 0.45)


def gen_shield():
    """Metallic retro forcefield deflect chime: A5 -> E5 -> C5."""
    notes = [81, 76, 72]
    durs = [0.075, 0.075, 0.11]
    out = []
    p1 = 0.0
    p2 = 0.0
    for midi, nd in zip(notes, durs):
        f = midi_to_hz(midi)
        cnt = int(SR * nd)
        for i in range(cnt):
            u = i / cnt
            p1 += f / SR
            p2 += (f * 1.5) / SR
            env = math.exp(-u * 3.2)
            out.append((0.65 * pulse_wave(p1, 0.125) + 0.35 * pulse_wave(p2, 0.5)) * env)
    return normalize(apply_fade(out, 2.0, 14.0), 0.65)


def gen_music_shaft():
    """Energetic 150 BPM D-minor chiptune loop (12.8s seamless 8-bar loop)."""
    # 128 sixteenth notes * 0.10s = 12.8s exactly (150 BPM)
    step_dur = 0.10
    steps = 128
    # D minor chord progression across 8 bars (16 steps per bar): Dm, Dm, Bb, C, Dm, F, Gm, A7
    bar_chords = [
        [50, 53, 57],  # Dm
        [50, 53, 57],  # Dm
        [46, 50, 53],  # Bb
        [48, 52, 55],  # C
        [50, 53, 57],  # Dm
        [53, 57, 60],  # F
        [43, 46, 50],  # Gm
        [45, 49, 52],  # A
    ]
    melody_pattern = [
        62, -1, 65, -1, 69, -1, 65, 67, 69, -1, 72, -1, 69, -1, 65, -1,
        62, -1, 65, -1, 69, -1, 74, -1, 72, -1, 69, -1, 67, -1, 65, -1,
        58, -1, 62, -1, 65, -1, 62, 65, 67, -1, 70, -1, 69, -1, 65, -1,
        60, -1, 64, -1, 67, -1, 72, -1, 71, -1, 69, -1, 67, -1, 64, -1,
        62, -1, 69, -1, 65, -1, 72, -1, 74, -1, 72, 69, 65, -1, 67, -1,
        65, -1, 69, -1, 72, -1, 77, -1, 76, -1, 72, -1, 69, -1, 65, -1,
        67, -1, 70, -1, 74, -1, 70, -1, 69, -1, 67, -1, 65, -1, 62, -1,
        64, -1, 67, -1, 69, -1, 73, -1, 76, -1, 73, -1, 69, -1, 64, -1,
    ]
    out = []
    p_lead = 0.0
    p_bass = 0.0
    p_arp = 0.0
    rng = random.Random(404)
    held_hat = 0.0

    for s in range(steps):
        bar = s // 16
        in_bar = s % 16
        chord = bar_chords[bar]
        bass_midi = chord[0] - 12 if in_bar % 2 == 0 else chord[0]
        arp_midi = chord[in_bar % 3] + 12
        lead_midi = melody_pattern[s]

        cnt = int(SR * step_dur)
        f_bass = midi_to_hz(bass_midi)
        f_arp = midi_to_hz(arp_midi)
        f_lead = midi_to_hz(lead_midi) if lead_midi > 0 else 0.0

        is_kick = (in_bar % 4 == 0)
        is_hat = (in_bar % 4 == 2)

        for i in range(cnt):
            u = i / cnt
            p_bass += f_bass / SR
            p_arp += f_arp / SR
            bass = tri_wave(p_bass) * math.exp(-u * 1.6) * 0.55
            arp = pulse_wave(p_arp, 0.125) * math.exp(-u * 3.5) * 0.22

            if f_lead > 0.0:
                p_lead += f_lead / SR
                lead = pulse_wave(p_lead, 0.25) * math.exp(-u * 2.0) * 0.42
            else:
                lead = 0.0

            perc = 0.0
            if is_kick and u < 0.45:
                kf = 140.0 * ((45.0 / 140.0) ** (u / 0.45))
                perc += tri_wave((i / SR) * kf) * (1.0 - u / 0.45) * 0.50
            if is_hat and u < 0.25:
                if i % 10 == 0:
                    held_hat = rng.uniform(-1.0, 1.0)
                perc += held_hat * (1.0 - u / 0.25) * 0.18

            out.append(bass + arp + lead + perc)

    # Smooth cross-boundary fade of 3ms for click-free loop
    return normalize(apply_fade(out, 3.0, 3.0), 0.40)


def gen_music_safezone():
    """Chill atmospheric 112.5 BPM retro SafeZone loop (12.8s seamless 6-bar/48-beat loop)."""
    # 64 eighth notes * 0.20s = 12.8s
    step_dur = 0.20
    steps = 64
    chords = [
        [48, 55, 60, 64],  # Cmaj7 bass/arp
        [45, 52, 57, 60],  # Am7
        [41, 48, 53, 57],  # Fmaj7
        [43, 50, 55, 59],  # G6
    ]
    out = []
    p_bass = 0.0
    p_arp = 0.0
    p_pad = 0.0
    for s in range(steps):
        chord = chords[(s // 16) % 4]
        in_bar = s % 16
        f_bass = midi_to_hz(chord[0])
        f_arp = midi_to_hz(chord[(in_bar % 4)] + 12)
        f_pad = midi_to_hz(chord[2] + 12)
        cnt = int(SR * step_dur)
        for i in range(cnt):
            u = i / cnt
            p_bass += f_bass / SR
            p_arp += f_arp / SR
            p_pad += f_pad / SR
            bass = tri_wave(p_bass) * math.exp(-u * 1.1) * 0.52
            arp = pulse_wave(p_arp, 0.25) * math.exp(-u * 3.0) * 0.26
            pad = tri_wave(p_pad) * 0.20
            out.append(bass + arp + pad)
    return normalize(apply_fade(out, 4.0, 4.0), 0.35)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    items = [
        ("SW_8bit_Gunboot.wav", gen_gunboot),
        ("SW_8bit_Explosion.wav", gen_explosion),
        ("SW_8bit_Gem.wav", gen_gem),
        ("SW_8bit_Stomp.wav", gen_stomp),
        ("SW_8bit_Upgrade.wav", gen_upgrade),
        ("SW_8bit_GameOver.wav", gen_gameover),
        ("SW_8bit_Reload.wav", gen_reload),
        ("SW_8bit_Shield.wav", gen_shield),
        ("SW_8bit_MusicShaft.wav", gen_music_shaft),
        ("SW_8bit_MusicSafeZone.wav", gen_music_safezone),
    ]
    for fname, fn in items:
        out_path = os.path.join(here, fname)
        samples = fn()
        write_wav(out_path, samples)
        print(f"Wrote {out_path} ({len(samples)/SR:.2f}s)")


if __name__ == "__main__":
    main()
