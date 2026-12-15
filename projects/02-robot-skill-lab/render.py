"""Render recorded planar simulation frames to a GIF (pip install pillow)."""
import argparse,json
from PIL import Image,ImageDraw,ImageFont
from sim import BINS

def render(report,path):
    frames=report['frames']
    if not frames: raise ValueError('No planar frames to render')
    output=[]; W,H=820,650; origin=(125,335); scale=500
    def pt(xy): return (round(origin[0]+xy[0]*scale),round(origin[1]-xy[1]*scale))
    font=ImageFont.load_default(size=17)
    title=ImageFont.load_default(size=25)
    colors={'red':'#d33b40','blue':'#246cbe'}
    for i,f in enumerate(frames):
        im=Image.new('RGB',(W,H),'#f5f7fa'); d=ImageDraw.Draw(im)
        d.text((24,16),'ROBOT AGENT / PLANAR SIMULATION',font=title,fill='#182b40')
        d.text((24,50),f"{report['mode'].upper()}  |  seed {report['seed']}  |  frame {i+1}/{len(frames)}",font=font,fill='#53667b')
        for x in range(0,8):
            xx=origin[0]+x*scale/10; d.line((xx,78,xx,591),fill='#e2e7ed')
        for y in range(-3,4):
            yy=origin[1]-y*scale/10; d.line((45,yy,790,yy),fill='#e2e7ed')
        for c,xy in BINS.items():
            x,y=pt(xy); r=.085*scale
            d.ellipse((x-r,y-r,x+r,y+r),fill='#f9dfe0' if c=='red' else '#dbeafa',outline=colors[c],width=3)
            d.text((x-37,y-r-24),c.upper()+' BIN',font=font,fill=colors[c])
        base=pt((0,0)); elbow=pt(f['elbow']); tip=pt(f['tip'])
        d.line([base,elbow,tip],fill='#354b60',width=17,joint='curve')
        for x,y in [base,elbow]: d.ellipse((x-13,y-13,x+13,y+13),fill='#778da3',outline='#243a50',width=3)
        for k,v in f['objects'].items():
            x,y=pt(v['xy']); r=12
            d.rounded_rectangle((x-r,y-r,x+r,y+r),radius=4,fill=colors[v['color']],outline='#ffffff',width=2)
            d.text((x-4,y-9),k[-1],font=font,fill='white')
        x,y=tip; d.ellipse((x-8,y-8,x+8,y+8),outline='#0b9e85',width=4)
        d.rounded_rectangle((520,91,790,290),radius=12,fill='white',outline='#d9e1ea',width=2)
        d.text((538,110),'WORLD STATE',font=font,fill='#182b40')
        for j,(c,xy) in enumerate(BINS.items()):
            count=sum(v['color']==c and k!=f['held'] and ((v['xy'][0]-xy[0])**2+(v['xy'][1]-xy[1])**2)**.5 < .085 for k,v in f['objects'].items())
            d.text((538,151+j*36),f'{c.upper()} SORTED: {count}/2',font=font,fill=colors[c])
        d.text((538,232),f"HELD: {f['held'] or '-'}",font=font,fill='#182b40')
        d.rectangle((0,600,W,H),fill='#182b40')
        d.text((24,614),f"{f['event']}   |   held: {f['held'] or '-'}",font=font,fill='white')
        output.append(im)
    durations=[70 if f['event']=='move' else 450 for f in frames]; durations[-1]=1300
    output[0].save(path,save_all=True,append_images=output[1:],duration=durations,loop=0,optimize=True)
    output[-1].save(str(path).rsplit('.',1)[0]+'_final.png')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('trace'); p.add_argument('output'); a=p.parse_args(); render(json.load(open(a.trace,encoding='utf-8')),a.output)
