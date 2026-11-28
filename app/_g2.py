from PIL import Image
im=Image.open("entry.png").convert("L")
pos={"ship":(215,247),"drone":(615,247),"eiffel":(215,437),"plane":(615,437),"helmet":(215,627),"gavel":(615,627),"ballot":(215,817),"storm":(615,817)}
for name,(cx,cy) in pos.items():
    crop=im.crop((cx,cy,cx+54,cy+54))
    print(f"--- {name} ---")
    for y in range(54):
        line=""
        for x in range(54):
            v=crop.getpixel((x,y))
            line += " " if v<45 else ("." if v<75 else ("+" if v<130 else ("#" if v<200 else "@")))
        print(line)
