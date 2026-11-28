from PIL import Image
im=Image.open("entry.png").convert("RGB")
# glyph boxes: card x+3+14 => 215 / 615, y=card_y+11, 54px
rows=[236,426,616,806]
for i,(cx,cy) in enumerate([(215,y+11) for y in rows]+[(615,y+11) for y in rows]):
    crop=im.crop((cx,cy,cx+54,cy+54)).convert("L").resize((30,30))
    print(f"--- glyph {i+1} ---")
    for y in range(30):
        line=""
        for x in range(30):
            v=crop.getpixel((x,y))
            line += " " if v<45 else ("." if v<80 else ("+" if v<140 else ("#" if v<210 else "@")))
        print(line)
