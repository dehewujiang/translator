from PIL import Image, ImageDraw, ImageFont
codes = ["E713","E8C8","E8BB","E718","E77A","E840","E842","E8A9","E8B3","E711",
         "E70D","E70E","E70F","E710","E712","E714","E715","E716","E72C","E74E",
         "E721","E722","E723","E8E5","E8E7","E72E","E7C3","E7E8","E8EF","E90F"]
cell, cols = 96, 6
rows = (len(codes)+cols-1)//cols
img = Image.new("RGB", (cols*cell, rows*cell), "white")
d = ImageDraw.Draw(img)
f = ImageFont.truetype("C:/Windows/Fonts/segmdl2.ttf", 40)
cap = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 13)
for i, c in enumerate(codes):
    x0, y0 = (i%cols)*cell, (i//cols)*cell
    d.rectangle([x0, y0, x0+cell-1, y0+cell-1], outline="#ddd")
    d.text((x0+cell/2, y0+38), chr(int(c,16)), font=f, fill="#222", anchor="mm")
    d.text((x0+cell/2, y0+80), c, font=cap, fill="#888", anchor="mm")
img.save("evidence/iconlab/probe.png")
print("ok")
