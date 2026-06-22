import { app } from "../../../scripts/app.js";
import { api } from "../../../scripts/api.js";

function getWidget(node, name) {
    return node.widgets?.find(w => w.name === name);
}

function getParams(node) {
    const params = {};
    if (!node.widgets) return params;
    for (const w of node.widgets) {
        if (w.name) params[w.name] = w.value;
    }
    return params;
}

function toast(msg, color = "#333") {
    const el = document.createElement("div");
    el.textContent = msg;
    Object.assign(el.style, {
        position: "fixed", bottom: "30px", right: "30px",
        background: color, color: "#fff",
        padding: "8px 16px", borderRadius: "8px",
        fontSize: "13px", zIndex: "9999",
        boxShadow: "0 2px 8px rgba(0,0,0,.4)",
        transition: "opacity .5s",
    });
    document.body.appendChild(el);
    setTimeout(() => { el.style.opacity = "0"; setTimeout(() => el.remove(), 600); }, 3000);
}

function styledBtn(label, title, color) {
    const btn = document.createElement("button");
    btn.textContent = label;
    btn.title = title;
    Object.assign(btn.style, {
        padding: "3px 8px", borderRadius: "4px", border: "none",
        background: color || "#3a7bd5", color: "#fff",
        cursor: "pointer", fontSize: "11px", fontWeight: "bold",
        lineHeight: "1.3", whiteSpace: "nowrap", transition: "background 0.2s",
        flex: "0 0 auto"
    });
    btn.onmouseover = () => btn.style.background = shadeColor(color || "#3a7bd5", -20);
    btn.onmouseout = () => btn.style.background = color || "#3a7bd5";
    return btn;
}

function shadeColor(color, percent) {
    let R = parseInt(color.substring(1,3),16);
    let G = parseInt(color.substring(3,5),16);
    let B = parseInt(color.substring(5,7),16);
    R = Math.min(255, R);
    G = Math.min(255, G);
    B = Math.min(255, B);
    return "#" + ((R * (100 + percent) / 100) | 0).toString(16).padStart(2, '0') +
           ((G * (100 + percent) / 100) | 0).toString(16).padStart(2, '0') +
           ((B * (100 + percent) / 100) | 0).toString(16).padStart(2, '0');
}

