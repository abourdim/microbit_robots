"""Arabic voice, with the time of each word: python3 voice_edge.py <voice_ar.txt> <out_dir> <rate> <lead> <cut 1> ... <cut 5>

Online: the lines are sent to Microsoft (edge-tts, male voice Hamed). Writes <out_dir>/raw_ar_<k>.mp3 and voice_times.js, which
video.html uses to light up each caption word when it is spoken. In the text, a_b = two spoken words shown as one on the screen.
"""
import asyncio, json, pathlib, sys
import edge_tts

TXT, OUT, RATE, LEAD, *CUTS = sys.argv[1:]
LEAD, CUTS = float(LEAD), [float(c) for c in CUTS]


async def say(k, line):
    audio, heard = b'', []
    async for m in edge_tts.Communicate(line.replace('_', ' '), 'ar-SA-HamedNeural', rate=RATE, pitch='+4Hz', boundary='WordBoundary').stream():
        if m['type'] == 'audio':
            audio += m['data']
        elif m['type'] == 'WordBoundary':
            heard.append((m['offset'] / 1e7, (m['offset'] + m['duration']) / 1e7))
    pathlib.Path(OUT, f'raw_ar_{k}.mp3').write_bytes(audio)
    parts = [len(w.split('_')) for w in line.split()]
    assert sum(parts) == len(heard), f'line {k}: {sum(parts)} words written, {len(heard)} spoken'
    res, i = [], 0
    for n in parts:                                        # [start, end] in seconds after the cut
        res.append([round(LEAD + heard[i][0], 2), round(LEAD + heard[i + n - 1][1], 2)]); i += n
    end = CUTS[k] if k < len(CUTS) else 20.0
    assert CUTS[k - 1] + res[-1][1] < end, f'line {k} is still speaking at the cut ({CUTS[k - 1] + res[-1][1]:.2f} > {end} s)'
    return res


async def main():
    lines = pathlib.Path(TXT).read_text().split('\n')
    words = [await say(k, s) for k, s in enumerate([s for s in lines if s.strip()], 1)]
    pathlib.Path(__file__).with_name('voice_times.js').write_text(
        '/* Made by voice_edge.py: cuts of the video, then start and end of each spoken word, in seconds after its cut. */\n'
        'window.TIMES = ' + json.dumps({'ar': {'cuts': CUTS, 'words': words}}) + ';\n')

asyncio.run(main())
