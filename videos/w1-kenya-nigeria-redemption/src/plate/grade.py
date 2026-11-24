from PIL import Image

# ---- 1. gradient-map the clean b_09 geometry onto b_01's vivid antier-blue ramp ----
teal = Image.open('plate/savanna_teal.png').convert('RGB')   # clean geometry, no seams
lum  = teal.convert('L')

# b_01 blue ramp: darkest shadow -> lightest sky (sampled to match the team hook)
stops = [(0,(10,31,63)),(36,(17,47,88)),(80,(26,67,120)),(120,(55,110,170)),
         (160,(120,170,215)),(200,(180,212,240)),(228,(214,232,247)),(255,(240,247,253))]
lut_r=[0]*256; lut_g=[0]*256; lut_b=[0]*256
for i in range(len(stops)-1):
    p0,c0=stops[i]; p1,c1=stops[i+1]
    for x in range(p0,p1+1):
        t=(x-p0)/(p1-p0)
        lut_r[x]=int(c0[0]+(c1[0]-c0[0])*t)
        lut_g[x]=int(c0[1]+(c1[1]-c0[1])*t)
        lut_b[x]=int(c0[2]+(c1[2]-c0[2])*t)
r=lum.point(lut_r); g=lum.point(lut_g); b=lum.point(lut_b)
blue=Image.merge('RGB',(r,g,b))
blue.save('plate/savanna_blue.png')

# compare vs team b_01
t=Image.open('bef/b_01.png').convert('RGB').resize((640,360))
p=blue.resize((640,360))
cmp=Image.new('RGB',(1288,360),'white'); cmp.paste(t,(0,0)); cmp.paste(p,(648,0)); cmp.save('plate/cmp_grade.png')

# ---- 2. real Nigeria flag (green-white-green, 1:2) ----
from PIL import ImageDraw
G=(0,135,81)
W,H=240,120
fl=Image.new('RGB',(W,H),'white')
d=ImageDraw.Draw(fl)
d.rectangle((0,0,W//3,H),fill=G)
d.rectangle((2*W//3,0,W,H),fill=G)
fl.save('assets/nigeria_flag.png')
print('saved blue plate + nigeria flag', fl.size)
