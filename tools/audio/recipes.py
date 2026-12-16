"""Recipes: one function per sound family. Each takes (rng, v) where v is the variation index
and returns a float mono array. Character comes from layered synthesis: transients, filtered
noise bodies, pitch-enveloped thumps, drive and a synthetic room."""
import numpy as np
from dsp import *  # noqa: F401,F403

# ================================================================ weapons

# per class: body band, body decay, thump Hz, thump decay, drive, crack level, room t60, tail len
GUNS = {
    'pistol':  dict(band=(500, 4200), body=0.055, thump=95, tdec=0.05, drv=2.6, crack=0.9, t60=0.45, tail=0.9, mech=4200),
    'smg':     dict(band=(700, 5200), body=0.040, thump=110, tdec=0.04, drv=2.2, crack=0.7, t60=0.40, tail=0.8, mech=5200),
    'rifle':   dict(band=(350, 3800), body=0.085, thump=72, tdec=0.07, drv=3.2, crack=1.0, t60=0.55, tail=1.2, mech=3600),
    'shotgun': dict(band=(180, 2600), body=0.150, thump=55, tdec=0.12, drv=3.6, crack=0.8, t60=0.70, tail=1.5, mech=2800),
    'sniper':  dict(band=(250, 3600), body=0.190, thump=48, tdec=0.16, drv=4.0, crack=1.3, t60=0.85, tail=1.9, mech=3000),
    'lmg':     dict(band=(300, 3300), body=0.095, thump=64, tdec=0.08, drv=3.4, crack=1.0, t60=0.55, tail=1.3, mech=3200),
}
CLASSES = ['pistol', 'smg', 'rifle', 'shotgun', 'sniper', 'lmg', 'energy']


def j(rng, x, amt=0.06):
    """Jitter a parameter by +-amt."""
    return x * (1 + (rng.random() * 2 - 1) * amt)


def gun_fire(rng, v, cls):
    if cls == 'energy':
        return energy_fire(rng, v)
    p = GUNS[cls]
    dur = p['body'] * 6 + 0.1
    # 1. supersonic crack: a few ms of bright noise
    crack = hp(noise(rng, 0.006), 2500) * env_exp(0.006, 0.0015) * p['crack']
    # 2. body: banded noise with a fast decay (the "punch")
    lo, hi = j(rng, p['band'][0], .1), j(rng, p['band'][1], .1)
    body = bp(noise(rng, dur), lo, hi) * env_exp(dur, j(rng, p['body'], .12), 0.0008) * 1.6
    # 3. low thump with a pitch drop
    tdur = p['tdec'] * 6
    th = sine(sweep(j(rng, p['thump']) * 2.4, j(rng, p['thump']), tdur, 6), tdur) * env_exp(tdur, p['tdec']) * 1.4
    # 4. mechanism click just after
    mech = reson(noise(rng, 0.03), j(rng, p['mech'], .08), 9) * env_exp(0.03, 0.006) * 0.35
    x = mix(crack, body, th, (mech, 0.012, 1.0))
    x = drive(x / (np.max(np.abs(x)) + 1e-9), p['drv'])
    x *= np.exp(-np.arange(len(x)) / SR / (p['body'] * 1.6))   # drive squashes the decay: re-impose the punch
    if cls == 'shotgun':   # a second, darker blast layer: the spread of pellets
        x = mix(x, (lp(noise(rng, 0.2), 900) * env_exp(0.2, 0.05) * 0.5, 0.004))
    x = reverb(x, rng, wet=0.14, t60=j(rng, p['t60'], .1), damp=4000)
    return fade(trim(norm(x, -0.5)))


def energy_fire(rng, v):
    dur = 0.32
    f = sweep(j(rng, 2400, .08), j(rng, 260, .1), dur, 5)
    mod = sine(f * 1.5, dur) * 600
    zap = sine(f + mod, dur) * env_exp(dur, 0.07, 0.001)
    buzz = square(f * 0.5, dur, 0.3) * env_exp(dur, 0.04) * 0.25
    crackle = bp(noise(rng, dur), 3000, 9000) * env_exp(dur, 0.02) * 0.7
    sub = sine(sweep(160, 55, 0.2, 5), 0.2) * env_exp(0.2, 0.06) * 1.0
    x = mix(zap, buzz, crackle, sub)
    x = drive(x / np.max(np.abs(x)), 2.0)
    x = reverb(x, rng, wet=0.18, t60=0.5, damp=6000)
    return fade(trim(norm(x, -0.8)))


def gun_tail(rng, v, cls):
    """Distant layer: the same shot heard far away: dark, long, with slap-back off buildings."""
    p = GUNS.get(cls, dict(tail=1.0, thump=80, band=(400, 2000)))
    dur = p['tail']
    boom = lp(noise(rng, dur), j(rng, 900 if cls != 'energy' else 1600, .15), 3) * env_exp(dur, dur * 0.18, 0.004)
    low = sine(sweep(p['thump'] * 1.3, p['thump'] * 0.8, dur, 2), dur) * env_exp(dur, dur * 0.12) * 0.6
    x = mix(boom, low)
    x = delay(x, [(j(rng, 0.11, .2), 0.45), (j(rng, 0.27, .2), 0.3), (j(rng, 0.46, .2), 0.18)])
    if cls == 'energy':
        x = mix(x, sine(sweep(900, 300, 0.6), 0.6) * env_exp(0.6, 0.15) * 0.25)
    x = reverb(x, rng, wet=0.45, t60=j(rng, 1.4, .1), damp=1500)
    return fade(trim(norm(x, -1.5)), fout=0.15)


