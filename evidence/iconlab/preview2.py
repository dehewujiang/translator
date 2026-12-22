"""图钉两选的对比：A1=斜图钉(E840/E842)  A2=横图钉(E718/E77A+on实心)"""
from PIL import Image, ImageDraw, ImageFont
MDL2 = "C:/Windows/Fonts/segmdl2.ttf"; YH = "C:/Windows/Fonts/msyh.ttc"
SCALE = 1.25; IB = round(28*SCALE); GB = round(32*SCALE); GAP = round(4*SCALE)
LIGHT = dict(bg="#FFFFFF", edge="#E2E6EC", icon="#6B7280", accent="#2563EB")
DARK = dict(bg="#1C2025", edge="#3A424C", icon="#909AA7", accent="#9DBBFF")
def rgba(h):
    h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
def g(ch, box, color, ratio=0.60):
    im = Image.new("RGBA",(box,box),(0,0,0,0))
    ImageFont.truetype(MDL2, round(box*ratio))
    ImageDraw.Draw(im).text((box/2, box/2+1), ch, font=ImageFont.truetype(MDL2, round(box*ratio)), fill=rgba(color), anchor="mm")
    return im
W=760; STRIP=96
img=Image.new("RGB",(W,20+STRIP*4+60),"#F7F8FA"); d=ImageDraw.Draw(img)
f=ImageFont.truetype(YH,16)
y=14
for 名, pin_off, pin_on in (("A1 斜图钉（推荐）","\uE840","\uE842"), ("A2 横图钉","\uE718","\uE77A")):
    for 模, pal in (("浅色",LIGHT),("深色",DARK)):
        d.text((20,y), f"{名} · {模}", font=f, fill="#555")
        y0=y+26
        d.rounded_rectangle([20,y0,W-20,y0+STRIP-16], radius=10, fill=pal["bg"], outline=pal["edge"], width=1)
        cy=y0+(STRIP-16)//2
        x=W-34
        for ch,box,col in (("\uE8BB",IB,pal["icon"]),("\uE8C8",IB,pal["icon"]),
                           (pin_off,IB,pal["icon"]),(pin_on,IB,pal["accent"])):
            im=g(ch,box,col); img.paste(im,(x-im.width,cy-im.height//2),im); x-=im.width+GAP
        ge=g("\uE713",GB,pal["icon"],0.62); img.paste(ge,(28,cy-ge.height//2),ge)
        y+=STRIP+4
img.save("evidence/iconlab/preview2.png"); print("ok")
