# Prompt Forge - ComfyUI Node

A powerful ComfyUI custom node for building AI image prompts from reusable building blocks — styles, characters, outfits, and scenarios — with a visual gallery for quick selection. Inspired by [PromptForge](https://github.com/SirZavod/PromptForge).

![screenshot](ex.png)

## Features

- **Visual Gallery** - Browse and select presets with thumbnail previews
- **Image Upload** - Attach reference images to any preset entry
- **20 Built-in Styles** - Cinematic, Anime, Cyberpunk, Fantasy Art, and more
- **20 Built-in Characters** - Knight, Sorceress, Samurai, Space Marine, etc.
- **20 Built-in Outfits** - Plate Armor, Wizard Robe, Neon Jacket, etc.
- **20 Built-in Scenarios** - Battlefield, Enchanted Forest, Neon City, etc.
- **20 Built-in Templates** - Ready-to-use prompt templates with placeholders
- **Dynamic Character Slots** - 1-5 characters with individual outfits
- **Custom Templates** - Create your own templates with `[Name]`, `[Style]`, `[Scenario]` placeholders
- **History Tracking** - Automatically saves generated prompts
- **Cross-Platform** - Works on Windows and Linux

## Installation

### Option 1: Git Clone

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/vizart-vj/comfyui_prompt_forge.git
```

### Option 2: Manual Download

1. Download the [latest release](https://github.com/vizart-vj/comfyui_prompt_forge/releases)
2. Extract to `ComfyUI/custom_nodes/comfyui_prompt_forge`
3. Restart ComfyUI

## Usage

1. Add the **Prompt Forge** node from the `PromptForge` category
2. Select your style, characters, outfits, and scenario from dropdowns
3. Use the gallery to visually browse and select presets
4. Upload your own images to customize the gallery
5. Generate prompts with the built-in templates or create your own

### Node Inputs

| Input | Type | Description |
|-------|------|-------------|
| `config_path` | STRING | Path to JSON data file (auto-created) |
| `num_characters` | INT | Number of characters (1-5) |
| `style` | DROPDOWN | Select a style preset |
| `character_1-5` | DROPDOWN | Select characters |
| `outfit_1-5` | DROPDOWN | Select outfits for each character |
| `scenario` | DROPDOWN | Select a scenario |
| `template_mode` | SWITCH | Standard or Custom template |
| `custom_template` | DROPDOWN | Select a custom template |
| `new_name` | STRING | Name for new preset |
| `new_value` | TEXTAREA | Description for new preset |
| `category` | DROPDOWN | Target category for add/delete |

### Node Outputs

| Output | Type | Description |
|--------|------|-------------|
| `final_prompt` | STRING | The generated prompt text |
| `character_block` | STRING | Formatted character descriptions |
| `history_entry` | STRING | JSON history entry |

## Gallery

The visual gallery displays all presets as thumbnails:
- **Click** a thumbnail to select that preset
- **Hover** to reveal upload and delete buttons
- Use category buttons to switch between styles, characters, outfits, scenarios, and templates
- The gallery expands to fill available space in the node

## Custom Templates

Create templates with placeholders:

```
[Name 1], [Description 1], wearing [Outfit 1], in [Scenario], [Style] style
```

Available placeholders:
- `[Name N]` - Character name (1-5)
- `[Description N]` - Character description
- `[Outfit N]` - Outfit description
- `[Style]` - Selected style
- `[Scenario]` - Selected scenario

### Example Templates

**Fantasy Hero:**
```
[Name 1], [Description 1], wearing [Outfit 1], [Style] style, [Scenario]
```

**Dual Characters:**
```
[Name 1] and [Name 2], [Description 1], [Description 2], [Style] style
```

**Epic Scene:**
```
epic [Scenario] scene, featuring [Name 1], [Description 1], wearing [Outfit 1], [Style]
```

## Data Storage

All data is stored relative to the `config_path` location:

```
<config_path_dir>/
├── promptforge_data.json    # User presets and history
├── images/                  # Reference images (bundled with node)
│   ├── styles/
│   ├── characters/
│   └── outfits/
```

### Built-in Presets

The node comes with 80+ built-in presets that cannot be deleted:
- **20 Styles** - From Cinematic to Vaporwave
- **20 Characters** - From Knight to Void Walker
- **20 Outfits** - From Plate Armor to Shadow Weave
- **20 Scenarios** - From Battlefield to Celestial Court
- **20 Templates** - Ready-to-use prompt templates

User-added presets are stored separately and can be deleted.

## JSON Data Structure

```json
{
    "styles": {
        "Cinematic": {
            "description": "cinematic shot, 8k uhd, dramatic lighting",
            "image": "/path/to/image.jpg"
        }
    },
    "characters": {
        "Knight": {
            "description": "noble knight in shining armor",
            "image": ""
        }
    },
    "outfits": {
        "Plate Armor": {
            "description": "full plate armor, polished silver",
            "image": ""
        }
    },
    "scenarios": {
        "Battlefield": {
            "description": "epic battlefield, dramatic sky",
            "image": ""
        }
    },
    "templates": {
        "My Template": {
            "text": "[Name 1], [Style], [Scenario]"
        }
    },
    "history": [
        {
            "prompt": "generated prompt text",
            "style": "Cinematic",
            "characters": ["Knight"],
            "scenario": "Battlefield",
            "timestamp": 1234567890
        }
    ]
}
```

## Requirements

- ComfyUI (latest version recommended)
- No additional Python packages required

## File Structure

```
comfyui_prompt_forge/
├── __init__.py              # Node registration
├── nodes.py                 # PromptForgeNode class
├── server_routes.py         # API endpoints
├── generate_placeholders.py # Image generation script
├── web/
│   └── preset_buttons.js    # UI controls and gallery
├── images/                  # Built-in preset images
│   ├── styles/
│   ├── characters/
│   └── outfits/
└── README.md
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/promptforge/manage` | POST | CRUD operations for presets |
| `/promptforge/upload_image` | POST | Upload image for preset |
| `/promptforge/image` | GET | Serve preset images |

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by [PromptForge](https://github.com/SirZavod/PromptForge) desktop app
- Built for [ComfyUI](https://github.com/comfyanonymous/ComfyUI)
- Thanks to the ComfyUI community

## Support

If you find this node helpful, please consider:
- Starring the repository
- Sharing it with others
- Contributing to the project

---

Made with by [vizart-vj](https://github.com/vizart-vj)
