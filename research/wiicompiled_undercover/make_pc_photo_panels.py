#!/usr/bin/env python3
"""Generate owner-local 1024x512 RGBA panels for a9f8b85's Classic atlas hook.
Requires Pillow; no game data required. Photo source downloads are optional.
"""
import argparse
import io
from pathlib import Path
import urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

SOURCES = {
    'ps4': 'https://upload.wikimedia.org/wikipedia/commons/5/59/DualShock_4.jpg',
    'xbox': 'https://upload.wikimedia.org/wikipedia/commons/6/67/Microsoft-Xbox-One-controller.jpg',
}
# Measured on 1920x1080 owner screenshot via SIFT + affine RANSAC
# of the previous PS4 panel. Panel pixel -> window pixel.
AFFINE = (0.383078836, 0.763236179, 566.394724,
          -0.372086238, 0.741464986, 623.509591)
# Keep all corners inside the measured transformed source rectangle.
LEFT, TOP, WIDTH, HEIGHT = 694, 506, 528, 234
SCALE = 3


def photo(device, path):
    if path:
        return Image.open(path).convert('RGBA')
    req = urllib.request.Request(SOURCES[device], headers={'User-Agent':'UndercoverPC-ArtBuilder/1.0 (owner-local controller artwork)'})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read(16*1024*1024+1)
    if len(data)>16*1024*1024:
        raise ValueError('photo exceeds 16 MiB')
    return Image.open(io.BytesIO(data)).convert('RGBA')


def cutout(im):
    im.thumbnail((1200,1200), Image.Resampling.LANCZOS)
    alpha=im.getchannel('A')
    if alpha.getextrema()[0] < 128:
        box=alpha.getbbox()
        if not box:
            raise ValueError('empty transparent photo')
        return im.crop(box)
    # Black controller on near-white studio background. Flood only
    # border-connected pixels, preserving interior white button markings.
    lum=ImageOps.grayscale(im)
    mask=lum.point(lambda p:255 if p>=225 else 0)
    mask=ImageOps.expand(mask,border=1,fill=255)
    ImageDraw.floodfill(mask,(0,0),128,thresh=0)
    mask=mask.crop((1,1,1+im.width,1+im.height))
    alpha=mask.point(lambda p:0 if p==128 else 255).filter(ImageFilter.GaussianBlur(.65))
    im.putalpha(alpha)
    box=alpha.point(lambda p:255 if p>32 else 0).getbbox()
    if not box or (box[2]-box[0])<im.width*.25 or (box[3]-box[1])<im.height*.25:
        raise ValueError('failed to isolate controller; supply transparent PNG')
    return im.crop(box)


def font(size,bold=False):
    names = (['C:/Windows/Fonts/arialbd.ttf','DejaVuSans-Bold.ttf'] if bold else
             ['C:/Windows/Fonts/arial.ttf','DejaVuSans.ttf'])
    for name in names:
        try: return ImageFont.truetype(name,size*SCALE)
        except OSError: pass
    raise RuntimeError('Arial or DejaVu Sans font required')


def compose(device, im):
    canvas=Image.new('RGBA',(WIDTH*SCALE,HEIGHT*SCALE))
    draw=ImageDraw.Draw(canvas)
    def text(x,y,s,size=17,fill='white',bold=False,anchor='lm'):
        draw.text((round(x*SCALE),round(y*SCALE)),s,font=font(size,bold),fill=fill,anchor=anchor,stroke_width=SCALE,stroke_fill=(12,15,18,240))
    ps=device=='ps4'
    # Put actual controller photo in central column; no baked garage/title/Done.
    pad=cutout(im)
    pad.thumbnail((192*SCALE,175*SCALE),Image.Resampling.LANCZOS)
    canvas.alpha_composite(pad,((WIDTH*SCALE-pad.width)//2,(HEIGHT*SCALE-pad.height)//2+4*SCALE))
    text(WIDTH/2,17,'DUALSHOCK 4' if ps else 'XBOX ONE',18,bold=True,anchor='mm')
    left=[('L2' if ps else 'LT','Brake / Reverse'),('D-pad Up','Engage Event'),('D-pad Down','Start Pursuit'),('Left stick','Steer'),('Share' if ps else 'View','Reset Car')]
    right=[('R2' if ps else 'RT','Accelerate'),('R1' if ps else 'RB','Change View'),('Square' if ps else 'X','Speedbreaker'),('Circle' if ps else 'B','Nitrous'),('Cross' if ps else 'A','Handbrake'),('Right stick','Freelook'),('Options' if ps else 'Menu','Pause')]
    for x,rows,step in [(8,left,39),(367,right,28)]:
        for i,(button,action) in enumerate(rows):
            y=37+i*step
            text(x,y,button,13,fill='#CBD5E1',bold=True)
            text(x,y+15,action,16,fill='#FFC23A' if action in ('Accelerate','Brake / Reverse','Nitrous','Handbrake') else 'white')
    return canvas


def prewarp(canvas):
    # PIL samples the source for every destination pixel. For each panel
    # pixel, sample the upright screen-space design at its projected point.
    a,b,c,d,e,f=AFFINE
    coeff=(a*SCALE,b*SCALE,(c-LEFT)*SCALE,d*SCALE,e*SCALE,(f-TOP)*SCALE)
    return canvas.transform((1024,512),Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC,fillcolor=(0,0,0,0))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--ps4',type=Path,help='optional local photo/transparent PNG')
    ap.add_argument('--xbox',type=Path,help='optional local photo/transparent PNG')
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    # Generate both before replacing existing game assets.
    panels={}
    for dev in SOURCES:
        upright=compose(dev,photo(dev,getattr(args,dev)))
        warp=prewarp(upright)
        assert len(warp.tobytes())==2097152
        panels[dev]=(upright,warp)
    for dev,(upright,warp) in panels.items():
        base=args.output/f'undercover_pc_panel_{dev}.rgba'
        temp=base.with_suffix('.tmp');temp.write_bytes(warp.tobytes());temp.replace(base)
        upright.save(args.output/f'undercover_pc_panel_{dev}_preview.png')
        print(f'{base}: {base.stat().st_size} bytes')
    (args.output/'undercover_pc_panel_credits.txt').write_text(
        'Default photographs: Evan-Amos, public domain (Wikimedia Commons).\n'
        'DualShock 4: https://commons.wikimedia.org/wiki/File:DualShock_4.jpg\n'
        'Xbox One: https://commons.wikimedia.org/wiki/File:Microsoft-Xbox-One-controller.jpg\n'
        'Modifications: background removal, cropping, resizing and UI composition.\n'
        'If local photos were supplied, check and record their own source/license.\n',encoding='utf-8')

if __name__=='__main__': main()
