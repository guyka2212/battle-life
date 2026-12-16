"""Small DSP kit for Battle Life's synthesised sounds (numpy + scipy only, no samples).

Everything takes and returns float64 mono arrays at SR. All randomness goes through a
numpy Generator that the caller seeds, so a sound is bit-identical every run.
"""
import numpy as np
from scipy import signal

SR = 48000


def secs(n):
    return int(round(n * SR))


def t_axis(dur):
    return np.arange(secs(dur)) / SR


def pad(x, dur):
    n = secs(dur)
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


def mix(*parts):
    """Sum arrays of different lengths, each optionally (array, offset_seconds, gain)."""
    items = []
    for p in parts:
        if isinstance(p, tuple):
            a, off, g = (p + (1.0,))[:3] if len(p) == 2 else p
        else:
            a, off, g = p, 0.0, 1.0
        items.append((a, secs(off), g))
    n = max(o + len(a) for a, o, _ in items)
    out = np.zeros(n)
    for a, o, g in items:
        out[o:o + len(a)] += a * g
    return out


# ---------------------------------------------------------------- sources

def noise(rng, dur):
    return rng.standard_normal(secs(dur))


def pink(rng, dur):
    n = secs(dur)
    w = rng.standard_normal(n)
    spec = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    spec /= np.sqrt(f)
    x = np.fft.irfft(spec, n)
    return x / (np.std(x) + 1e-12)


def brown(rng, dur):
    x = np.cumsum(rng.standard_normal(secs(dur)))
    x = signal.sosfilt(signal.butter(1, 20, 'hp', fs=SR, output='sos'), x)
    return x / (np.std(x) + 1e-12)


def phase_of(freq):
    """freq: scalar or per-sample array (Hz) -> running phase (radians)."""
    if np.isscalar(freq):
        return None
    return 2 * np.pi * np.cumsum(freq) / SR


def sine(freq, dur, phase0=0.0):
    t = t_axis(dur)
    if np.isscalar(freq):
        return np.sin(2 * np.pi * freq * t + phase0)
    return np.sin(phase_of(pad(freq, dur)) + phase0)


def saw(freq, dur, rng=None, detune=0.0):
    n = secs(dur)
    f = np.full(n, float(freq)) if np.isscalar(freq) else pad(freq, dur)
    ph = np.cumsum(f * (1 + detune)) / SR
    if rng is not None:
        ph += rng.random()
    return 2 * (ph % 1.0) - 1


def square(freq, dur, duty=0.5):
    n = secs(dur)
    f = np.full(n, float(freq)) if np.isscalar(freq) else pad(freq, dur)
    ph = np.cumsum(f) / SR
    return np.where((ph % 1.0) < duty, 1.0, -1.0)


def sweep(f0, f1, dur, curve=3.0):
    """Exponential-ish pitch glide from f0 to f1 (curve > 1 = fast drop then settle)."""
    t = t_axis(dur) / max(dur, 1e-9)
    k = 1 - np.exp(-curve * t)
    k /= (1 - np.exp(-curve)) if curve > 0 else 1
    return f0 + (f1 - f0) * k


# ---------------------------------------------------------------- envelopes

def env_exp(dur, decay, attack=0.0005):
    t = t_axis(dur)
    e = np.exp(-t / max(decay, 1e-5))
    if attack > 0:
        e *= np.clip(t / attack, 0, 1)
    return e


def env_adsr(dur, a, d, s, r):
    n = secs(dur)
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-6), 1.0)
    e = np.where((t >= a) & (t < a + d), 1 - (1 - s) * (t - a) / max(d, 1e-6), e)
    e = np.where(t >= a + d, s, e)
    rel = dur - r
    e = np.where(t > rel, e * np.clip((dur - t) / max(r, 1e-6), 0, 1), e)
    return e


def env_swell(dur, peak=0.5, shape=2.0):
    """Rise to the peak (fraction of dur) then fall."""
    t = t_axis(dur) / dur
    up = np.clip(t / peak, 0, 1) ** shape
    down = np.clip((1 - t) / (1 - peak), 0, 1) ** shape
    return np.minimum(up, down)


# ---------------------------------------------------------------- filters

def _sos(kind, f, order=2):
    nyq = SR / 2
    if isinstance(f, (list, tuple)):
        f = [min(max(v, 10), nyq * 0.95) for v in f]
    else:
        f = min(max(f, 10), nyq * 0.95)
    return signal.butter(order, f, kind, fs=SR, output='sos')


def lp(x, f, order=2):
    return signal.sosfilt(_sos('lowpass', f, order), x)