function createGalleryItem(entry, onSelect, onUpload, onDelete) {
    const item = document.createElement("div");
    Object.assign(item.style, {
        width: "90px", minWidth: "90px", maxWidth: "90px", height: "90px",
        flex: "0 0 90px", cursor: "pointer",
        borderRadius: "6px", overflow: "hidden", border: "2px solid #333",
        transition: "border-color 0.2s, transform 0.1s", background: "#1a1a2e"
    });
    item.onmouseover = () => { item.style.borderColor = "#5a6cff"; item.style.transform = "scale(1.02)"; };
    item.onmouseout = () => { item.style.borderColor = "#333"; item.style.transform = "scale(1)"; };

    const imgContainer = document.createElement("div");
    Object.assign(imgContainer.style, {
        width: "100%", height: "70px", background: "#2a2a3e",
        display: "flex", alignItems: "center", justifyContent: "center",
        position: "relative", overflow: "hidden"
    });

    const img = document.createElement("img");
    Object.assign(img.style, { width: "100%", height: "100%", objectFit: "cover" });
    const placeholder = document.createElement("div");
    placeholder.textContent = "+";
    Object.assign(placeholder.style, { color: "#555", fontSize: "24px", fontWeight: "bold" });

    if (entry.image && entry.image !== "") {
        img.src = `/promptforge/image?path=${encodeURIComponent(entry.image.replace(/\\/g, "/"))}`;
        img.onerror = () => { img.remove(); imgContainer.appendChild(placeholder); };
        imgContainer.appendChild(img);
    } else {
        imgContainer.appendChild(placeholder);
    }

    const uploadBtn = document.createElement("div");
    uploadBtn.textContent = "+";
    Object.assign(uploadBtn.style, {
        position: "absolute", bottom: "2px", right: "2px",
        width: "18px", height: "18px", background: "rgba(0,0,0,0.7)",
        color: "#fff", borderRadius: "3px", display: "flex",
        alignItems: "center", justifyContent: "center", fontSize: "10px",
        cursor: "pointer", opacity: "0", transition: "opacity 0.2s"
    });
    uploadBtn.onmouseover = (e) => { e.stopPropagation(); uploadBtn.style.opacity = "1"; };
    imgContainer.onmouseenter = () => uploadBtn.style.opacity = "1";
    imgContainer.onmouseleave = () => uploadBtn.style.opacity = "0";
    uploadBtn.onclick = (e) => { e.stopPropagation(); onUpload(entry.name); };
    imgContainer.appendChild(uploadBtn);

    const deleteBtn = document.createElement("div");
    deleteBtn.textContent = "x";
    Object.assign(deleteBtn.style, {
        position: "absolute", top: "2px", right: "2px",
        width: "16px", height: "16px", background: "rgba(180,0,0,0.8)",
        color: "#fff", borderRadius: "50%", display: "flex",
        alignItems: "center", justifyContent: "center", fontSize: "12px",
        fontWeight: "bold", cursor: "pointer", opacity: "0",
        transition: "opacity 0.2s", lineHeight: "1"
    });
    deleteBtn.onmouseover = (e) => { e.stopPropagation(); deleteBtn.style.opacity = "1"; };
    imgContainer.onmouseenter = () => deleteBtn.style.opacity = "1";
    imgContainer.onmouseleave = () => deleteBtn.style.opacity = "0";
    deleteBtn.onclick = (e) => { e.stopPropagation(); onDelete(entry.name); };
    imgContainer.appendChild(deleteBtn);

    const nameEl = document.createElement("div");
    nameEl.textContent = entry.name;
    Object.assign(nameEl.style, {
        padding: "3px 4px", fontSize: "9px", color: "#aaa",
        textAlign: "center", whiteSpace: "nowrap", overflow: "hidden",
        textOverflow: "ellipsis", borderTop: "1px solid #333"
    });

    item.appendChild(imgContainer);
    item.appendChild(nameEl);
    item.onclick = () => onSelect(entry);
    return item;
}

