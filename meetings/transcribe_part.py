"""Transcribe one time range of a recording with faster-whisper (local, CPU).

usage: python transcribe_part.py <audio> <start_s> <end_s> <out.txt> [threads]
Writes one line per segment, "[hh:mm:ss] text", with times relative to the
whole recording, flushing as it goes so progress can be watched.
"""
import sys, time
from faster_whisper import WhisperModel, decode_audio

audio, start, end, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
threads = int(sys.argv[5]) if len(sys.argv) > 5 else 4
SR = 16000

wav = decode_audio(audio, sampling_rate=SR)
end = min(end, len(wav) / SR)
clip = wav[int(start * SR):int(end * SR)]

model = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=threads)
segs, info = model.transcribe(
    clip, beam_size=1, vad_filter=True, multilingual=True,
    condition_on_previous_text=False,
    initial_prompt='OjasNoor, Zik Digital, Shopify, Oja Timeless Aura, Midnight Bloom, '
                   'serum, banner, PDP, A+ content, Ritu, Shilpa, Hindi English meeting.')

def ts(s):
    s = int(s); return f'{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}'

t0 = time.time()
with open(out, 'w', encoding='utf-8') as f:
    f.write(f'# {audio}\n# range {ts(start)}-{ts(end)}  language guess: {info.language} ({info.language_probability:.2f})\n\n')
    for s in segs:
        f.write(f'[{ts(start + s.start)}] {s.text.strip()}\n'); f.flush()
    f.write(f'\n# done in {time.time() - t0:.0f}s\n')
print('done', out)