def click(rng, f=3500, q=8, dec=0.004, dur=0.03):
    return reson(noise(rng, dur), j(rng, f, .08), q) * env_exp(dur, dec)


def scrape(rng, dur, lo=1800, hi=6000, dec=None):
    e = env_swell(dur, 0.3, 1.5) if dec is None else env_exp(dur, dec, 0.004)
    return bp(noise(rng, dur), j(rng, lo, .1), j(rng, hi, .1)) * e


def thunk(rng, f=220, dec=0.03, dur=0.12):
    return reson(noise(rng, dur), j(rng, f, .1), 4) * env_exp(dur, dec, 0.001) * 2


SIZE = {'pistol': 1.25, 'smg': 1.1, 'rifle': 1.0, 'shotgun': 0.85, 'sniper': 0.9, 'lmg': 0.8, 'energy': 1.0}


def dry_fire(rng, v, cls):
    s = SIZE[cls]
    x = mix(click(rng, 3000 * s, 10, 0.003), (click(rng, 1800 * s, 6, 0.006) * 0.6, 0.018))
    if cls == 'energy':
        x = mix(x, (sine(sweep(700, 200, 0.12), 0.12) * env_exp(0.12, 0.03) * 0.4, 0.01))
    return fade(trim(norm(reverb(x, rng, wet=0.1, t60=0.25), -3)))


def mag_out(rng, v, cls):
    s = SIZE[cls]
    if cls == 'energy':   # cell eject: pneumatic hiss + latch
        x = mix(click(rng, 2600, 8, 0.004), (hp(noise(rng, 0.25), 3000) * env_exp(0.25, 0.06) * 0.6, 0.01))
    elif cls == 'shotgun':   # shell pulled from the carrier
        x = mix(scrape(rng, 0.09, 2500, 7000) * 0.5, (click(rng, 2200, 6, 0.008), 0.07))
    else:
        x = mix(click(rng, 2400 * s, 7, 0.005), (scrape(rng, 0.12, 1500 * s, 5000 * s) * 0.45, 0.01),
                (thunk(rng, 300 * s, 0.02) * 0.35, 0.09))
    return fade(trim(norm(reverb(x, rng, wet=0.08, t60=0.2), -3)))


def mag_in(rng, v, cls):
    s = SIZE[cls]
    if cls == 'energy':
        x = mix(thunk(rng, 260, 0.025), (click(rng, 3400, 10, 0.004), 0.01),
                (sine(sweep(200, 1400, 0.35, 1.2), 0.35) * env_swell(0.35, 0.7) * 0.3, 0.03))
    elif cls == 'shotgun':   # shell pushed into the tube
        x = mix(scrape(rng, 0.06, 1500, 4500) * 0.4, (thunk(rng, 420, 0.018), 0.05), (click(rng, 2600, 7, 0.004) * 0.6, 0.055))
    else:
        x = mix(scrape(rng, 0.07, 1200 * s, 4000 * s) * 0.3, (thunk(rng, 240 * s, 0.03), 0.06), (click(rng, 3200 * s, 9, 0.004), 0.065))
    return fade(trim(norm(reverb(x, rng, wet=0.08, t60=0.2), -2)))


def bolt(rng, v, cls):
    """Rifles: charging handle back and release. Shotgun: pump. Pistol: slide. Energy: power-up."""
    s = SIZE[cls]
    if cls == 'energy':
        dur = 0.45
        x = mix(sine(sweep(300, 2200, dur, 1.0), dur) * env_swell(dur, 0.8) * 0.5,
                bp(noise(rng, dur), 2000, 8000) * env_swell(dur, 0.9) * 0.15, (click(rng, 4000, 12, 0.003), dur - 0.02))
    elif cls == 'shotgun':
        x = mix(scrape(rng, 0.08, 900, 3500) * 0.5, (thunk(rng, 180, 0.03), 0.07), (click(rng, 1800, 5, 0.006), 0.075),
                (scrape(rng, 0.07, 900, 3500) * 0.5, 0.2), (thunk(rng, 210, 0.03) * 1.2, 0.26), (click(rng, 2400, 6, 0.006), 0.265))
    else:
        back = mix(click(rng, 2000 * s, 6, 0.005), (scrape(rng, 0.06, 1500 * s, 5000 * s) * 0.4, 0.005))
        fwd = mix(thunk(rng, 260 * s, 0.02), (click(rng, 2800 * s, 8, 0.006) * 1.3, 0.002))
        x = mix(back, (fwd, 0.16 if cls != 'pistol' else 0.09))
    return fade(trim(norm(reverb(x, rng, wet=0.08, t60=0.22), -1.5)))


