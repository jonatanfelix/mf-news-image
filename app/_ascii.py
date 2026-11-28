from PIL import Image
im=Image.open("entry.png").convert("L").resize((96,48))
chars=" .:-=+*#%@"
px=im.load()
for y in range(48):
    print("".join(chars[min(9,px[x,y]*10//256)] for x in range(96)))
