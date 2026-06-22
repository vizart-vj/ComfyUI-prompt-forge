import os
import sys
import json
import time
from aiohttp import web

try:
    from server import PromptServer
    HAS_PROMPT_SERVER = True
except ImportError:
    HAS_PROMPT_SERVER = False
    print("[PromptForge] Warning: server module not found")

IS_WINDOWS = sys.platform == "win32"

def normalize_path(path):
    path = path.strip().strip('"').strip("'")
    if IS_WINDOWS:
        path = path.replace("/", "\\")
    else:
        path = path.replace("\\", "/")
    return path

BUILTIN_DATA = {
    "styles": {
        "Cinematic": {"description": "cinematic shot, 8k uhd, highly detailed, dramatic volumetric lighting, shallow depth of field, film grain, color grading", "image": ""},
        "Anime": {"description": "anime aesthetic, vibrant saturated colors, studio ghibli inspired, cel shading, detailed background, soft lighting", "image": ""},
        "Photorealistic": {"description": "photorealistic, 8k uhd, hyper detailed skin texture, natural lighting, DSLR quality, sharp focus, RAW photo", "image": ""},
        "Oil Painting": {"description": "oil painting on canvas, visible brushstrokes, rich impasto texture, classical art style, museum quality, masterpiece", "image": ""},
        "Watercolor": {"description": "watercolor painting, soft bleeding edges, transparent washes, wet-on-wet technique, paper texture visible, delicate colors", "image": ""},
        "Cyberpunk": {"description": "cyberpunk aesthetic, neon lights, rain-soaked streets, holographic displays, futuristic city, high contrast, chromatic aberration", "image": ""},
        "Fantasy Art": {"description": "fantasy illustration, magical atmosphere, ethereal glow, epic composition, detailed environment, painterly style, concept art", "image": ""},
        "Sci-Fi": {"description": "science fiction, futuristic technology, space station, metallic surfaces, holographic UI, clean design, lens flare", "image": ""},
        "Gothic": {"description": "gothic style, dark atmosphere, dramatic shadows, ornate architecture, candlelight, mysterious mood, venetian aesthetics", "image": ""},
        "Steampunk": {"description": "steampunk aesthetic, brass gears, Victorian machinery, clockwork mechanisms, copper pipes, steam, industrial revolution", "image": ""},
        "Noir": {"description": "film noir style, high contrast black and white, dramatic shadows, venetian blinds, smoke, moody atmosphere, 1940s aesthetic", "image": ""},
        "Pop Art": {"description": "pop art style, bold colors, halftone dots, comic book aesthetic, Andy Warhol inspired, flat design, graphic", "image": ""},
        "Art Nouveau": {"description": "art nouveau, flowing organic lines, floral patterns, Alphonse Mucha inspired, ornate borders, elegant composition", "image": ""},
        "Minimalist": {"description": "minimalist design, clean lines, negative space, limited color palette, simple composition, modern aesthetic", "image": ""},
        "Surrealism": {"description": "surrealist art, dreamlike atmosphere, impossible geometry, Salvador Dali inspired, melting forms, bizarre juxtapositions", "image": ""},
        "Pixel Art": {"description": "pixel art, retro game style, 16-bit aesthetic, limited color palette, crisp pixels, nostalgic, chunky sprites", "image": ""},
        "Vaporwave": {"description": "vaporwave aesthetic, pink and purple gradients, retro 80s, glitch effects, Roman statues, neon grid, nostalgic", "image": ""},
        "Ukiyo-e": {"description": "japanese ukiyo-e woodblock print, flat colors, bold outlines, traditional composition, wave patterns, Hokusai inspired", "image": ""},
        "Concept Art": {"description": "concept art, detailed environment design, matte painting, epic scale, professional quality, industry standard, sharp details", "image": ""},
        "Dreamy": {"description": "dreamy ethereal atmosphere, soft glow, lens flare, pastel colors, magical particles, bokeh background, fairy tale mood", "image": ""}
    },
    "characters": {
        "Knight": {"description": "a noble knight in shining armor, strong jawline, determined expression, scars of battle, honor-bound warrior", "image": ""},
        "Sorceress": {"description": "a powerful sorceress with flowing magical energy, ancient knowledge in her eyes, robes shimmering with arcane symbols", "image": ""},
        "Dragon Rider": {"description": "a fearless dragon rider, leather armor, wind-swept hair, confident smirk, bond with their dragon companion", "image": ""},
        "Space Marine": {"description": "a battle-hardened space marine in power armor, tactical visor, battle scars, cybernetic enhancements, steely gaze", "image": ""},
        "Elf Archer": {"description": "a graceful elf archer, pointed ears, emerald eyes, nature-touched skin, deadly accurate, one with the forest", "image": ""},
        "Cyber Hacker": {"description": "a underground hacker with neural interface implants, hoodie, multiple screens reflecting on glasses, digital expertise", "image": ""},
        "Vampire Lord": {"description": "an ancient vampire lord, pale aristocratic features, crimson eyes, elegant dark clothing, predatory grace", "image": ""},
        "Samurai": {"description": "a disciplined samurai warrior, traditional topknot, stoic expression, katana at side, bushido code follower", "image": ""},
        "Pirate Captain": {"description": "a roguish pirate captain, weathered face, eye patch, tricorn hat, confident grin, tales of adventure", "image": ""},
        "Mech Pilot": {"description": "a skilled mech pilot in a high-tech cockpit, neural link helmet, focused expression, veteran of countless battles", "image": ""},
        "Forest Druid": {"description": "a wise forest druid, antler crown, living vines as clothing, moss-covered skin, ancient nature magic user", "image": ""},
        "Shadow Assassin": {"description": "a mysterious shadow assassin, face hidden in darkness, twin daggers, silent movement, master of stealth", "image": ""},
        "Celestial Angel": {"description": "a celestial angel with luminous wings, divine radiance, ethereal beauty, messenger of heaven, golden halo", "image": ""},
        "Demon King": {"description": "a fearsome demon king, massive horns, hellfire in eyes, obsidian armor, dark majesty, ruler of underworld", "image": ""},
        "Clockwork Golem": {"description": "a clockwork golem, intricate brass mechanisms, glowing core, steam-powered limbs, Victorian engineering marvel", "image": ""},
        "Elemental Mage": {"description": "an elemental mage channeling raw forces, swirling elements around hands, eyes glowing with power, arcane focus", "image": ""},
        "Cyborg Ninja": {"description": "a cybernetic ninja, sleek chrome limbs, optical camo suit, plasma blade, perfect blend of tech and tradition", "image": ""},
        "Forest Spirit": {"description": "an ethereal forest spirit, translucent skin, leaves for hair, glowing eyes, nature incarnate, guardian of woods", "image": ""},
        "Void Walker": {"description": "a void walker from another dimension, reality warping around them, cosmic horror aesthetic, tentacle appendages", "image": ""},
        "Holy Paladin": {"description": "a holy paladin in gleaming gold armor, divine light emanating, shield of faith, righteous protector of the innocent", "image": ""}
    },
    "outfits": {
        "Plate Armor": {"description": "full plate armor, polished silver steel, blue gemstone accents, ornate engravings, heraldic symbols", "image": ""},
        "Wizard Robe": {"description": "flowing purple wizard robe, gold embroidery, mystical runes glowing, star patterns, hooded, ancient fabric", "image": ""},
        "Leather Armor": {"description": "supple leather armor, brown and tan, buckle straps, practical design, lightweight, ranger style", "image": ""},
        "Silk Kimono": {"description": "elegant silk kimono, cherry blossom pattern, obi sash, flowing sleeves, traditional Japanese craftsmanship", "image": ""},
        "Space Suit": {"description": "advanced space suit, white and orange, life support systems, helmet with visor, NASA inspired, functional design", "image": ""},
        "Royal Gown": {"description": "magnificent royal gown, flowing fabric, jeweled bodice, train, velvet texture, queenly elegance", "image": ""},
        "Steampunk Vest": {"description": "victorian steampunk vest, brass buttons, gear accessories, pocket watch chain, leather trim, goggles on head", "image": ""},
        "Tactical Gear": {"description": "modern tactical gear, molle system, combat vest, knee pads, utility pouches, military grade, black ops", "image": ""},
        "Elven Chainmail": {"description": "elven mithril chainmail, flowing design, leaf motifs, lightweight yet strong, ancient elven craftsmanship", "image": ""},
        "Neon Jacket": {"description": "cyberpunk neon jacket, glowing trim, holographic patches, tech-wear style, synthetic materials, LED accents", "image": ""},
        "Dark Cloak": {"description": "deep black hooded cloak, shadows seem to cling to it, mysterious aura, concealing, assassin's garment", "image": ""},
        "Holy Vestments": {"description": "sacred holy vestments, white and gold, divine symbols, ceremonial embroidery, priestly garments, blessed fabric", "image": ""},
        "Biker Leather": {"description": "black leather biker outfit, studs and chains, skull motifs, worn-in look, rebellious attitude, road warrior", "image": ""},
        "Ancient Greaves": {"description": "ancient greek greaves and pteruges, bronze armor, red cape, Corinthian helmet, warrior of antiquity", "image": ""},
        "Tech Bodysuit": {"description": "sleek tech bodysuit, form-fitting, neural interface ports, smart fabric, minimalist design, futuristic", "image": ""},
        "Fur Coat": {"description": "luxurious fur coat, white arctic fox, opulent style, fur trim, expensive, winter fashion statement", "image": ""},
        "Pirate Garb": {"description": "classic pirate outfit, open shirt, sash belt, tall boots, weathered tricorn hat, swashbuckling style", "image": ""},
        "Monk Robes": {"description": "simple monk robes, brown and white, rope belt, humble appearance, sandals, spiritual simplicity", "image": ""},
        "Royal Armor": {"description": "ceremonial royal armor, gold inlay, velvet cape, crown helmet, majestic appearance, king's champion", "image": ""},
        "Shadow Weave": {"description": "shadow woven outfit, dark tendrils, void fabric, shifting darkness, anti-light properties, assassin's dream", "image": ""}
    },
    "scenarios": {
        "Battlefield": {"description": "epic battlefield, clashing armies, dramatic sky, smoke and fire, war banners flying, chaos of combat", "image": ""},
        "Enchanted Forest": {"description": "magical enchanted forest, bioluminescent plants, fairy lights, ancient trees, mystical atmosphere, hidden creatures", "image": ""},
        "Space Station": {"description": "futuristic space station interior, holographic displays, star views through windows, clean white corridors, high-tech", "image": ""},
        "Ancient Ruins": {"description": "ancient crumbling ruins, overgrown with vines, mysterious artifacts, forgotten civilization, archaeological discovery", "image": ""},
        "Neon City": {"description": "rain-soaked neon city street, holographic advertisements, flying cars, cyberpunk metropolis, night time", "image": ""},
        "Dragon's Lair": {"description": "inside a massive dragon's lair, treasure hoard, volcanic rock, smoke and embers, ancient bones, imposing scale", "image": ""},
        "Throne Room": {"description": "grand throne room, high vaulted ceilings, stained glass windows, ceremonial guards, seat of power, majestic", "image": ""},
        "Underwater Temple": {"description": "underwater ancient temple, coral covered pillars, bioluminescent sea life, sunken ruins, ethereal light rays", "image": ""},
        "Volcanic Forge": {"description": "volcanic forge, rivers of lava, molten metal, dwarven craftsmanship, heat haze, industrial fire", "image": ""},
        "Moonlit Garden": {"description": "serene moonlit garden, silver moonlight, glowing flowers, peaceful atmosphere, night blooming plants, magical", "image": ""},
        "Sky Castle": {"description": "floating sky castle above the clouds, waterfalls into the void, magical architecture, breathtaking views", "image": ""},
        "Post Apocalypse": {"description": "post-apocalyptic wasteland, ruined buildings, overgrown nature reclaiming, dust and debris, survival aesthetic", "image": ""},
        "Crystal Cave": {"description": "crystal filled cave, massive glowing crystals, refracted light, magical resonance, underground wonder", "image": ""},
        "Haunted Mansion": {"description": "gothic haunted mansion, candlelit corridors, dusty portraits, cobwebs, eerie atmosphere, supernatural presence", "image": ""},
        "Desert Oasis": {"description": "desert oasis, palm trees, crystal clear water, sand dunes, caravan in distance, golden sunset, exotic", "image": ""},
        "Frozen Tundra": {"description": "frozen arctic tundra, ice formations, aurora borealis, snow-covered landscape, biting cold, pristine wilderness", "image": ""},
        "Floating Islands": {"description": "archipelago of floating islands, waterfalls between them, lush vegetation, connecting bridges, magical realm", "image": ""},
        "Mech Hangar": {"description": "massive mech hangar, towering robots, maintenance crews, industrial lighting, scale of machines, preparation for battle", "image": ""},
        "Celestial Court": {"description": "celestial court of heaven, golden clouds, divine architecture, angelic choir, ethereal light, sacred space", "image": ""},
        "Void Realm": {"description": "the void realm between dimensions, cosmic horror, tentacles, stars and nebulae, reality breaking, otherworldly", "image": ""}
    },
    "templates": {
        "Fantasy Hero": {"text": "[Name 1], [Description 1], wearing [Outfit 1], [Style] style, [Scenario]"},
        "Sci-Fi Battle": {"text": "[Name 1], [Description 1], wearing [Outfit 1], in [Scenario], futuristic [Style] aesthetic"},
        "Dark Portrait": {"text": "portrait of [Name 1], [Description 1], [Outfit 1], dramatic lighting, [Style]"},
        "Dual Characters": {"text": "[Name 1] and [Name 2], [Description 1], [Description 2], [Style] style"},
        "Epic Scene": {"text": "epic [Scenario] scene, featuring [Name 1], [Description 1], wearing [Outfit 1], [Style]"},
        "Anime Battle": {"text": "anime style [Name 1], [Description 1], [Outfit 1], action pose, [Scenario], vibrant colors"},
        "Gothic Portrait": {"text": "gothic portrait, [Name 1], [Description 1], [Outfit 1], dark atmosphere, candlelight"},
        "Cyberpunk Scene": {"text": "cyberpunk [Name 1], [Description 1], [Outfit 1], neon lights, [Scenario]"},
        "Nature Scene": {"text": "[Name 1], [Description 1], in enchanted forest, [Outfit 1], magical atmosphere, [Style]"},
        "Royal Court": {"text": "royal [Name 1], [Description 1], wearing [Outfit 1], throne room, majestic [Style]"},
        "Space Adventure": {"text": "space explorer [Name 1], [Description 1], [Outfit 1], [Scenario], sci-fi [Style]"},
        "Mystical Scene": {"text": "mystical [Name 1], [Description 1], [Outfit 1], [Scenario], ethereal glow, [Style]"},
        "Battle Group": {"text": "battle scene, [Name 1] and [Name 2], [Description 1], [Description 2], [Style]"},
        "Steampunk Adventure": {"text": "steampunk [Name 1], [Description 1], [Outfit 1], brass gears, [Scenario]"},
        "Dreamy Portrait": {"text": "dreamy portrait of [Name 1], [Description 1], [Outfit 1], soft glow, pastel colors, [Style]"},
        "Three Heroes": {"text": "[Name 1], [Name 2], and [Name 3], heroes of [Scenario], [Style] style"},
        "Underwater Scene": {"text": "[Name 1], [Description 1], [Outfit 1], underwater temple, bioluminescent, [Style]"},
        "Post-Apocalyptic": {"text": "post-apocalyptic [Name 1], [Description 1], [Outfit 1], ruined city, survival, [Style]"},
        "Celestial Being": {"text": "celestial [Name 1], [Description 1], [Outfit 1], divine light, heavenly [Scenario], [Style]"},
        "Shadow Assassin": {"text": "shadow assassin [Name 1], [Description 1], [Outfit 1], darkness, [Scenario], noir [Style]"}
    },
    "history": []
}