def equip(rng, v, cls):
    s = SIZE[cls]
    cloth = lp(noise(rng, 0.25), 2500) * env_swell(0.25, 0.4) * 0.35
    x = mix(cloth, (click(rng, 2200 * s, 6, 0.006), 0.17), (thunk(rng, 300 * s, 0.02) * 0.5, 0.18))
    if cls == 'energy':
        x = mix(x, (sine(sweep(400, 1600, 0.3, 1), 0.3) * env_swell(0.3, 0.7) * 0.25, 0.1))
    return fade(trim(norm(x, -3)))


# ================================================================ impacts

def imp_concrete(rng, v):
    crack = hp(noise(rng, 0.01), 3000) * env_exp(0.01, 0.002)
    grit = bp(noise(rng, 0.25), j(rng, 900, .2), 6000) * env_exp(0.25, j(rng, 0.035, .2), 0.0005) * 0.8
    debris = mix(*[(click(rng, rng.uniform(2500, 7000), 10, 0.002, 0.02) * rng.uniform(.08, .25), rng.uniform(0.03, 0.22))
                   for _ in range(5)])
    x = mix(crack, grit, debris)
    return fade(trim(norm(reverb(drive(x, 1.8), rng, wet=0.12, t60=0.35), -1.5)))


def imp_metal(rng, v):
    f = j(rng, 2100, .25)
    ping = sum(sine(f * r, 0.9) * env_exp(0.9, d) * g for r, d, g in
               [(1.0, 0.14, 1.0), (2.76, 0.09, 0.6), (5.4, 0.05, 0.35), (8.9, 0.03, 0.2)])
    hit = hp(noise(rng, 0.01), 2000) * env_exp(0.01, 0.002) * 1.5
    x = mix(hit, ping * 0.6)
    if v % 2 == 1:   # ricochet whine
        dur = 0.35
        x = mix(x, (sine(sweep(j(rng, 3600, .1), j(rng, 1400, .1), dur, 1.2), dur) * env_swell(dur, 0.15) * 0.3, 0.02))
    return fade(trim(norm(reverb(x, rng, wet=0.12, t60=0.4), -1.5)))


def imp_dirt(rng, v):
    thud = lp(noise(rng, 0.15), j(rng, 450, .2)) * env_exp(0.15, 0.03, 0.001) * 2
    spray = hp(noise(rng, 0.3), 1500) * env_exp(0.3, 0.06, 0.006) * 0.35
    crumb = mix(*[(click(rng, rng.uniform(1200, 3000), 4, 0.004, 0.02) * rng.uniform(.05, .15), rng.uniform(0.04, 0.25))
                  for _ in range(6)])
    return fade(trim(norm(mix(thud, spray, crumb), -2)))


def imp_wood(rng, v):
    f = j(rng, 520, .2)
    knock = (reson(noise(rng, 0.2), f, 10) + reson(noise(rng, 0.2), f * 2.3, 12) * 0.5) * env_exp(0.2, 0.035, 0.0005)
    crack = bp(noise(rng, 0.03), 1500, 7000) * env_exp(0.03, 0.006)
    splinter = bp(noise(rng, 0.15), 2500, 8000) * env_exp(0.15, 0.03) * 0.25
    return fade(trim(norm(reverb(mix(crack, knock * 1.5, (splinter, 0.01)), rng, wet=0.1, t60=0.3), -1.5)))


def hit_flesh(rng, v, heavy=False):
    dur = 0.25
    thud = lp(noise(rng, dur), 600) * env_exp(dur, 0.03, 0.001) * 2.2
    body = sine(sweep(j(rng, 180), j(rng, 90), dur, 4), dur) * env_exp(dur, 0.04) * 1.0
    am = 1 + 0.8 * sine(j(rng, 35, .3), dur)
    squelch = bp(noise(rng, dur), 700, 2200) * am * env_exp(dur, 0.05, 0.008) * 0.5
    x = mix(thud, body, (squelch, 0.006))
    if heavy:
        x = mix(x, hp(noise(rng, 0.01), 2000) * env_exp(0.01, 0.002) * 0.7)
    return fade(trim(norm(drive(x, 1.6), -1.5)))


def hit_head(rng, v):
    """The headshot 'tink': two metallic partials, Halo-style and very readable."""
    f = j(rng, 2350, .03)
    dur = 0.4
    x = sum(sine(f * r, dur) * env_exp(dur, d) * g for r, d, g in [(1, 0.12, 1.0), (2.4, 0.07, 0.5), (4.1, 0.04, 0.25)])
    x = mix(click(rng, 6000, 6, 0.002) * 0.5, x)
    return fade(trim(norm(x, -2)))


def hitmarker(rng, v):
    x = mix(hp(noise(rng, 0.012), 3500) * env_exp(0.012, 0.0025), sine(j(rng, 3800, .04), 0.03) * env_exp(0.03, 0.008) * 0.5)
    return fade(trim(norm(x, -4)))


