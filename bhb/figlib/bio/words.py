"""The names of the parts of the biology kit in other languages: folder of the language, English label, translation.

`bhb figs --lang vi` replaces each label of the kit without a sidecar (i18n.library). The first list of a language has
the terms of the glossary of the handbook (i18n/vi/glossary.yaml): keep them the same. The second list has names that
the glossary does not have yet. A label is the exact text that a drawing function gives as the key of a spot."""

WORDS: dict[str, dict[str, str]] = {"vi": {
    # from the glossary
    "Golgi apparatus": "bộ máy Golgi", "actin filament": "vi sợi", "bacterium": "vi khuẩn",
    "cell membrane": "màng sinh chất", "cell wall": "thành tế bào", "chloroplast": "lục lạp",
    "cytoplasm": "tế bào chất", "cytoskeleton": "bộ khung tế bào", "endoplasmic reticulum": "lưới nội chất",
    "flagellum": "roi", "messenger RNA": "RNA thông tin", "microtubule": "vi ống", "mitochondrion": "ti thể",
    "nucleus": "nhân", "receptor": "thụ thể", "starch": "tinh bột", "transfer RNA": "RNA vận chuyển",
    "vacuole": "không bào", "centrosome": "trung thể",
    # not in the glossary yet
    "animal cell": "tế bào động vật", "plant cell": "tế bào thực vật", "yeast cell": "tế bào nấm men",
    "actin": "actin", "basket": "rổ nhân", "bud": "chồi", "bud scar": "sẹo chồi", "cis side": "mặt cis",
    "trans side": "mặt trans", "cisterna": "túi dẹt", "crista": "mào ti thể", "dense chromatin": "dị nhiễm sắc",
    "loose chromatin": "nguyên nhiễm sắc", "endosome": "thể nội bào", "envelope": "màng kép",
    "granum": "hạt grana", "head of a lipid": "đầu lipid", "tails of a lipid": "đuôi lipid",
    "inner membrane": "màng trong", "outer membrane": "màng ngoài", "intermediate filament": "sợi trung gian",
    "ion channel": "kênh ion", "ion pump": "bơm ion", "water channel": "kênh nước",
    "transporter": "protein vận chuyển", "sugar chain": "chuỗi đường", "lamina": "tấm lamin",
    "large subunit": "tiểu phần lớn", "small subunit": "tiểu phần nhỏ", "lipid droplet": "giọt lipid",
    "lumen": "khoang trong", "matrix": "chất nền", "microvillus": "vi nhung mao", "nuclear envelope": "màng nhân",
    "nuclear pore": "lỗ nhân", "nucleolus": "hạch nhân", "pilus": "nhung mao", "plasmodesmata": "cầu sinh chất",
    "pore complex": "phức hợp lỗ nhân", "rough ER": "lưới nội chất hạt", "smooth ER": "lưới nội chất trơn",
    "space between the membranes": "xoang gian màng", "strand of cytoplasm": "dải tế bào chất",
    "stroma": "chất nền", "stroma thylakoid": "thylakoid chất nền", "vesicle": "túi vận chuyển",
    "not to scale": "không theo tỉ lệ",
    # the same word in Vietnamese
    "ATP synthase": "ATP synthase", "DNA": "DNA", "cholesterol": "cholesterol", "lysosome": "lysosome",
    "peroxisome": "peroxisome", "ribosome": "ribosome",
}}
