"""Twenty-four second original cue for Snowberry.

An eight-bar music box in F, with a soft plucked bass, a pair of brushed
shakers, and two little chimes aligned with picking and dropping a berry.
No recorded samples or network assets are used.
"""
from pathlib import Path
import wave

import numpy as np

RATE = 44100
PULSE = 3/8  # One eighth note at 80 bpm.

# (bass, voicing, melody). Each entry lines up with one 3-second shot.
SCORE = [
    (41, [53,60,64,69], [(0,72),(1.5,69),(2,65),(3,67),(4,69),(5.5,72),(6,77)]),
    (40, [55,60,64,70], [(0,76),(1,74),(2.5,72),(4,67),(5,64),(6,67),(7,69)]),
    (38, [53,57,60,65], [(0,74),(1.5,72),(2,69),(3,65),(4,69),(6,72),(7,74)]),
    (36, [53,57,60,64], [(0,76),(2,72),(3,69),(4.5,67),(5,69),(6,65)]),
    (34, [53,58,62,69], [(0,70),(1,74),(2,77),(3.5,79),(4,81),(5.5,77),(6,74)]),
    (33, [53,57,60,67], [(0,72),(1.5,69),(2,65),(3,67),(4,69),(5,72),(6,77)]),
    (36, [52,55,58,62], [(0,74),(1,76),(2,79),(3.5,76),(4,74),(5,70),(6,67),(7,64)]),
    (41, [53,57,60,67], [(0,65),(1,69),(2,72),(3,76),(4,77)]),
]


def create(path: Path):
    samples = np.zeros((8*3*RATE, 2))
    rng = np.random.default_rng(24680)

    def add(bar, pulse, sound, pan):
        index = round((3*bar+pulse*PULSE)*RATE)
        clip = samples[index:index+len(sound)]
        clip += sound[:len(clip),None]*np.array([1-pan,1+pan])**.5

    def note(bar, pulse, num, timbre, velocity, pan=0):
        decay, attack, harmonics = {
            'mallet': (.29,.004,[(1,1),(2,.32),(3.96,.16),(6.05,.064)]),
            'bass': (.34,.01,[(1,1),(2,.38),(3.01,.16),(4,.045)]),
            'plucked': (.19,.005,[(1,.92),(1.006,.53),(2,.30),(3,.13),(4,.075)]),
            'celeste': (.46,.005,[(1,1),(2,.34),(2.98,.11),(5.03,.041)]),
        }[timbre]
        t = np.arange(int(RATE*decay*6))/RATE
        phase = (2*np.pi*440*2**((num-69)/12))*(t+.00017*(1-np.exp(-42*t)))
        release = np.exp(-t/decay)
        signal = sum(gain*np.sin(h*phase)*release**(.57+np.sqrt(h)*.47)
                     for h,gain in harmonics)
        add(bar,pulse,signal*velocity*(1-np.exp(-t/attack)),pan)

    for b,(root,voicing,melody) in enumerate(SCORE):
        note(b,0,root,'bass',.215)
        if b != 7:
            note(b,4,root+7,'bass',.14)
            note(b,6.55,root+12,'bass',.078)
        for p in ([1.07,3.07,5.07,7.07] if b!=7 else [1.07,3.07,4.01]):
            for j,n in enumerate(voicing):
                note(b,p+j*.027,n,'plucked',.035 if p<3.5 else .041, -.3 if j<2 else .3)
        for i,(p,n) in enumerate(melody):
            note(b,p,n,'mallet',.156 if p%2==0 else .124, .08*np.sin(i*1.3))
            if p in (0,4) or (i==len(melody)-1 and b%2==0):
                note(b,p+.011,n+12,'celeste',.032, .33 if b%2==0 else -.32)
        if b<7:
            for p in (1,3,5,7):
                t = np.arange(RATE//8)/RATE
                noise = rng.normal(size=len(t)+1)
                shaker = np.diff(noise)*np.exp(-t*52)*(1-np.exp(-t*350))
                add(b,p+.06,shaker*.008, .32 if p%4==3 else -.35)
        if b in (2,3,4,5,6):
            for p in (0,4):
                t = np.arange(RATE//5)/RATE
                thump = np.sin(2*np.pi*74*t+1.3*(1-np.exp(-66*t)))
                add(b,p,thump*.082*np.exp(-t*23)*(1-np.exp(-t*230)),0)

    for delay,n in [(.50,84),(2.20,88),(2.32,91)]:
        note(6,delay/PULSE,n,'celeste',.067,delay/4-.31)
    # Short crossfeed echoes. The final tail resolves inside the last frame.
    clean = samples.copy()
    for seconds,gain in [(.067,.089),(.12,.068),(.244,.046),(.382,.026)]:
        delay = round(RATE*seconds)
        samples[delay:] += clean[:-delay,::-1]*gain
    fade = round(RATE*.61)
    samples[-fade:] *= np.cos(np.linspace(0,np.pi/2,fade))[:,None]**2
    samples = np.tanh(1.3*samples)
    samples *= .83/np.max(np.abs(samples))
    with wave.open(str(path),'wb') as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(np.rint(samples*32767).astype('<i2').tobytes())