def kill_confirm(rng, v):
    dur = 0.45
    thump = sine(sweep(220, 70, 0.15, 5), 0.15) * env_exp(0.15, 0.05)
    a = sine(j(rng, 1320, .02), dur) * env_exp(dur, 0.09)
    b = sine(j(rng, 1980, .02), dur) * env_exp(dur, 0.12)
    x = mix(thump, a * 0.4, (b * 0.45, 0.05), (click(rng, 5000, 6, 0.002) * 0.4, 0))
    return fade(trim(norm(x, -2)))


# ================================================================ player

def step(rng, v, surface, scale=1.0):
    if surface == 'concrete':
        heel = mix(hp(noise(rng, 0.01), 1500) * env_exp(0.01, 0.002), lp(noise(rng, 0.06), 3500) * env_exp(0.06, 0.012) * 0.8)
        toe = lp(noise(rng, 0.05), 5000) * env_exp(0.05, 0.01) * 0.4
        x = mix(heel, (toe, j(rng, 0.03, .3)), (thunk(rng, 140, 0.015) * 0.4, 0))
    elif surface == 'metal':
        f = j(rng, 380, .2)
        ring_ = sum(sine(f * r, 0.35) * env_exp(0.35, d) * g for r, d, g in [(1, .08, 1), (2.3, .05, .5), (4.7, .03, .3)])
        x = mix(hp(noise(rng, 0.01), 1500) * env_exp(0.01, 0.002), ring_ * 0.35, thunk(rng, 160, 0.02) * 0.6)
    elif surface == 'dirt':
        crunch = lp(noise(rng, 0.12), 2200) * env_exp(0.12, 0.025, 0.003)
        grains = mix(*[(click(rng, rng.uniform(1500, 4000), 3, 0.003, 0.015) * rng.uniform(.1, .3), rng.uniform(0, 0.08)) for _ in range(6)])
        x = mix(crunch, grains, thunk(rng, 110, 0.02) * 0.5)
    else:   # grass
        swish = bp(noise(rng, 0.18), 2000, 9000) * env_swell(0.18, 0.3, 1.5) * 0.6
        x = mix(swish, lp(noise(rng, 0.08), 700) * env_exp(0.08, 0.02) * 0.9)
    x = lp(reverb(x, rng, wet=0.06, t60=0.25), 6500 if surface != 'grass' else 9000)
    return fade(trim(norm(x * scale, -3)))


def grunt(rng, dur, f0, f1, vowel=(600, 1100, 2500), breath=0.25, rough=0.2):
    f = sweep(f0, f1, dur, 2) * (1 + 0.02 * sine(5.5, dur))
    src = saw(f, dur, rng) + rough * rng.standard_normal(secs(dur)) * sine(f * 0.5, dur)
    src = src + breath * noise(rng, dur)
    return formants(src, vowel, qs=[8, 10, 12], gains=[1, .6, .3])


def jump(rng, v):
    gear = mix(*[(click(rng, rng.uniform(1500, 3500), 5, 0.006, 0.03) * rng.uniform(.2, .4), rng.uniform(0, 0.1)) for _ in range(4)])
    cloth = lp(noise(rng, 0.2), 2500) * env_swell(0.2, 0.3) * 0.3
    breath = bp(noise(rng, 0.18), 600, 2500) * env_swell(0.18, 0.25) * 0.18
    return fade(trim(norm(mix(gear, cloth, breath), -4)))


def land(rng, v):
    thud = lp(noise(rng, 0.2), 500) * env_exp(0.2, 0.04, 0.001) * 2
    low = sine(sweep(110, 55, 0.15, 4), 0.15) * env_exp(0.15, 0.05)
    gear = mix(*[(click(rng, rng.uniform(1500, 3500), 5, 0.006, 0.03) * rng.uniform(.2, .4), rng.uniform(0.01, 0.12)) for _ in range(5)])
    return fade(trim(norm(reverb(mix(thud, low, gear), rng, wet=0.08, t60=0.3), -2)))


def slide_loop(rng, v):
    dur = 2.4
    base = bp(noise(rng, dur), 400, 5000)
    gr = 1 + 0.6 * lp(rng.standard_normal(secs(dur)), 25)
    x = base * gr + lp(noise(rng, dur), 300) * 0.6
    grains = mix(*[(click(rng, rng.uniform(1500, 5000), 3, 0.003, 0.015) * rng.uniform(.1, .3), rng.uniform(0, dur - 0.05)) for _ in range(40)])
    x = mix(x * 0.6, grains)
    return norm(loopify(x, 0.4), -4)


def roll(rng, v):
    cloth = lp(noise(rng, 0.45), 2200) * env_swell(0.45, 0.4) * 0.5
    thud1 = lp(noise(rng, 0.12), 450) * env_exp(0.12, 0.03) * 1.5
    gear = mix(*[(click(rng, rng.uniform(1500, 3500), 5, 0.006, 0.03) * rng.uniform(.15, .35), rng.uniform(0.05, 0.4)) for _ in range(6)])
    return fade(trim(norm(mix(cloth, (thud1, 0.08), (thud1 * 0.7, 0.3), gear), -3)))