def hp(x, f, order=2):
    return signal.sosfilt(_sos('highpass', f, order), x)


def bp(x, f0, f1, order=2):
    return signal.sosfilt(_sos('bandpass', [f0, f1], order), x)


def reson(x, f, q):
    """Two-pole resonator (a ringing band), unity-ish peak gain."""
    b, a = signal.iirpeak(min(f, SR / 2 * 0.95), q, fs=SR)
    return signal.lfilter(b, a, x)


def sweep_bp(x, f0, f1, q=2.0, blocks=64):
    """Band-pass whose centre glides f0 -> f1 (block-wise, overlap-added)."""
    n = len(x)
    out = np.zeros(n)
    size = max(1, n // blocks)
    win = np.hanning(size * 2)
    for i in range(0, n, size):
        k = i / max(n - 1, 1)
        fc = f0 * (f1 / f0) ** k
        lo, hi = fc / (1 + 1 / q), fc * (1 + 1 / q)
        seg = x[max(0, i - size // 2): i + size + size // 2]
        y = bp(seg, lo, hi)
        w = np.hanning(len(y))
        s = max(0, i - size // 2)
        out[s:s + len(y)] += y * w
    return out


def formants(src, freqs, qs=None, gains=None):
    out = np.zeros_like(src)
    for i, f in enumerate(freqs):
        q = qs[i] if qs else 6.0
        g = gains[i] if gains else 1.0 / (i + 1)
        out += reson(src, f, q) * g
    return out


# ---------------------------------------------------------------- colour

def drive(x, amount):
    return np.tanh(x * amount) / np.tanh(amount)


def bitcrush(x, bits):
    q = 2 ** bits
    return np.round(x * q) / q


def ring(x, freq):
    return x * sine(freq, len(x) / SR)


def room_ir(rng, t60=0.6, damp=3000, early=((0.011, 0.5), (0.019, 0.35), (0.031, 0.25)), dur=None):
    """Synthetic room: a few early taps then a decaying, darkening noise tail."""
    dur = dur or t60 * 1.1
    n = secs(dur)
    t = np.arange(n) / SR
    tail = rng.standard_normal(n) * np.exp(-6.9 * t / t60)
    tail = lp(tail, damp) * 0.6 + lp(tail, damp * 0.35) * 0.4
    ir = tail * 0.25
    for d, g in early:
        i = secs(d)
        if i < n:
            ir[i] += g * (1 if rng.random() > 0.5 else -1)
    ir[0] = 1.0
    return ir


def reverb(x, rng, wet=0.2, **kw):
    ir = room_ir(rng, **kw)
    w = signal.fftconvolve(x, ir)[: len(x) + len(ir) - 1]
    dry = np.concatenate([x, np.zeros(len(w) - len(x))])
    w /= (np.max(np.abs(w)) + 1e-12)
    w *= np.max(np.abs(x)) + 1e-12
    return dry * (1 - wet) + w * wet


def delay(x, taps):
    """taps: [(seconds, gain)] simple echoes."""
    n = len(x) + secs(max(d for d, _ in taps))
    out = np.zeros(n)
    out[:len(x)] += x
    for d, g in taps:
        o = secs(d)
        out[o:o + len(x)] += x * g
    return out


# ---------------------------------------------------------------- finishing

def fade(x, fin=0.0008, fout=0.01):
    x = x.copy()
    a, b = secs(fin), secs(fout)
    if a > 0:
        x[:a] *= np.linspace(0, 1, a)
    if b > 0 and b < len(x):
        x[-b:] *= np.linspace(1, 0, b)
    return x


def trim(x, floor_db=-62):
    """Cut the silent end."""
    thr = np.max(np.abs(x)) * 10 ** (floor_db / 20)
    idx = np.nonzero(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[: idx[-1] + secs(0.005)]


def norm(x, peak_db=-1.0):
    m = np.max(np.abs(x)) + 1e-12
    return x / m * 10 ** (peak_db / 20)


def loopify(x, xfade):
    """Seamless loop: the last xfade seconds are cross-faded into the start, then cut."""
    n = secs(xfade)
    body = x[:-n].copy()
    tail = x[-n:]
    w = np.linspace(0, 1, n)
    body[:n] = body[:n] * np.sqrt(w) + tail * np.sqrt(1 - w)
    return body


def wrap_tail(x, loop_len):
    """Music: fold everything past loop_len back onto the start (reverb tails ring into bar 1)."""
    n = secs(loop_len)
    out = x[:n].copy()
    rest = x[n:]
    while len(rest):
        k = min(len(rest), n)
        out[:k] += rest[:k]
        rest = rest[k:]
    return out
