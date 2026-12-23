"""b23a_secs.py - OCR-driven section reader (text-only model substitute for vision).

Reads frames/b23a_<id>/sections.json produced by b23a_survey.py, extracts one
frame per section at its representative time, OCRs the red label bar and the
panel crop, and prints a compact report:

    #n  t=range  box=[...]  LABEL='...'
    panel text lines...

Usage: py -3.14 b23a_secs.py <id> [video]
"""
import json
import os
import subprocess
import sys

from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()


def grab(video, t, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t,
                    '-i', video, '-frames:v', '1', out], check=True,
                   capture_output=True)


def ocr_img(path, min_score=0.4):
    result, _ = ocr(path)
    if not result:
        return []
    out = []
    for box, text, score in result:
        if float(score) < min_score:
            continue
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        out.append((min(xs), min(ys), text, float(score)))
    return out


def main():
    vid = sys.argv[1]
    video = sys.argv[2] if len(sys.argv) > 2 else 'dl/w4_%s.mp4' % vid
    base = 'frames/b23a_%s' % vid
    secs = json.load(open(os.path.join(base, 'sections.json'), encoding='utf-8'))
    for i, s in enumerate(secs['sections']):
        rep = s['rep']
        frame = os.path.join(base, 'f_%d_%g.png' % (i, rep))
        grab(video, rep, frame)
        rb, box = s['rb'], s['box']
        label = ''
        if rb:
            x, y, w, h = rb
            lbl = frame + '.lbl.png'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', frame,
                            '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), lbl],
                           check=True, capture_output=True)
            words = ocr_img(lbl, 0.3)
            label = ' '.join(t for _, _, t, _ in sorted(words, key=lambda r: (r[1], r[0])))
        pan = frame + '.pan.png'
        x, y, w, h = box
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', frame,
                        '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), pan],
                       check=True, capture_output=True)
        lines = ocr_img(pan, 0.45)
        print('#%d t=%s box=%s rb=%s' % (i, s['ranges'], box, rb))
        print("   LABEL='%s'" % label)
        for x0, y0, t, sc in sorted(lines, key=lambda r: (r[1], r[0])):
            print('   %s' % t)
        print()


if __name__ == '__main__':
    main()
