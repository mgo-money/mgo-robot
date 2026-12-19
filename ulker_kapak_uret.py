import os
from PIL import Image, ImageDraw, ImageFilter
import kapak as K
W,H=1280,720
def cover(p):
    im=Image.open(p).convert("RGB"); r=max(W/im.width,H/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    return im
def yap(foto,cikis,odak=0.5,sat=("ÜLKER NASIL","KURULDU?"),rozet="1944 · BİR HANDA BAŞLADI"):
    im=cover(foto); x=int((im.width-W)*odak); im=im.crop((x,(im.height-H)//2,x+W,(im.height-H)//2+H))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for y in range(H):  # lacivert-kirmizi karartma
        a=int(70+120*abs(y-H/2)/(H/2)); d.line([(0,y),(W,y)],fill=(8,14,40,a))
    im=Image.alpha_composite(im.convert("RGBA"),ov)
    d=ImageDraw.Draw(im)
    # kirmizi serit
    d.rectangle([0,250,W,470],fill=(190,22,38,120))
    f=K.font(128); f2=K.font(150)
    for s,y,fn,c in ((sat[0],360-62,f,(255,255,255)),(sat[1],360+62,f2,(255,255,255))):
        pass
    d.text((W//2,312),sat[0],font=K.font(120),fill=(255,255,255),anchor="mm",stroke_width=8,stroke_fill=(10,10,30))
    d.text((W//2,430),sat[1],font=K.font(120),fill=(255,226,120),anchor="mm",stroke_width=8,stroke_fill=(10,10,30))
    ft=K.font(46); tw=d.textlength(rozet,font=ft)
    d.rounded_rectangle([W//2-tw/2-26,60,W//2+tw/2+26,128],radius=14,fill=(255,255,255,235))
    d.text((W//2,95),rozet,font=ft,fill=(190,22,38),anchor="mm")
    im.convert("RGB").save(cikis,quality=93)
os.makedirs("kapak_aday",exist_ok=True)
yap("ozel/ulker_sabri.jpg","kapak_aday/uzun_ulker_kapak.jpg",odak=0.35)
yap("ozel/ulker_fb_stadyum.jpg" if False else "ozel/ulker_potibor.jpg","kapak_aday/uzun_ulker_kapak_B.jpg",odak=0.5)