def tp_charge(rng, v):
    dur = 0.28
    f = sweep(j(rng, 300), j(rng, 2200), dur, 0.8)
    tone = sine(f, dur) * env_swell(dur, 0.9, 1.2) * 0.6 + sine(f * 1.5, dur) * env_swell(dur, 0.9) * 0.2
    air = sweep_bp(noise(rng, dur), 800, 7000, 3) * env_swell(dur, 0.9) * 0.6
    return fade(norm(mix(tone, air), -3), fout=0.01)


def tp_whoosh(rng, v):
    dur = 0.55
    air = sweep_bp(noise(rng, dur), j(rng, 7000), j(rng, 400), 2.5) * env_exp(dur, 0.14, 0.004) * 1.4
    sub = sine(sweep(160, 40, 0.4, 3), 0.4) * env_exp(0.4, 0.12) * 0.9
    shimmer = sum(sine(j(rng, f, .02), dur) * env_exp(dur, 0.12) for f in (1760, 2640, 3520)) * 0.08
    zap = bp(noise(rng, 0.05), 3000, 10000) * env_exp(0.05, 0.01) * 0.6
    x = mix(zap, air, sub, shimmer)
    return fade(trim(norm(reverb(x, rng, wet=0.25, t60=0.6, damp=7000), -1.5)))


def hurt(rng, v):
    impact = lp(noise(rng, 0.1), 900) * env_exp(0.1, 0.02) * 1.2
    vo = grunt(rng, 0.28, j(rng, 160, .1), j(rng, 120, .1), vowel=(j(rng, 650, .1), j(rng, 1150, .1), 2500), breath=0.3)
    vo *= env_adsr(0.28, 0.02, 0.08, 0.5, 0.12)
    return fade(trim(norm(mix(impact, (vo * 0.8, 0.01)), -2)))


def heartbeat(rng, v):
    dur = 0.75   # 80 bpm, loops
    def beat(f, g):
        return mix(sine(sweep(f * 1.6, f, 0.16, 4), 0.16) * env_exp(0.16, 0.045, 0.004) * g, lp(noise(rng, 0.1), 150) * env_exp(0.1, 0.02) * g * 0.3)
    x = mix(beat(55, 1.0), (beat(48, 0.7), 0.2))
    return norm(pad(lp(x, 400), dur), -3)


def death(rng, v):
    dur = 1.1
    vo = grunt(rng, dur, j(rng, 150, .1), j(rng, 75, .1), vowel=(600, 1000, 2450), breath=0.35, rough=0.35) * env_adsr(dur, 0.03, 0.2, 0.6, 0.6)
    thud = lp(noise(rng, 0.25), 400) * env_exp(0.25, 0.05) * 1.5
    return fade(trim(norm(reverb(mix(vo, (thud, 0.75)), rng, wet=0.15, t60=0.6), -2)))


# ================================================================ zombies (formant vocals)

def control(rng, dur, step, lo, hi):
    """Smooth random control curve: a new target every `step` seconds, cosine-eased between."""
    n = secs(dur)
    pts = rng.uniform(lo, hi, int(dur / step) + 2)
    t = np.arange(n) / SR / step
    i = t.astype(int)
    k = (1 - np.cos(np.pi * (t - i))) / 2
    return pts[i] * (1 - k) + pts[i + 1] * k


VOWELS = {'a': (750, 1150, 2600), 'o': (520, 860, 2450), 'u': (330, 720, 2400), 'e': (520, 1700, 2500), 'aa': (850, 1250, 2700)}


def vocal(rng, dur, f0, f1, vowels, tract=1.0, growl=0.5, sub=0.0, breath=0.3, wobble=0.04):
    n = secs(dur)
    f = sweep(f0, f1, dur, 1.5)
    f = f * (1 + wobble * lp(rng.standard_normal(n), 6) * 3)           # unstable pitch
    src = saw(f, dur, rng)
    if sub > 0:
        src = src + sub * saw(f * 0.5, dur, rng)                        # subharmonic = monstrous
    am = 1 + growl * sine(j(rng, 38, .3), dur)                          # vocal fry / growl
    src = src * am + breath * noise(rng, dur)
    # morph through the vowel list
    segs = len(vowels)
    out = np.zeros(n)
    for i, vw in enumerate(vowels):
        fr = [x / tract for x in VOWELS[vw]]   # a bigger vocal tract = lower formants
        w = np.clip(1 - np.abs(np.linspace(0, segs - 1, n) - i), 0, 1) if segs > 1 else np.ones(n)
        out += formants(src, fr, qs=[7, 9, 11], gains=[1, .55, .25]) * w
    return out


ZTYPES = {
    'walker': dict(f=(95, 70), dur=(1.2, 2.0), tract=1.0, growl=0.6, sub=0.2, breath=0.35, drv=2.0),
    'runner': dict(f=(420, 300), dur=(0.6, 1.0), tract=0.8, growl=0.5, sub=0.0, breath=0.5, drv=3.5),
    'tank':   dict(f=(52, 38), dur=(1.6, 2.4), tract=1.5, growl=0.8, sub=0.8, breath=0.25, drv=2.6),
}


