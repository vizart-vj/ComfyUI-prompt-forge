import os
import sys
import json
import math
import random

try:
    from PIL import Image, ImageDraw, ImageFilter
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("Pillow required")

def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def create_complex_bg(size, palette, complexity=5):
    img = Image.new("RGB", size, palette[0])
    draw = ImageDraw.Draw(img)
    w, h = size
    
    for _ in range(complexity):
        shape_type = random.choice(["circle", "rect", "triangle"])
        color = random.choice(palette)
        alpha_color = lerp(color, palette[0], 0.6)
        
        x1 = random.randint(-w//4, w)
        y1 = random.randint(-h//4, h)
        x2 = x1 + random.randint(w//4, w//2)
        y2 = y1 + random.randint(h//4, h//2)
        
        if shape_type == "circle":
            draw.ellipse([x1, y1, x2, y2], fill=alpha_color)
        elif shape_type == "rect":
            draw.rectangle([x1, y1, x2, y2], fill=alpha_color)
        else:
            points = [(x1, y2), ((x1+x2)//2, y1), (x2, y2)]
            draw.polygon(points, fill=alpha_color)
    
    for _ in range(3):
        x = random.randint(0, w)
        y = random.randint(0, h)
        r = random.randint(w//8, w//3)
        color = lerp(random.choice(palette), (255,255,255), 0.3)
        draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    
    return img

def create_scene_image(name, description, size=(256, 256)):
    desc_lower = description.lower()
    
    if any(w in desc_lower for w in ["dark", "shadow", "gothic", "vampire", "demon", "void", "noir"]):
        palette = [(30, 20, 40), (60, 30, 50), (100, 40, 60), (20, 10, 30)]
    elif any(w in desc_lower for w in ["fire", "volcanic", "dragon", "battle", "flame"]):
        palette = [(180, 60, 20), (220, 100, 30), (140, 40, 10), (255, 140, 50)]
    elif any(w in desc_lower for w in ["water", "ocean", "underwater", "ice", "frozen"]):
        palette = [(20, 60, 120), (40, 100, 160), (80, 140, 200), (120, 180, 220)]
    elif any(w in desc_lower for w in ["forest", "nature", "green", "leaf", "druid"]):
        palette = [(30, 80, 40), (60, 120, 60), (100, 160, 80), (80, 140, 70)]
    elif any(w in desc_lower for w in ["neon", "cyber", "futuristic", "sci-fi", "tech", "space"]):
        palette = [(20, 10, 40), (200, 0, 100), (0, 200, 180), (100, 0, 200)]
    elif any(w in desc_lower for w in ["gold", "royal", "holy", "divine", "angel", "celestial"]):
        palette = [(200, 170, 80), (240, 210, 120), (180, 150, 60), (220, 190, 100)]
    elif any(w in desc_lower for w in ["magic", "mystical", "ethereal", "dreamy", "fantasy"]):
        palette = [(100, 60, 140), (150, 100, 180), (80, 40, 120), (180, 140, 200)]
    elif any(w in desc_lower for w in ["desert", "sand", "sun", "warm"]):
        palette = [(200, 160, 100), (240, 200, 140), (180, 140, 80), (220, 180, 120)]
    elif any(w in desc_lower for w in ["steel", "metal", "armor", "knight", "plate"]):
        palette = [(140, 140, 160), (180, 180, 200), (120, 120, 140), (160, 160, 180)]
    elif any(w in desc_lower for w in ["purple", "violet", "mage", "wizard", "sorcer"]):
        palette = [(80, 40, 120), (120, 60, 160), (100, 50, 140), (140, 80, 180)]
    elif any(w in desc_lower for w in ["red", "crimson", "blood", "warrior"]):
        palette = [(140, 30, 30), (180, 50, 50), (120, 20, 20), (160, 40, 40)]
    elif any(w in desc_lower for w in ["blue", "azure", "sky", "ocean"]):
        palette = [(40, 80, 140), (60, 100, 160), (80, 120, 180), (100, 140, 200)]
    elif any(w in desc_lower for w in ["pink", "cherry", "blossom", "sakura"]):
        palette = [(220, 140, 160), (240, 180, 200), (200, 120, 140), (255, 200, 220)]
    else:
        palette = [(80, 80, 100), (120, 120, 140), (100, 100, 120), (140, 140, 160)]
    
    img = create_complex_bg(size, palette, complexity=random.randint(6, 12))
    
    draw = ImageDraw.Draw(img)
    w, h = size
    
    for _ in range(random.randint(20, 40)):
        x = random.randint(0, w)
        y = random.randint(0, h)
        r = random.randint(2, 8)
        brightness = random.randint(150, 255)
        color = (brightness, brightness, brightness)
        draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    
    img = img.filter(ImageFilter.GaussianBlur(radius=1))
    
    for _ in range(random.randint(3, 6)):
        x1 = random.randint(0, w)
        y1 = random.randint(0, h)
        x2 = random.randint(0, w)
        y2 = random.randint(0, h)
        color = lerp(random.choice(palette), (255,255,255), 0.4)
        width = random.randint(1, 3)
        draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
    
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    
    return img

def generate_all(data_dir):
    if not HAS_PIL:
        print("Pillow required")
        return
    
    json_path = os.path.join(data_dir, "promptforge_data.json")
    if not os.path.exists(json_path):
        print(f"No data file: {json_path}")
        return
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    node_dir = os.path.dirname(os.path.abspath(__file__))
    images_base = os.path.join(node_dir, "images")
    
    for category in ["styles", "characters", "outfits"]:
        cat_dir = os.path.join(images_base, category)
        os.makedirs(cat_dir, exist_ok=True)
        
        for name, val in data.get(category, {}).items():
            safe_name = "".join(c for c in name if c.isalnum() or c in "-_").strip()
            img_path = os.path.join(cat_dir, f"{safe_name}.jpg")
            
            desc = val.get("description", name) if isinstance(val, dict) else name
            img = create_scene_image(name, desc)
            img.save(img_path, "JPEG", quality=88)
            print(f"  {category}/{name}")
    
    print("\nDone!")

if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
    print(f"Generating images: {data_dir}")
    generate_all(data_dir)