def load_data(file_path):
    if not file_path:
        return _merge_user_with_builtin({})
    
    file_path = normalize_path(file_path)
    
    if not os.path.exists(file_path):
        try:
            dir_name = os.path.dirname(file_path)
            if dir_name and not os.path.exists(dir_name):
                os.makedirs(dir_name, exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump({}, f, indent=4, ensure_ascii=False)
        except Exception:
            pass
        return _merge_user_with_builtin({})
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            user_data = json.load(f)
        merged = _merge_user_with_builtin(user_data)
        _scan_images(file_path, merged)
        return merged
    except Exception:
        return _merge_user_with_builtin({})

def _scan_images(config_path, data):
    node_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(normalize_path(config_path))
    
    search_dirs = [
        os.path.join(node_dir, "images"),
        os.path.join(base_dir, "images")
    ]
    
    for cat in ["styles", "characters", "outfits"]:
        for images_dir in search_dirs:
            cat_dir = os.path.join(images_dir, cat)
            if not os.path.exists(cat_dir):
                continue
            for name in data.get(cat, {}):
                if isinstance(data[cat][name], dict) and not data[cat][name].get("image"):
                    safe_name = "".join(c for c in name if c.isalnum() or c in "-_").strip()
                    for ext in [".jpg", ".jpeg", ".png", ".webp"]:
                        img_path = os.path.join(cat_dir, f"{safe_name}{ext}")
                        if os.path.exists(img_path):
                            data[cat][name]["image"] = img_path
                            break

def _merge_user_with_builtin(user_data):
    merged = {}
    for key in BUILTIN_DATA:
        if key in ("templates", "history"):
            merged[key] = user_data.get(key, BUILTIN_DATA[key].copy())
        else:
            merged[key] = {}
            for name, val in BUILTIN_DATA[key].items():
                merged[key][name] = val.copy() if isinstance(val, dict) else {"description": val, "image": ""}
            for name, val in user_data.get(key, {}).items():
                if isinstance(val, str):
                    merged[key][name] = {"description": val, "image": ""}
                elif isinstance(val, dict):
                    if "image" not in val:
                        val["image"] = ""
                    merged[key][name] = val
    return merged

def save_data(file_path, data):
    file_path = normalize_path(file_path)
    try:
        user_save = {}
        for key in data:
            if key in ("templates", "history"):
                user_save[key] = data[key]
            else:
                user_save[key] = {}
                for name, val in data[key].items():
                    if name not in BUILTIN_DATA.get(key, {}):
                        user_save[key][name] = val
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(user_save, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[PromptForge] Save error: {e}")
        return False

def get_images_dir(config_path):
    node_dir = os.path.dirname(os.path.abspath(__file__))
    base = os.path.dirname(normalize_path(config_path))
    if not base:
        base = os.path.expanduser("~")
    
    user_images = os.path.join(base, "images")
    if os.path.exists(user_images):
        return user_images
    return os.path.join(node_dir, "images")

def get_icons_dir(config_path):
    base = os.path.dirname(normalize_path(config_path))
    if not base:
        base = os.path.expanduser("~")
    return os.path.join(base, "icons")

def setup_routes():
    if not HAS_PROMPT_SERVER:
        return
    
    @PromptServer.instance.routes.post("/promptforge/manage")
    async def manage_api(request):
        try:
            req = await request.json()
            action = req.get("action")
            config_path = req.get("config_path")
            category = req.get("category")
            name = req.get("name")
            value = req.get("value")

            data = load_data(config_path)

            if action == "add" and name:
                if category not in data:
                    data[category] = {}
                if category in ["styles", "characters", "outfits", "scenarios"]:
                    old = data[category].get(name, {})
                    if isinstance(old, str):
                        old = {"description": old, "image": ""}
                    elif not isinstance(old, dict):
                        old = {"description": value or "", "image": ""}
                    else:
                        old["description"] = value or old.get("description", "")
                    data[category][name] = old
                elif category == "templates":
                    data[category][name] = {"text": value or ""}
                else:
                    data[category][name] = value or ""
                save_data(config_path, data)
                return web.json_response({"status": "success", "keys": list(data.get(category, {}).keys())})

            elif action == "delete" and name:
                if category in data and name in data[category]:
                    del data[category][name]
                    save_data(config_path, data)
                return web.json_response({"status": "success", "keys": list(data.get(category, {}).keys())})

            elif action == "get_all":
                result = {}
                for cat in ["styles", "characters", "outfits", "scenarios", "templates"]:
                    result[cat] = ["None"] + list(data.get(cat, {}).keys())
                return web.json_response({"status": "success", "data": result})

            elif action == "get_gallery":
                cat = req.get("gallery_category", "styles")
                entries = []
                for n, v in data.get(cat, {}).items():
                    desc = v.get("description", "") if isinstance(v, dict) else v
                    img = v.get("image", "") if isinstance(v, dict) else ""
                    entries.append({"name": n, "description": desc, "image": img})
                return web.json_response({"status": "success", "entries": entries})

        except Exception as e:
            print(f"[PromptForge] API error: {e}")
        return web.json_response({"status": "error"})

    @PromptServer.instance.routes.post("/promptforge/upload_image")
    async def upload_api(request):
        try:
            reader = await request.multipart()
            config_path = ""
            category = ""
            name = ""
            image_data = None
            
            field = await reader.next()
            while field:
                if field.name == "config_path":
                    config_path = (await field.read()).decode()
                elif field.name == "category":
                    category = (await field.read()).decode()
                elif field.name == "name":
                    name = (await field.read()).decode()
                elif field.name == "image":
                    image_data = await field.read()
                field = await reader.next()
            
            if not all([config_path, category, name, image_data]):
                return web.json_response({"status": "error", "message": "Missing fields"})
            
            images_dir = get_images_dir(config_path)
            cat_dir = os.path.join(images_dir, category)
            os.makedirs(cat_dir, exist_ok=True)
            
            safe_name = "".join(c for c in name if c.isalnum() or c in "-_").strip()
            ext = ".jpg"
            if image_data[:8] == b'\x89PNG\r\n\x1a\n':
                ext = ".png"
            elif image_data[:4] == b'RIFF':
                ext = ".webp"
            
            img_path = os.path.join(cat_dir, f"{safe_name}{ext}")
            with open(img_path, "wb") as f:
                f.write(image_data)
            
            data = load_data(config_path)
            if category in data and name in data[category]:
                if isinstance(data[category][name], dict):
                    data[category][name]["image"] = img_path
                else:
                    data[category][name] = {"description": data[category][name], "image": img_path}
                save_data(config_path, data)
            
            return web.json_response({"status": "success", "path": img_path})
        except Exception as e:
            print(f"[PromptForge] Upload error: {e}")
            return web.json_response({"status": "error", "message": str(e)})

    @PromptServer.instance.routes.get("/promptforge/image")
    async def image_api(request):
        try:
            path = request.query.get("path", "")
            if not path or not os.path.exists(path):
                return web.Response(status=404)
            return web.FileResponse(path)
        except Exception:
            return web.Response(status=500)