def z_idle(rng, v, zt):
    p = ZTYPES[zt]
    dur = rng.uniform(*p['dur'])
    order = [['o', 'a', 'u'], ['u', 'o', 'a'], ['a', 'aa', 'o'], ['e', 'a', 'u'], ['o', 'u']][v % 5]
    f0, f1 = j(rng, p['f'][0], .15), j(rng, p['f'][1], .15)
    if zt == 'runner' and v % 2 == 0:   # shriek: rises then falls
        f0, f1 = j(rng, 380, .1), j(rng, 720, .1)
    x = vocal(rng, dur, f0, f1, order, p['tract'], p['growl'], p['sub'], p['breath'])
    e = env_adsr(dur, 0.12 if zt != 'runner' else 0.04, 0.2, 0.75, dur * 0.4)
    x = drive(x * e / (np.max(np.abs(x * e)) + 1e-9), p['drv']) * e
    x = lp(x, {'walker': 3200, 'runner': 6500, 'tank': 1600}[zt], 2)
    if zt == 'tank':
        x = mix(x, lp(x, 200) * 1.2)
    x = reverb(x, rng, wet=0.18, t60=0.7, damp=3500)
    return fade(trim(norm(x, -1.5)), fin=0.01, fout=0.1)


def z_pain(rng, v, zt):
    p = ZTYPES[zt]
    dur = 0.35 if zt != 'tank' else 0.55
    x = vocal(rng, dur, j(rng, p['f'][0] * 1.4), j(rng, p['f'][0] * 0.9), ['aa', 'a'], p['tract'], p['growl'], p['sub'], p['breath'])
    x *= env_adsr(dur, 0.01, 0.06, 0.6, dur * 0.5)
    x = lp(drive(x / np.max(np.abs(x)), p['drv']), {'walker': 3500, 'runner': 7000, 'tank': 1800}[zt])
    return fade(trim(norm(reverb(x, rng, wet=0.12, t60=0.4), -1.5)))


def z_death(rng, v, zt):
    p = ZTYPES[zt]
    dur = 1.3 if zt != 'tank' else 2.0
    x = vocal(rng, dur, j(rng, p['f'][0] * 1.2), j(rng, p['f'][1] * 0.6), ['a', 'o', 'u'], p['tract'], p['growl'] + 0.2, p['sub'], p['breath'] + 0.2)
    x *= env_adsr(dur, 0.02, 0.3, 0.6, dur * 0.6)
    gurgle = bp(noise(rng, dur), 200, 900) * (1 + sine(j(rng, 14, .2), dur)) * env_swell(dur, 0.6) * 0.3
    thud = lp(noise(rng, 0.3), 300) * env_exp(0.3, 0.06) * 2.0
    x = lp(drive(x / np.max(np.abs(x)), p['drv']), {'walker': 3500, 'runner': 6500, 'tank': 1800}[zt])
    x = mix(x, gurgle, (thud, dur * 0.75))
    return fade(trim(norm(reverb(x, rng, wet=0.18, t60=0.7), -1.5)), fout=0.1)


def z_swipe(rng, v):
    dur = 0.3
    whoosh = sweep_bp(noise(rng, dur), j(rng, 600), j(rng, 2600), 2.5) * env_swell(dur, 0.55, 1.5)
    snarl = vocal(rng, 0.25, j(rng, 140), j(rng, 110), ['aa'], 1.0, 0.8, 0.3, 0.6) * env_swell(0.25, 0.3)
    snarl = drive(snarl / np.max(np.abs(snarl)), 2.5) * 0.4
    return fade(trim(norm(mix(whoosh, snarl), -2)))


def z_step(rng, v, heavy=False):
    if heavy:
        thud = lp(noise(rng, 0.3), 260) * env_exp(0.3, 0.07, 0.002) * 2
        sub = sine(sweep(70, 38, 0.3, 3), 0.3) * env_exp(0.3, 0.09) * 1.4
        x = mix(thud, sub, (lp(noise(rng, 0.2), 1500) * env_exp(0.2, 0.05) * 0.3, 0.02))
    else:   # a dragged foot: scuff then a soft plant
        dur = rng.uniform(0.22, 0.34)
        drag = bp(noise(rng, dur), 500, 3500) * env_swell(dur, 0.7, 1.2) * 0.35
        plant = lp(noise(rng, 0.08), 900) * env_exp(0.08, 0.02) * 1.0
        x = mix(drag, (plant, dur * 0.8))
    return fade(trim(norm(reverb(x, rng, wet=0.06, t60=0.25), -3)))


# ================================================================ UI

def blip(f, dur, dec):
    return sine(f, dur) * env_exp(dur, dec, 0.002)


def ui_hover(rng, v):
    return fade(norm(blip(j(rng, 1900, .03), 0.05, 0.012) + blip(3800, 0.05, 0.006) * 0.2, -9))


