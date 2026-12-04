def _planche(titre, premier_code, teintes):
    return titre, tuple(
        (str(code), nom, hex_value)
        for code, (nom, hex_value) in enumerate(teintes, start=premier_code)
    )


FAMILLES = {
    "jaunes": _planche("Jaunes", 101, (
        ("Citron doux", "#FAED86"), ("Citron vif", "#F6E341"),
        ("Or jaune", "#D9BC19"), ("Moutarde", "#A58C12"),
        ("Vanille", "#FFF6C4"), ("Paille", "#F5DF9B"),
        ("Soleil", "#FFE252"), ("Safran", "#E8B042"),
        ("Miel", "#C9982D"), ("Ocre", "#9C7024"),
    )),
    "oranges": _planche("Orang\u00e9s", 111, (
        ("Abricot clair", "#FFE0C4"), ("Melon", "#FFD0A0"),
        ("Abricot", "#FBB576"), ("Papaye", "#FBA260"),
        ("Mandarine", "#EB8248"), ("Orange cuivr\u00e9", "#D97139"),
        ("Citrouille", "#C9602C"), ("Terre cuite", "#B65E41"),
        ("Argile", "#AD553F"), ("Brique claire", "#91472F"),
    )),
    "rouges": _planche("Rouges", 121, (
        ("Goyave", "#F4A39C"), ("Corail", "#E98381"),
        ("Coquelicot", "#E25D54"), ("Tomate", "#D64B3D"),
        ("Vermillon", "#CC3F36"), ("Groseille", "#BD384B"),
        ("Cerise", "#AF2D44"), ("Carmin", "#9E233D"),
        ("Grenat", "#713343"), ("Bordeaux", "#5B2434"),
    )),
    "roses": _planche("Roses", 131, (
        ("Ros\u00e9e", "#FCE7ED"), ("P\u00e9tale", "#F6D4D9"),
        ("Bonbon", "#F2B9CF"), ("Rose poudr\u00e9", "#E5AABC"),
        ("Azal\u00e9e", "#E58DAF"), ("Rose vintage", "#CE8096"),
        ("Framboise", "#C05881"), ("Cyclamen", "#A7497E"),
        ("Fuchsia sourd", "#903666"), ("Baie", "#71284F"),
    )),
    "violets": _planche("Violets", 141, (
        ("Lavande claire", "#EEE7F5"), ("Lilas", "#DFD5EF"),
        ("Glycine", "#C8B6E1"), ("Iris clair", "#B599D0"),
        ("Iris", "#A48BC4"), ("Am\u00e9thyste", "#8F69B4"),
        ("M\u00fbre", "#765495"), ("Violette", "#684385"),
        ("Prune", "#4B315D"), ("Aubergine", "#392844"),
    )),
    "bleus": _planche("Bleus", 151, (
        ("Glacier", "#E1EFF7"), ("Brume", "#C9DBE8"),
        ("Ciel", "#AACDE7"), ("Azur", "#82B7DE"),
        ("Fleuve", "#6A9DC0"), ("Rivage", "#467FAF"),
        ("Atlas", "#23559D"), ("Outremer", "#244884"),
        ("Marine", "#203B65"), ("Minuit", "#172F4F"),
    )),
    "turquoises": _planche("Turquoises", 161, (
        ("\u00c9cume", "#E0F5F1"), ("Aigue-marine", "#BAE6DD"),
        ("Lagune claire", "#96D8CC"), ("Lagune", "#70C5B9"),
        ("Turquoise", "#50B4AC"), ("Archipel", "#369C9B"),
        ("Canard", "#278485"), ("Paon", "#226C73"),
        ("Profondeur", "#21565D"), ("Abysses", "#173D47"),
    )),
    "verts": _planche("Verts", 171, (
        ("Menthe claire", "#E1EEDC"), ("Sauge", "#C6D6BF"),
        ("Tilleul", "#BAD19A"), ("Pousse", "#90AB58"),
        ("Verger", "#739B50"), ("Foug\u00e8re", "#598759"),
        ("Laurier", "#377A61"), ("C\u00e8dre", "#306650"),
        ("Sous-bois", "#24483A"), ("\u00c9pinette", "#1E3A2D"),
    )),
    "bruns": _planche("Bruns", 181, (
        ("Noisette claire", "#F1D9C4"), ("Sable chaud", "#DFC0A4"),
        ("Biscuit", "#CFA889"), ("Caramel doux", "#BB8E6B"),
        ("Noisette", "#A87855"), ("Cannelle", "#976744"),
        ("Ch\u00e2taigne", "#815539"), ("Cacao", "#694735"),
        ("Noyer", "#573B2B"), ("Caf\u00e9 noir", "#3C2B24"),
    )),
    "neutres": _planche("Neutres", 191, (
        ("Craie", "#F5F4F0"), ("Lin", "#EEE9DF"),
        ("Brouillard", "#D9DFE0"), ("Galets", "#C5B9A7"),
        ("Argent mat", "#AFB7B9"), ("Gris perle", "#929EA4"),
        ("Ardoise", "#67747C"), ("Graphite", "#505B61"),
        ("Anthracite", "#3A4247"), ("Charbon", "#282B2E"),
    )),
    "pastels": _planche("Pastels", 201, (
        ("Lait d'amande", "#FFF0D8"), ("Sorbet", "#F9D9CD"),
        ("Pivoine", "#F7C6E0"), ("Nuage mauve", "#DECFEC"),
        ("Lueur bor\u00e9ale", "#CFD9F7"), ("Air marin", "#CBE7F4"),
        ("Verre d'eau", "#C5EBE6"), ("Jade tendre", "#D3E8CD"),
        ("Anis doux", "#EBEFC3"), ("Limonade", "#FFF3A6"),
    )),
    "solaires": _planche("Solaires", 211, (
        ("Matin d'\u00e9t\u00e9", "#FFF594"), ("Zeste", "#FAE567"),
        ("Ma\u00efs", "#FAD354"), ("Tournesol", "#F4C637"),
        ("Nectar", "#EAB53D"), ("Ambre clair", "#E6A54F"),
        ("Mirabelle", "#DA9436"), ("Sirop", "#C98426"),
        ("R\u00e9sine", "#B9741F"), ("Bronze doux", "#9F621E"),
    )),
    "terres": _planche("Terres", 221, (
        ("Dune", "#E9D0AD"), ("Gr\u00e8s", "#DAB895"),
        ("Terrasse", "#CDA181"), ("Argile rose", "#BC896C"),
        ("Poterie", "#AD735A"), ("Cuivre patin\u00e9", "#9C644D"),
        ("Brique ancienne", "#8E5346"), ("Acajou", "#79453D"),
        ("Bois br\u00fbl\u00e9", "#633831"), ("Terre sombre", "#4E302C"),
    )),
    "fruits": _planche("Fruits", 231, (
        ("Litchi", "#FBC9BE"), ("P\u00eache rose", "#F4AFAB"),
        ("Fraise douce", "#E89595"), ("Grenadine", "#DE7584"),
        ("Pitaya", "#CE5E80"), ("Cassis clair", "#B84C75"),
        ("Jus de raisin", "#9F4168"), ("M\u00fbre sauvage", "#843653"),
        ("Sureau", "#692E4A"), ("Prune noire", "#51243E"),
    )),
    "outremer": _planche("Bleus profonds", 241, (
        ("Matin d'hiver", "#C5D5F3"), ("Horizons", "#AABDE7"),
        ("Cap", "#90A8DE"), ("Cobalt doux", "#768FCA"),
        ("Vague", "#5F76B3"), ("D\u00e9troit", "#4F60A2"),
        ("Saphir mat", "#40518B"), ("Grand large", "#344374"),
        ("Nuit marine", "#2B345C"), ("Nuit polaire", "#202749"),
    )),
    "botaniques": _planche("Botaniques", 251, (
        ("Feuille de th\u00e9", "#DFE7BC"), ("Jardin sec", "#CCD69E"),
        ("Pistache mate", "#BBC683"), ("Herbes folles", "#A9B36B"),
        ("Jeune olive", "#95A05D"), ("Feuille d'olivier", "#828D50"),
        ("Mousse s\u00e8che", "#707B45"), ("Lichen profond", "#60663D"),
        ("For\u00eat d'automne", "#515438"), ("Ombre v\u00e9g\u00e9tale", "#424633"),
    )),
    "blancs": _planche("Blancs nuanc\u00e9s", 261, (
        ("Papier blanc", "#FAFAF8"), ("Blanc vapeur", "#F3F7FA"),
        ("Blanc menthe", "#EEF7F2"), ("Blanc nacr\u00e9", "#F4F1F7"),
        ("Blanc sable", "#FBF7EB"), ("Blanc coquille", "#F7F1E6"),
        ("Ivoire mat", "#F0E8D5"), ("Coton brut", "#EBE1CD"),
        ("Calcaire", "#E5DCC7"), ("Toile brute", "#DCD1BC"),
    )),
    "gris-froids": _planche("Gris froids", 271, (
        ("Gris froid 01", "#E8ECF0"), ("Gris froid 02", "#D9DEE5"),
        ("Gris froid 03", "#C8CED8"), ("Gris froid 04", "#B7BECA"),
        ("Gris froid 05", "#A3ABBA"), ("Gris froid 06", "#9099A8"),
        ("Gris froid 07", "#798392"), ("Gris froid 08", "#646F7C"),
        ("Gris froid 09", "#505A68"), ("Gris froid 10", "#3C4652"),
    )),
    "gris-chauds": _planche("Gris chauds", 281, (
        ("Gris chaud 01", "#EBE8E3"), ("Gris chaud 02", "#DDD9D3"),
        ("Gris chaud 03", "#CECAC3"), ("Gris chaud 04", "#BEB9B1"),
        ("Gris chaud 05", "#ACA79F"), ("Gris chaud 06", "#99938C"),
        ("Gris chaud 07", "#857F78"), ("Gris chaud 08", "#726B64"),
        ("Gris chaud 09", "#5B554F"), ("Gris chaud 10", "#48423D"),
    )),
    "noirs": _planche("Noirs nuanc\u00e9s", 291, (
        ("Noir min\u00e9ral", "#373738"), ("Noir mauve", "#333039"),
        ("Noir brun", "#332C27"), ("Noir olive", "#2B2E25"),
        ("Noir bleut\u00e9", "#272D39"), ("Noir bordeaux", "#2D2328"),
        ("Noir ardoise", "#22292C"), ("Noir sapin", "#1B2521"),
        ("Noir encre", "#15191D"), ("Noir profond", "#101112"),
    )),
}


def rechercher_teintes(recherche):
    mots = recherche.casefold().translate(str.maketrans("-\u2010\u2011\u2013", "    ")).split()
    if not mots:
        return []
    code_recherche = mots[-1] if len(mots) == 1 or mots[:-1] == ["seake"] else ""
    if code_recherche.isdecimal():
        return [teinte for _, teintes in FAMILLES.values() for teinte in teintes
                if teinte[0] == code_recherche]
    return [
        (code, nom, hex_value)
        for famille, teintes in FAMILLES.values()
        for code, nom, hex_value in teintes
        if all(mot in f"seake {code} {nom} {hex_value} {famille}".casefold() for mot in mots)
    ]
