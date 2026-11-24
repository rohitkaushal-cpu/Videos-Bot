from PIL import Image

# 1) COIN: strip stray green specks (coin has no green), keep alpha
c = Image.open('coin.png').convert('RGBA')
px = c.load()
for y in range(c.height):
    for x in range(c.width):
        r,g,b,a = px[x,y]
        if a>0 and g > r+12 and g > b+12:   # greenish -> drop
            px[x,y] = (r,g,b,0)
c.save('coin.png')

# 2) KENYA FLAG: tight crop to the coloured flag only (drop white matte + grey halo)
k = Image.open('assets/kenya_flag.png').convert('RGB')
k.crop((13,15,151,122)).save('assets/kenya_flag.png')

# 3) DOME STRIP: re-crop from b_03 higher so the full coin at the apex is kept
b3 = Image.open('bef/b_03.png').convert('RGB')
b3.crop((0,372,1920,1080)).save('assets/dome_strip.png')

print('coin+flag+dome regenerated',
      Image.open('assets/kenya_flag.png').size,
      Image.open('assets/dome_strip.png').size)