def ui_click(rng, v):
    x = mix(hp(noise(rng, 0.006), 3000) * env_exp(0.006, 0.0015) * 0.6, blip(j(rng, 2400, .02), 0.09, 0.02), (blip(3600, 0.07, 0.015) * 0.4, 0.02))
    return fade(norm(x, -6))


def ui_purchase(rng, v):
    coin = sum(sine(f, 0.5) * env_exp(0.5, 0.12) * g for f, g in [(2637, 1), (3951, .5), (5274, .25)])
    x = mix(blip(1046, 0.18, 0.06) * 0.6, (blip(1568, 0.25, 0.08) * 0.6, 0.07), (coin * 0.4, 0.12))
    return fade(norm(x, -4))


def ui_error(rng, v):
    b = lp(square(170, 0.12, 0.4), 1500) * env_adsr(0.12, 0.005, 0.02, 0.8, 0.03)
    return fade(norm(mix(b, (b, 0.15)), -7))


def chord_tone(freqs, dur, dec, detune=0.003, rng=None):
    out = np.zeros(secs(dur))
    for f in freqs:
        for d in (-detune, 0, detune):
            out += saw(f * (1 + d), dur, rng) / 3
    return lp(out, 2500) * env_exp(dur, dec, 0.01)


def ui_levelup(rng, v):
    notes = [523.25, 659.25, 783.99, 1046.5]
    x = mix(*[(blip(f, 0.5, 0.15) + blip(f * 2, 0.5, 0.08) * 0.3, i * 0.07) for i, f in enumerate(notes)],
            (chord_tone([523.25, 659.25, 783.99], 1.2, 0.5, rng=rng) * 0.25, 0.28))
    return fade(norm(reverb(x, rng, wet=0.3, t60=1.2, damp=8000), -3), fout=0.2)


def ui_wave_start(rng, v):
    dur = 2.2
    brass = chord_tone([73.4, 110, 146.8], dur, 0.9, 0.006, rng) * env_adsr(dur, 0.04, 0.3, 0.7, 1.0)
    brass = drive(brass * 3, 2)
    drum = mix(sine(sweep(120, 42, 0.6, 5), 0.6) * env_exp(0.6, 0.18) * 1.5, lp(noise(rng, 0.3), 600) * env_exp(0.3, 0.05))
    x = mix(brass * 0.6, drum, (drum * 0.7, 0.5))
    return fade(norm(reverb(x, rng, wet=0.35, t60=1.6, damp=2500), -2), fout=0.3)


def ui_wave_clear(rng, v):
    dur = 1.8
    chord = chord_tone([392, 493.9, 587.3, 784], dur, 0.8, rng=rng) * env_adsr(dur, 0.02, 0.2, 0.7, 0.9)
    bell = sum(blip(f, dur, 0.4) * g for f, g in [(1568, .4), (2349, .25)])
    x = mix(chord, (bell, 0.05), (sine(sweep(80, 50, 0.4), 0.4) * env_exp(0.4, 0.1), 0))
    return fade(norm(reverb(x, rng, wet=0.35, t60=1.5, damp=6000), -2), fout=0.3)


def ui_zone_warning(rng, v):
    dur = 1.6
    t = t_axis(dur)
    f = np.where((t * 2.5) % 1 < 0.5, 660, 520)
    tone = lp(square(f, dur, 0.5), 2200) * 0.5 + sine(f, dur) * 0.5
    trem = 0.6 + 0.4 * sine(10, dur)
    x = tone * trem * env_adsr(dur, 0.02, 0.1, 0.9, 0.3)
    return fade(norm(reverb(x, rng, wet=0.25, t60=0.9), -4), fout=0.2)


def ui_cashout(rng, v):
    bell = sum(sine(f, 1.0) * env_exp(1.0, d) * g for f, d, g in [(1318.5, .35, 1), (1975.5, .25, .6), (2637, .2, .4), (3520, .12, .25)])
    drawer = mix(thunk(rng, 300, 0.03), (scrape(rng, 0.15, 800, 3000) * 0.3, 0.01))
    coins = mix(*[(sum(sine(rng.uniform(3000, 6000) * r, 0.15) * env_exp(0.15, 0.04) for r in (1, 1.5)) * rng.uniform(.15, .3),
                   0.2 + rng.uniform(0, 0.5)) for _ in range(10)])
    x = mix((drawer, 0.0), (click(rng, 3000, 8, 0.004), 0.0), (bell * 0.7, 0.06), (coins, 0.1))
    return fade(norm(reverb(x, rng, wet=0.2, t60=0.8, damp=7000), -2), fout=0.2)


# ================================================================ ambience

def amb_wind(rng, v):
    dur = 16.4
    base = pink(rng, dur)
    gust = control(rng, dur, 1.6, 0.25, 1.0)
    a = sweep_bp(base, 250, 900, 1.6, blocks=128) * gust
    whistle = bp(base, 900, 2200) * gust ** 3 * 0.25
    x = lp(a + whistle, 2500)
    return norm(loopify(x, 0.4), -6)


