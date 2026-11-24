from PIL import Image
im = Image.open('bef/b_09.png').convert('RGB')
def cp(dst, src):
    w,h = dst[2]-dst[0], dst[3]-dst[1]
    im.paste(im.crop(src).resize((w,h)), (dst[0],dst[1]))
# title + subtitle text (on sky) <- clean sky to the right
cp((130,175,820,380), (1000,175,1690,380))
# logo (sky) <- clean sky left
cp((1500,65,1825,195), (1070,65,1395,195))
# small coin (sky) <- clean sky to its right
cp((250,500,350,595), (480,500,580,595))
# stray frond fragment left <- clean sky above
cp((120,260,200,340), (120,150,200,230))
# dashed node circle (savanna) <- clean savanna to its right
cp((1250,572,1360,662), (1410,572,1520,662))
# dotted path line : cover with a thin band of the smooth haze just above it (minimal shift = no visible seam)
band = im.crop((0,592,1920,616))
im.paste(band, (0,614))
im.paste(band, (0,630))
im.save('plate/savanna_teal.png')
# blue-toned variant: rotate hue teal->antier blue, keep value
import colorsys
hsv = im.convert('HSV')
H,Sc,V = hsv.split()
Hp = H.point(lambda h: (h+16) % 256)      # nudge hue toward blue
Sp = Sc.point(lambda s: min(255,int(s*1.05)))
blue = Image.merge('HSV',(Hp,Sp,V)).convert('RGB')
blue.save('plate/savanna_blue.png')
# previews
im.resize((640,360)).save('plate/prev_teal.png')
blue.resize((640,360)).save('plate/prev_blue.png')
from PIL import Image as I2
g=I2.new('RGB',(1280,360),'white'); g.paste(im.resize((640,360)),(0,0)); g.paste(blue.resize((640,360)),(640,0)); g.save('plate/savanna_sm.png')
print('saved teal + blue plates')
