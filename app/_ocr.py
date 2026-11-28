from rapidocr_onnxruntime import RapidOCR
from PIL import Image
ocr = RapidOCR()
for name in ["entry.png", "_300.png"]:
    res, _ = ocr(name)
    print("===", name, "===", "items:", 0 if not res else len(res))
    if res:
        for box, text, score in res:
            x = min(p[0] for p in box); y = min(p[1] for p in box)
            print(f"{score:.2f} @({x:.0f},{y:.0f}) {text}")
