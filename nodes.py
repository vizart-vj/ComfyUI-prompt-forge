import os
import sys
import json
import re
import time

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

VAR_PATTERN = re.compile(r"\[(Name|Description|Outfit)\s+(\d+)\]|\[(Style)\]|\[(Scenario)\]")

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

def resolve_template(template_text, data, slots):
    def replacer(match):
        vtype = match.group(1) or match.group(3)
        if vtype in ("Name", "Description", "Outfit"):
            idx = int(match.group(2)) - 1
            if 0 <= idx < len(slots):
                s = slots[idx]
                if vtype == "Name":
                    return s.get("name", "")
                elif vtype == "Description":
                    return s.get("description", "")
                elif vtype == "Outfit":
                    return s.get("outfit_desc", "")
        elif vtype == "Style":
            return slots[0].get("style_text", "") if slots else ""
        elif vtype == "Scenario":
            return slots[0].get("scenario_text", "") if slots else ""
        return match.group(0)
    return VAR_PATTERN.sub(replacer, template_text)

class PromptForgeNode:
    def __init__(self):
        self.size = [400, 600]

    @classmethod
    def INPUT_TYPES(cls):
        if IS_WINDOWS:
            default_path = os.path.join(os.path.expanduser("~"), "promptforge_data.json")
        else:
            default_path = os.path.join(os.path.expanduser("~"), "promptforge_data.json")
        
        data = load_data(default_path)
        
        def make_list(key):
            lst = list(data.get(key, {}).keys()) or ["None"]
            lst.insert(0, "None")
            return lst

        return {
            "required": {
                "config_path": ("STRING", {"default": default_path, "multiline": False}),
                "num_characters": ("INT", {"default": 1, "min": 1, "max": 5, "step": 1}),
                "style": (make_list("styles"), {}),
                "character_1": (make_list("characters"), {}),
                "outfit_1": (make_list("outfits"), {}),
                "character_2": (make_list("characters"), {}),
                "outfit_2": (make_list("outfits"), {}),
                "character_3": (make_list("characters"), {}),
                "outfit_3": (make_list("outfits"), {}),
                "character_4": (make_list("characters"), {}),
                "outfit_4": (make_list("outfits"), {}),
                "character_5": (make_list("characters"), {}),
                "outfit_5": (make_list("outfits"), {}),
                "scenario": (make_list("scenarios"), {}),
                "template_mode": (["Standard", "Custom"], {"default": "Standard"}),
                "custom_template": (make_list("templates"), {}),
                "new_name": ("STRING", {"default": "", "placeholder": "Name for new entry"}),
                "new_value": ("STRING", {"multiline": True, "default": "", "placeholder": "Description or prompt text"}),
                "category": (["styles", "characters", "outfits", "scenarios", "templates"], {"default": "styles"}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("final_prompt", "character_block", "history_entry")
    FUNCTION = "generate"
    CATEGORY = "PromptForge"
    DESCRIPTION = "Build prompts from styles, characters, outfits and scenarios with visual gallery"

    @classmethod
    def VALIDATE_INPUTS(cls, **kwargs):
        return True

    def generate(self, config_path, num_characters, style, character_1, outfit_1, character_2, outfit_2, character_3, outfit_3, character_4, outfit_4, character_5, outfit_5, scenario, template_mode, custom_template, new_name, new_value, category):
        data = load_data(config_path)
        
        all_chars = [
            (character_1, outfit_1),
            (character_2, outfit_2),
            (character_3, outfit_3),
            (character_4, outfit_4),
            (character_5, outfit_5)
        ]
        
        slots = []
        for i in range(min(num_characters, 5)):
            cn, on = all_chars[i]
            if cn and cn != "None":
                cd = data.get("characters", {}).get(cn, {})
                desc = cd.get("description", "") if isinstance(cd, dict) else cd
                od = data.get("outfits", {}).get(on, {})
                odesc = od.get("description", "") if isinstance(od, dict) else od
                if not on or on == "None":
                    odesc = ""
                slots.append({"name": cn, "description": desc, "outfit": on, "outfit_desc": odesc})

        sd = data.get("styles", {}).get(style, {})
        style_text = sd.get("description", "") if isinstance(sd, dict) else sd
        if not style or style == "None":
            style_text = ""
        
        scd = data.get("scenarios", {}).get(scenario, {})
        scenario_text = scd.get("description", "") if isinstance(scd, dict) else scd
        if not scenario or scenario == "None":
            scenario_text = ""

        if template_mode == "Custom" and custom_template and custom_template != "None":
            td = data.get("templates", {}).get(custom_template, {})
            tpl = td.get("text", "") if isinstance(td, dict) else td
            for s in slots:
                s["style_text"] = style_text
                s["scenario_text"] = scenario_text
            final_prompt = resolve_template(tpl, data, slots)
        else:
            parts = []
            if style_text:
                parts.append(style_text)
            for s in slots:
                cb = s["description"]
                if s["outfit_desc"]:
                    cb += ", " + s["outfit_desc"]
                parts.append(cb)
            if scenario_text:
                parts.append(scenario_text)
            final_prompt = ", ".join(parts)

        cb_parts = []
        for s in slots:
            if s["outfit_desc"]:
                cb_parts.append(f"{s['name']}: {s['description']}, wearing {s['outfit_desc']}")
            else:
                cb_parts.append(f"{s['name']}: {s['description']}")
        character_block = "; ".join(cb_parts) if cb_parts else ""

        history_entry = json.dumps({
            "prompt": final_prompt,
            "style": style,
            "characters": [s["name"] for s in slots],
            "scenario": scenario,
            "timestamp": time.time()
        }, ensure_ascii=False)

        if "history" not in data:
            data["history"] = []
        data["history"].insert(0, {
            "prompt": final_prompt,
            "style": style,
            "characters": [s["name"] for s in slots],
            "scenario": scenario,
            "timestamp": time.time()
        })
        if len(data["history"]) > 100:
            data["history"] = data["history"][:100]
        save_data(config_path, data)

        return (final_prompt, character_block, history_entry)

NODE_CLASS_MAPPINGS = {
    "PromptForgeNode": PromptForgeNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PromptForgeNode": "Prompt Forge"
}