def amb_rumble(rng, v):
    dur = 12.4
    x = lp(brown(rng, dur), 120, 3) * (0.7 + 0.3 * sine(0.17, dur))
    swells = mix(*[(lp(noise(rng, 2.0), 90, 3) * env_swell(2.0, 0.3) * rng.uniform(1.5, 3), rng.uniform(0.5, dur - 2.5)) for _ in range(3)])
    return norm(loopify(pad(mix(x, swells), dur), 0.4), -6)


def amb_lamp_hum(rng, v):
    dur = 4.0   # 50 Hz mains: whole cycles, loops cleanly
    x = sine(50, dur) * 0.5 + sine(100, dur) * 0.8 + sine(150, dur) * 0.3 + sine(200, dur) * 0.15
    buzz = bp(noise(rng, dur), 2000, 6000) * 0.04 * (1 + sine(100, dur))
    x = (x + buzz) * (0.9 + 0.1 * sine(0.5, dur))
    return norm(x, -9)


# ================================================================ music

BPM = 96
BEAT = 60 / BPM
BARS = 8
LOOP = BARS * 4 * BEAT   # 20 s

# D minor: Dm - Bb - F - C, two bars each
PROG = [(146.83, [293.66, 349.23, 440.0]), (116.54, [233.08, 293.66, 349.23]),
        (87.31, [349.23, 440.0, 523.25]), (130.81, [261.63, 329.63, 392.0])]


def pad_voice(rng, freqs, dur):
    out = np.zeros(secs(dur))
    for f in freqs:
        for d in (-0.004, 0.0, 0.0045):
            out += saw(f * (1 + d), dur, rng) / 9
    return lp(out, 1400) * env_adsr(dur, 0.8, 0.5, 0.8, 1.2)


def pluck(rng, f, dur=0.6):
    x = saw(f, dur, rng) * 0.5 + square(f * 2, dur, 0.25) * 0.15
    return lp(x, 2600) * env_exp(dur, 0.12, 0.003)


def mus_menu(rng, v):
    total = LOOP + 3
    out = np.zeros(secs(total))
    for bar in range(BARS):
        root, chord = PROG[(bar // 2) % 4]
        t0 = bar * 4 * BEAT
        if bar % 2 == 0:
            p = pad_voice(rng, chord, 8 * BEAT + 0.5) * 0.5
            out[secs(t0):secs(t0) + len(p)] += p
            b = sine(root / 2, 8 * BEAT) * env_adsr(8 * BEAT, 0.3, 0.5, 0.7, 1.0) * 0.35
            out[secs(t0):secs(t0) + len(b)] += b
        arp = [chord[0], chord[1], chord[2], chord[1] * 2, chord[2], chord[1], chord[0] * 2, chord[2]]
        for i, f in enumerate(arp):
            s = secs(t0 + i * BEAT / 2)
            pl = pluck(rng, f) * 0.18
            out[s:s + len(pl)] += pl[: len(out) - s]
    out = reverb(out, rng, wet=0.35, t60=2.2, damp=4000)
    return norm(wrap_tail(out, LOOP), -6)


def kick(rng):
    return mix(sine(sweep(150, 45, 0.25, 6), 0.25) * env_exp(0.25, 0.08), lp(noise(rng, 0.01), 3000) * env_exp(0.01, 0.002) * 0.4)


def snare(rng):
    return mix(bp(noise(rng, 0.2), 1500, 7000) * env_exp(0.2, 0.045) * 0.6, sine(190, 0.1) * env_exp(0.1, 0.03) * 0.5)


def hat(rng):
    return hp(noise(rng, 0.05), 7000) * env_exp(0.05, 0.012) * 0.25


def mus_combat(rng, v):
    """Same tempo, key and length as the menu track: layered on top, faded by the number of nearby zombies."""
    total = LOOP + 2
    out = np.zeros(secs(total))
    def put(x, t, g=1.0):
        s = secs(t)
        out[s:s + len(x)] += (x * g)[: len(out) - s]
    for bar in range(BARS):
        root, chord = PROG[(bar // 2) % 4]
        t0 = bar * 4 * BEAT
        for b in range(4):
            put(kick(rng), t0 + b * BEAT, 0.9 if b in (0, 2) else 0.55)
            if b in (1, 3):
                put(snare(rng), t0 + b * BEAT, 0.7)
            for h in range(2):
                put(hat(rng), t0 + b * BEAT + h * BEAT / 2, 1.0 if h else 0.6)
        for e in range(8):   # driving 8th-note bass
            f = root / 2 * (2 if e % 4 == 3 else 1)
            n = lp(saw(f, BEAT / 2, rng), 600) * env_exp(BEAT / 2, 0.12, 0.003) * 0.5
            put(n, t0 + e * BEAT / 2)
        for e in range(4):   # staccato stabs on the off-beats
            stab = lp(sum(saw(f, 0.18, rng) for f in chord) / 3, 1800) * env_exp(0.18, 0.05) * 0.22
            put(stab, t0 + e * BEAT + BEAT / 2)
    out = drive(out / (np.max(np.abs(out)) + 1e-9), 1.5)
    out = reverb(out, rng, wet=0.15, t60=1.0, damp=5000)
    return norm(wrap_tail(out, LOOP), -6)
