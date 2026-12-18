"""Render the first successful autonomous phrase and compare the two practice conditions."""
import argparse
from io import BytesIO
from pathlib import Path
import wave

import numpy as np

import audit_reciprocal as audit


def first_phrase(rows, results):
    row = rows[np.flatnonzero(results['success'])[0]]
    rules = audit.rules(row)
    start = audit.pairs(row['played'])[-1]
    _, cycle, _ = audit.continuation(rules, start)
    notes = [audit.play(rules, pair)[0] for pair in cycle]
    return row['seed'], notes


def music(notes):
    """Assign pitches after the experiment. Use different timbres and stereo positions."""
    rate = 22050
    beat = int(rate*.40)
    t = np.arange(int(rate*.73))/rate
    pitch = 440*2**(np.array([-9, -7, -5, -2])/12)  # C4 D4 E4 G4
    audio = np.zeros((beat*(3*len(notes)-1)+len(t), 2))
    for j, pair in enumerate(notes*3):
        for side, note in enumerate(pair):
            phase = 2*np.pi*pitch[note]*t
            if side == 0:
                tone = np.sin(phase)+.28*np.sin(2*phase)+.10*np.sin(3*phase)
                envelope = (1-np.exp(-240*t))*np.exp(-6.8*t)
            else:
                tone = np.sin(phase)+.16*np.sin(3*phase)+.06*np.sin(5*phase)
                envelope = (1-np.exp(-62*t))*np.exp(-4.7*t)
            gain = [.9, .2] if side == 0 else [.2, .9]
            fade = np.clip((.72-t)*12, 0., 1.)
            audio[beat*j:beat*j+len(t)] += (tone*envelope*fade)[:, None]*gain
    frames = np.rint(27000*audio/np.max(np.abs(audio))).astype('<i2')
    stream = BytesIO()
    with wave.open(stream, 'wb') as f:
        f.setparams((2, 2, rate, len(frames), 'NONE', 'not compressed'))
        f.writeframes(frames.tobytes())
    return stream.getvalue()


def chart(seed, notes, main, extra):
    ink, teal, plum = '#1c3242', '#006e67', '#7246a3'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1110 478" role="img" '
           'aria-labelledby="title desc">',
           '<title id="title">Predicting one another without a conductor</title>',
           '<desc id="desc">The first longer success is a six-beat cycle. Exploratory replies '
           'improve predictions on all possible note pairs, with little change in the '
           'number of longer, perfectly forecast cycles.</desc>',
           '<rect width="1110" height="478" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif">']

    def label(x, y, value, size=16, color=ink, weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    label(28, 39, 'Two listeners, no conductor', 26, weight=650)
    label(28, 68, 'After 192 beats of practice we froze both rules. Each player continued to hear and answer the other.')
    svg.append('<path d="M28 87H1082 M587 109V450" stroke="#cdd9db"/>')
    label(28, 122, 'The first longer duet they both forecast perfectly', 19, weight=620)
    label(28, 149, f'Seed {seed}  ·  Leaders only  ·  One complete cycle', 15)
    for side, (name, color) in enumerate([('Alice', teal), ('Bob', plum)]):
        base = 274+135*side
        label(28, base-32, name, 17, color, 620)
        for level in range(4):
            y = base-28*level
            label(89, y+5, level, 14, anchor='end')
            svg.append(f'<path d="M102 {y}H553" stroke="#d6dfe0"/>')
        for j, pair in enumerate(notes):
            u, v = 102+451*(j+.5)/len(notes), base-28*pair[side]
            svg.append(f'<circle cx="{u:.2f}" cy="{v}" r="12" fill="{color}"/>')
            label(round(u, 2), v+5, pair[side], 14, 'white', 650, 'middle')
            if side:
                label(round(u, 2), 447, j+1, 14, anchor='middle')
    label(28, 447, 'Beat', 15)
    label(614, 122, f'Pairs passing each test out of {len(main["exact"])}', 19, weight=620)
    for x, name, color in [(614, 'Leaders only', ink), (804, 'Exploratory replies', teal)]:
        svg.append(f'<rect x="{x}" y="150" width="15" height="12" rx="2" fill="{color}"/>')
        label(x+23, 161, name, 15)
    for i, (key, title) in enumerate([('exact', 'Predict the entire continuation'),
                                       ('success', 'Also sustain a cycle of at least three beats'),
                                       ('full', 'Predict from all 16 possible starting pairs')]):
        y = 203+90*i
        label(614, y, title, 16, weight=550)
        for j, (data, color) in enumerate([(main, ink), (extra, teal)]):
            v = y+13+22*j
            width = 398*data[key].mean()
            svg.append(f'<rect x="614" y="{v}" width="398" height="13" fill="#e6ebea"/>')
            svg.append(f'<rect x="614" y="{v}" width="{width:.2f}" height="13" fill="{color}"/>')
            label(1065, v+12, data[key].sum(), 16, color, 650, 'end')
    return '\n'.join(svg+['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='create new files instead of verifying')
    args = parser.parse_args()
    groups = audit.load()
    rows = groups[False, 'inertial']
    main = audit.evaluate(rows)
    extra = audit.evaluate(groups[True, 'inertial'])
    seed, notes = first_phrase(rows, main)
    print('Seed', seed, notes)
    for name, content in [('reciprocal.svg', chart(seed, notes, main, extra).encode()),
                          ('reciprocal.wav', music(notes))]:
        path = Path(__file__).with_name(name)
        if args.write:
            with path.open('xb') as out:
                out.write(content)
        else:
            assert content == path.read_bytes()
            print('Verified', name)
