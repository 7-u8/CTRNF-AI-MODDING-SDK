"""Create visual comparison sheets and a review movie from Blender renders."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BG = '#151c29'
FG = '#edf2f9'
MUTED = '#9eb0c9'


def typography(size):
    try:
        return ImageFont.truetype('arial.ttf', size)
    except OSError:
        return ImageFont.load_default()


def sheet(source, output, tags, views, title):
    width, top, left = 276, 118, 145
    canvas = Image.new('RGB', (left + len(views) * width + 20, top + len(tags) * width + 20), BG)
    pen = ImageDraw.Draw(canvas)
    pen.text((26, 28), title, fill=FG, font=typography(32))
    pen.text((26, 68), 'CUSA13795 · 1.21     Native mesh, packed textures and offline animation playback', fill=MUTED, font=typography(17))
    for j, (view, label) in enumerate(views):
        pen.text((left + j * width + 7, top - 23), label, fill=FG, font=typography(17))
    for i, (tag, label) in enumerate(tags):
        y = top + i * width
        pen.multiline_text((22, y + 15), label, fill=FG, font=typography(17))
        for j, (view, _) in enumerate(views):
            with Image.open(source / f'{tag}_{view}.png') as image:
                canvas.paste(image.resize((width - 8, width - 8), Image.Resampling.LANCZOS), (left + j * width, y))
    canvas.save(output, optimize=True)


def video(motion, output, tags=('v2', 'v3'), labels=None):
    labels = labels or {}
    import cv2
    import numpy as np

    captions = {'steer': 'Steering partial over driving idle', 'boost': 'Boost', 'land': 'Landing',
                'hit': 'Collision reaction', 'idle_02': 'Idle expression and blinks',
                'podium_victory': 'Podium victory', 'podium_lose': 'Podium defeat',
                'lab_inertia_course': 'Spring–damper experiment · Blender only'}
    writer = cv2.VideoWriter(str(output), cv2.VideoWriter_fourcc(*'mp4v'), 15, (608, 352))
    if not writer.isOpened():
        raise RuntimeError('OpenCV could not open the MP4 writer')
    try:
        for clip, caption in captions.items():
            if not (motion / clip).is_dir():
                continue
            options = tuple(tags) if not clip.startswith('lab_') else (tags[-1],)
            names = sorted((motion / clip / options[0]).glob('*.png'))
            if not names:
                raise FileNotFoundError(f'No frames for {clip}')
            for reference in names:
                frame = Image.new('RGB', (608, 352), BG)
                pen = ImageDraw.Draw(frame)
                pen.text((24, 14), caption, fill=FG, font=typography(23))
                for i, tag in enumerate(options):
                    x = 24 + i * 288 if len(options) == 2 else (168 if len(options) == 1 else 8 + i * 200)
                    with Image.open(motion / clip / tag / reference.name) as image:
                        frame.paste(image, (x, 50))
                    pen.text((x, 327), labels.get(tag, tag.upper()), fill=MUTED, font=typography(16))
                writer.write(cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR))
    finally:
        writer.release()
    probe = cv2.VideoCapture(str(output))
    okay, _ = probe.read()
    probe.release()
    if not okay:
        raise RuntimeError('The encoded animation preview is unreadable')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('review', type=Path)
    p.add_argument('--video', action='store_true')
    p.add_argument('--tags', default='babycrash=Baby Crash,v2=Heimerdinger V2,v3=Heimerdinger V3',
                   help='tag=Label,... rows of the motion sheet and video; the native baseline donor first')
    p.add_argument('--kart-tags', help='tag=Label,... rows of the kart sheet (default: --tags)')
    p.add_argument('--source-label', help='add a row for the original model (needs source_* renders)')
    p.add_argument('--prefix', default='Heimerdinger', help='output file name prefix')
    args = p.parse_args()
    root = args.review
    parse = lambda t: tuple((k, v.replace(' ', '\n', 1) if ' ' in v else v) for k, v in (kv.split('=', 1) for kv in t.split(',')))
    motion_rows = parse(args.tags)
    kart_rows = parse(args.kart_tags) if args.kart_tags else motion_rows
    if args.source_label:
        kart_rows += (('source', args.source_label),)
    sheet(root / 'renders', root / f'{args.prefix}_Kart_Comparison.png', kart_rows,
          (('front', 'Front'), ('side', 'Side'), ('rear', 'Rear'), ('top', 'Top'), ('threequarter', 'Three-quarter')),
          'CTR:NF native kart and character comparison')
    sheet(root / 'renders', root / f'{args.prefix}_Motion_Comparison.png', motion_rows,
          (('grip', 'Wheel grip'), ('idle_02_1', 'Idle expression'), ('steer_2', 'Steering'),
           ('land_1', 'Landing'), ('hit_1', 'Collision'), ('podium_victory_1', 'Victory')),
          'Native animation and outfit comparison')
    if args.video:
        video(root / 'motion_frames', root / f'{args.prefix}_Animation_Review.mp4', [k for k, _ in motion_rows[1:]],
              {k: v.replace('\n', ' ') for k, v in motion_rows})
