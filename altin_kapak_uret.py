from PIL import Image, ImageDraw, ImageFilter
import efektler as E
W,H=1920,1080
im=Image.open("ozel/altin_kapak_bg.jpg").convert("RGB")
o=max(W/im.width,H/im.height); im=im.resize((int(im.width*o)+1,int(im.height*o)+1),Image.LANCZOS)
im=im.crop((0,(im.height-H)//2,W,(im.height-H)//2+H))
# ust-orta bolgeyi koyulastir (yazi okunsun), altinlar yine gorunur
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(0,640):
    a=int(175*(1-abs(y-330)/330)**0.6) if y>=0 else 0
    d.line([(0,y),(W,y)],fill=(2,4,12,max(0,a)))
im=Image.alpha_composite(im.convert("RGBA"),ov)
d=ImageDraw.Draw(im)
def yaz(xy,t,f,fill,st=14):
    d.text(xy,t,font=f,fill=fill,anchor="mm",stroke_width=st,stroke_fill=(0,0,0,255))
# ust seridi
d.rounded_rectangle([430,44,1490,150],radius=24,fill=(206,40,40,255),outline=(0,0,0,255),width=6)
yaz((960,98),"ALTINDA SON DURUM NE?",E.anton(74),(255,255,255,255),0)
yaz((960,310),"ALTINI OLAN",E.anton(250),(255,255,255,255),16)
yaz((960,545),"MUTLAKA İZLESİN!",E.anton(250),(255,205,40,255),16)
d.rounded_rectangle([250,800,1670,960],radius=70,fill=(255,205,40,255),outline=(0,0,0,255),width=8)
d.text((960,880),"2027'DE ALTIN NE OLACAK?",font=E.anton(112),fill=(15,15,20,255),anchor="mm")
im=im.convert("RGB").resize((1280,720),Image.LANCZOS)
im.save("kapak_aday/uzun_altin_kapak.jpg",quality=92)
im.resize((320,180),Image.LANCZOS).save("/tmp/kapak_kucuk.jpg")
