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