app.registerExtension({
    name: "ComfyUI.PromptForge.UI",
    
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name !== "PromptForgeNode") return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            if (onNodeCreated) onNodeCreated.apply(this, arguments);
            const node = this;

            let currentCategory = "styles";

            const setWidgetHidden = (widgetName, shouldHide) => {
                const widget = getWidget(node, widgetName);
                if (!widget) return;
                widget.hidden = shouldHide;
                if (widget.element) widget.element.style.display = shouldHide ? "none" : "";
                if (widget.row) widget.row.style.display = shouldHide ? "none" : "";
                if (widget.container) widget.container.style.display = shouldHide ? "none" : "";
                if (widget.inputEl) widget.inputEl.style.display = shouldHide ? "none" : "";
                let el = widget.element || widget.inputEl;
                if (el) {
                    for (let i = 0; i < 10 && el; i++) {
                        if (el.classList && (el.classList.contains("comfy-row") || el.classList.contains("widget") || el.classList.contains("comfy-widget"))) {
                            el.style.display = shouldHide ? "none" : "";
                            break;
                        }
                        el = el.parentElement;
                    }
                }
            };

            const updateCharVisibility = () => {
                let numChars = getWidget(node, "num_characters")?.value;
                if (numChars === undefined || numChars === null || isNaN(numChars)) {
                    numChars = 1;
                    const w = getWidget(node, "num_characters");
                    if (w) w.value = 1;
                }
                numChars = Math.max(1, Math.min(5, parseInt(numChars) || 1));
                for (let i = 1; i <= 5; i++) {
                    setWidgetHidden(`character_${i}`, i > numChars);
                    setWidgetHidden(`outfit_${i}`, i > numChars);
                }
                node.setDirtyCanvas(true, true);
            };

            const numCharsWidget = getWidget(node, "num_characters");
            if (numCharsWidget) {
                if (numCharsWidget.value === undefined || numCharsWidget.value === null || isNaN(numCharsWidget.value)) {
                    numCharsWidget.value = 1;
                }
                const origCallback = numCharsWidget.callback;
                numCharsWidget.callback = function(value) {
                    if (origCallback) origCallback.call(this, value);
                    updateCharVisibility();
                };
            }
            setTimeout(updateCharVisibility, 500);

            const handleCategoryAction = async (category, action, name, value) => {
                const params = getParams(node);
                if (action === "add" && (!name || !name.trim())) {
                    toast("Fill 'new_name' first.", "#f57c00");
                    return;
                }
                try {
                    const resp = await api.fetchApi("/promptforge/manage", {
                        method: "POST",
                        body: JSON.stringify({ action, config_path: params.config_path, category, name: name.trim(), value })
                    });
                    const result = await resp.json();
                    if (result.status === "success") {
                        const wName = category === "characters" ? "character_1" : 
                            category === "outfits" ? "outfit_1" : 
                            category === "styles" ? "style" : 
                            category === "scenarios" ? "scenario" : "custom_template";
                        const targetWidget = getWidget(node, wName);
                        if (targetWidget) {
                            targetWidget.options.values = ["None", ...result.keys];
                            if (action === "add") targetWidget.value = name.trim();
                            else targetWidget.value = "None";
                            node.setDirtyCanvas(true, true);
                        }
                        node._refreshGallery();
                        toast(action === "add" ? `Added: ${name}` : `Deleted: ${name}`, action === "add" ? "#2e7d32" : "#c62828");
                    }
                } catch (e) {
                    toast(`${e.message || e}`, "#b71c1c");
                }
            };

            const buildUI = () => {
                const container = document.createElement("div");
                Object.assign(container.style, {
                    width: "100%", boxSizing: "border-box", padding: "4px", overflow: "hidden",
                    display: "flex", flexDirection: "column", height: "100%"
                });

                const btnRow = document.createElement("div");
                Object.assign(btnRow.style, {
                    display: "flex", flexWrap: "wrap", gap: "3px", padding: "2px",
                    justifyContent: "center", marginBottom: "4px", alignItems: "center",
                    flex: "0 0 auto"
                });

                const addBtn = (label, color, fn) => {
                    const btn = styledBtn(label, label, color);
                    btn.onclick = async () => { btn.disabled = true; try { await fn(); } finally { btn.disabled = false; } };
                    btnRow.appendChild(btn);
                };
                const addSep = () => {
                    const sep = document.createElement("div");
                    Object.assign(sep.style, { width: "1px", height: "20px", background: "#444", margin: "0 3px", flex: "0 0 auto" });
                    btnRow.appendChild(sep);
                };

                addBtn("Style+", "#3a7bd5", () => handleCategoryAction("styles", "add", getWidget(node, "new_name")?.value, getWidget(node, "new_value")?.value));
                addBtn("Style-", "#c62828", () => handleCategoryAction("styles", "delete", getWidget(node, "style")?.value, ""));
                addSep();
                addBtn("Char+", "#2e7d32", () => handleCategoryAction("characters", "add", getWidget(node, "new_name")?.value, getWidget(node, "new_value")?.value));
                addBtn("Char-", "#c62828", () => handleCategoryAction("characters", "delete", getWidget(node, "character_1")?.value, ""));
                addSep();
                addBtn("Outfit+", "#9c27b0", () => handleCategoryAction("outfits", "add", getWidget(node, "new_name")?.value, getWidget(node, "new_value")?.value));
                addBtn("Outfit-", "#c62828", () => handleCategoryAction("outfits", "delete", getWidget(node, "outfit_1")?.value, ""));
                addSep();
                addBtn("Scene+", "#ff9800", () => handleCategoryAction("scenarios", "add", getWidget(node, "new_name")?.value, getWidget(node, "new_value")?.value));
                addBtn("Scene-", "#c62828", () => handleCategoryAction("scenarios", "delete", getWidget(node, "scenario")?.value, ""));
                addSep();
                addBtn("Tmpl+", "#00bcd4", () => handleCategoryAction("templates", "add", getWidget(node, "new_name")?.value, getWidget(node, "new_value")?.value));
                addBtn("Tmpl-", "#c62828", () => handleCategoryAction("templates", "delete", getWidget(node, "custom_template")?.value, ""));

                container.appendChild(btnRow);

                const catRow = document.createElement("div");
                Object.assign(catRow.style, {
                    display: "flex", flexWrap: "wrap", gap: "2px", padding: "2px",
                    justifyContent: "center", marginBottom: "4px", alignItems: "center",
                    flex: "0 0 auto"
                });

                const catBtns = [];
                const catColors = { active: "#5a6cff", inactive: "#444" };
                ["styles", "characters", "outfits", "scenarios", "templates"].forEach(cat => {
                    const isActive = cat === currentCategory;
                    const btn = document.createElement("button");
                    btn.textContent = cat.charAt(0).toUpperCase() + cat.slice(1);
                    btn.title = `Show ${cat}`;
                    Object.assign(btn.style, {
                        padding: "2px 6px", borderRadius: "4px", border: "none",
                        background: isActive ? catColors.active : catColors.inactive,
                        color: "#fff", cursor: "pointer", fontSize: "10px",
                        fontWeight: "bold", flex: "0 0 auto", transition: "background 0.2s"
                    });
                    btn._cat = cat;
                    btn.onclick = () => {
                        currentCategory = cat;
                        catBtns.forEach(b => { b.style.background = catColors.inactive; });
                        btn.style.background = catColors.active;
                        node._refreshGallery();
                    };
                    catBtns.push(btn);
                    catRow.appendChild(btn);
                });

                const refreshBtn = styledBtn("R", "Refresh", "#607d8b");
                refreshBtn.style.fontSize = "12px";
                refreshBtn.style.padding = "2px 6px";
                refreshBtn.onclick = () => node._refreshGallery();
                catRow.appendChild(refreshBtn);
                container.appendChild(catRow);

                const toggleRow = document.createElement("div");
                Object.assign(toggleRow.style, {
                    display: "flex", gap: "4px", padding: "2px",
                    justifyContent: "center", marginBottom: "4px", alignItems: "center",
                    flex: "0 0 auto"
                });

                const toggleBtn = styledBtn("Gallery On", "Toggle Gallery", "#5a6cff");
                toggleBtn.style.fontSize = "10px";
                toggleBtn.style.padding = "2px 8px";
                let galleryVisible = true;
                toggleBtn.onclick = () => {
                    galleryVisible = !galleryVisible;
                    gallery.style.display = galleryVisible ? "flex" : "none";
                    toggleBtn.textContent = galleryVisible ? "Gallery On" : "Gallery Off";
                    toggleBtn.style.background = galleryVisible ? "#5a6cff" : "#444";
                    if (galleryVisible) node._refreshGallery();
                    node.setDirtyCanvas(true, true);
                };
                toggleRow.appendChild(toggleBtn);
                container.appendChild(toggleRow);

                const gallery = document.createElement("div");
                Object.assign(gallery.style, {
                    display: "flex", flexWrap: "wrap", gap: "6px", padding: "4px",
                    alignContent: "flex-start",
                    minHeight: "60px", flex: "1 1 auto", overflowY: "auto",
                    overflowX: "hidden", background: "#111", borderRadius: "4px",
                    width: "100%", boxSizing: "border-box"
                });

                container.appendChild(gallery);
                node._galleryEl = gallery;

                node._refreshGallery = async () => {
                    const params = getParams(node);
                    if (!gallery) return;
                    try {
                        const resp = await api.fetchApi("/promptforge/manage", {
                            method: "POST",
                            body: JSON.stringify({
                                action: "get_gallery",
                                config_path: params.config_path,
                                gallery_category: currentCategory
                            })
                        });
                        const result = await resp.json();
                        if (result.status === "success") {
                            gallery.innerHTML = "";
                            if (result.entries.length === 0) {
                                gallery.innerHTML = '<div style="color:#555;padding:10px;text-align:center;font-size:11px;">No entries</div>';
                                return;
                            }
                            for (const entry of result.entries) {
                                const item = createGalleryItem(
                                    entry,
                                    (sel) => {
                                        const wName = currentCategory === "characters" ? "character_1" :
                                            currentCategory === "outfits" ? "outfit_1" :
                                            currentCategory === "styles" ? "style" :
                                            currentCategory === "scenarios" ? "scenario" : "custom_template";
                                        const w = getWidget(node, wName);
                                        if (w) { w.value = sel.name; node.setDirtyCanvas(true, true); toast(`Selected: ${sel.name}`, "#2e7d32"); }
                                    },
                                    async (name) => {
                                        const input = document.createElement("input");
                                        input.type = "file";
                                        input.accept = "image/*";
                                        input.onchange = async (e) => {
                                            const file = e.target.files[0];
                                            if (!file) return;
                                            const fd = new FormData();
                                            fd.append("config_path", params.config_path);
                                            fd.append("category", currentCategory);
                                            fd.append("name", name);
                                            fd.append("image", file);
                                            try {
                                                const r = await api.fetchApi("/promptforge/upload_image", { method: "POST", body: fd });
                                                const res = await r.json();
                                                if (res.status === "success") { node._refreshGallery(); toast("Image uploaded!", "#2e7d32"); }
                                            } catch (err) { toast("Upload error", "#c62828"); }
                                        };
                                        input.click();
                                    },
                                    async (name) => {
                                        if (confirm(`Delete "${name}"?`)) {
                                            await handleCategoryAction(currentCategory, "delete", name, "");
                                        }
                                    }
                                );
                                gallery.appendChild(item);
                            }
                        }
                    } catch (e) {
                        console.error("Gallery error:", e);
                    }
                };

                node.addDOMWidget("promptforge_controls", "div", container, {
                    serialize: false, hideOnZoom: false,
                });
            };

            buildUI();
            node.setSize([node.size[0], node.size[1] * 1.5]);
            
            const enforceTextareaSize = () => {
                const w = getWidget(node, "new_value");
                if (!w) return;
                if (w.inputEl) {
                    w.inputEl.style.setProperty("height", "159px", "important");
                    w.inputEl.style.setProperty("min-height", "159px", "important");
                    w.inputEl.style.setProperty("max-height", "159px", "important");
                    w.inputEl.style.setProperty("resize", "none", "important");
                    w.inputEl.style.setProperty("overflow", "auto", "important");
                }
                if (w.element) {
                    w.element.style.setProperty("height", "159px", "important");
                    w.element.style.setProperty("min-height", "159px", "important");
                    w.element.style.setProperty("max-height", "159px", "important");
                    w.element.style.setProperty("flex", "none", "important");
                }
                if (w.row) {
                    w.row.style.setProperty("height", "170px", "important");
                    w.row.style.setProperty("min-height", "170px", "important");
                    w.row.style.setProperty("max-height", "170px", "important");
                    w.row.style.setProperty("flex", "none", "important");
                    w.row.style.setProperty("overflow", "hidden", "important");
                }
            };
            
            const w = getWidget(node, "new_value");
            if (w) {
                w.computeSize = () => [node.size[0], 170];
                w.size = [node.size[0], 170];
            }
            
            const origUpdate = node.updateWidgetsArea;
            node.updateWidgetsArea = function(nodeWidth) {
                if (origUpdate) origUpdate.call(this, nodeWidth);
                const tw = getWidget(this, "new_value");
                if (tw) {
                    tw.computeSize = () => [this.size[0], 170];
                    tw.size = [this.size[0], 170];
                }
                enforceTextareaSize();
            };
            
            const recalcNodeSize = () => {
                let numChars = getWidget(node, "num_characters")?.value || 1;
                numChars = Math.max(1, Math.min(5, parseInt(numChars) || 1));
                const baseHeight = 450;
                const charRowHeight = 26;
                const extraChars = Math.max(0, numChars - 1);
                const targetH = baseHeight + extraChars * charRowHeight * 2;
                if (node.size[1] < targetH) {
                    node.setSize([node.size[0], targetH]);
                }
            };
            
            setTimeout(() => {
                enforceTextareaSize();
                recalcNodeSize();
                node._refreshGallery();
            }, 500);
            setTimeout(enforceTextareaSize, 1500);
            
            const origNumCharsCb = getWidget(node, "num_characters")?.callback;
            const numW = getWidget(node, "num_characters");
            if (numW) {
                numW.callback = function(v) {
                    if (origNumCharsCb) origNumCharsCb.call(this, v);
                    updateCharVisibility();
                    setTimeout(recalcNodeSize, 50);
                };
            }
        };
    }
});
