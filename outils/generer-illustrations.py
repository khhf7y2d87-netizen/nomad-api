#!/usr/bin/env python3
"""Dessine les illustrations de la documentation (dossier images/).

Chaque schéma sort en deux fichiers, -clair.svg et -sombre.svg, pour suivre le thème de GitHub.
Lancer depuis la racine du dépôt :  python3 outils/generer-illustrations.py
"""
from pathlib import Path

SORTIE = Path(__file__).resolve().parent.parent / "images"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

MARINE = "#272847"
VERT = "#3fad77"

THEMES = {
    "clair": dict(
        carte="#ffffff", fond="#f3f5fb", trait="#d3d8e8", texte="#272847", discret="#5d627c",
        accent="#3fad77", doux="#e2f4ea", sur_doux="#1c7048", fort="#272847", sur_fort="#ffffff",
        fort_discret="#c5c8e3", alerte="#fff4dc", sur_alerte="#7a4f00", trait_alerte="#edcf82",
        refus="#fdeceb", sur_refus="#a23b33", pastille="#eceff8",
    ),
    "sombre": dict(
        carte="#1c1e38", fond="#25284a", trait="#3f4476", texte="#f1f2fa", discret="#aab0cf",
        accent="#4cc38a", doux="#1b3a2e", sur_doux="#86e3b5", fort="#343869", sur_fort="#ffffff",
        fort_discret="#c5c8e3", alerte="#3d3113", sur_alerte="#f3cf7a", trait_alerte="#6b5620",
        refus="#3b1f22", sur_refus="#f1a39c", pastille="#2c3058",
    ),
}


def ech(texte):
    return texte.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rect(x, y, l, h, r=14, fond="none", trait=None, ep=1.5, plus=""):
    bord = f' stroke="{trait}" stroke-width="{ep}"' if trait else ""
    return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}" fill="{fond}"{bord}{plus}/>'


def texte(x, y, contenu, taille=16, couleur="#000", gras=400, ancre="start", police=SANS, plus=""):
    return (f'<text x="{x}" y="{y}" font-family="{police}" font-size="{taille}" font-weight="{gras}" '
            f'fill="{couleur}" text-anchor="{ancre}"{plus}>{ech(contenu)}</text>')


def largeur(contenu, taille, mono=False):
    return len(contenu) * taille * (0.61 if mono else 0.54)


def pastille(x, y, contenu, fond, couleur, taille=13, mono=False, gras=600, h=26, centre=False):
    """Étiquette arrondie. Renvoie (svg, largeur)."""
    l = largeur(contenu, taille, mono) + 24
    if centre:
        x = x - l / 2
    svg = rect(x, y, l, h, h / 2, fond) + texte(x + l / 2, y + h / 2 + taille * 0.36, contenu, taille, couleur, gras,
                                              "middle", MONO if mono else SANS)
    return svg, l


def pastille_double(x, y, l, h, morceaux, taille, fond, trait=None, plus_fond=""):
    """Étiquette dont le texte mêle plusieurs styles : [(texte, couleur, graisse, police)], centré d'un bloc."""
    spans = "".join(
        f'<tspan{" dx=" + chr(34) + "9" + chr(34) if i else ""} fill="{couleur}" font-weight="{gras}" font-family="{police}">{ech(m)}</tspan>'
        for i, (m, couleur, gras, police) in enumerate(morceaux))
    return (rect(x, y, l, h, h / 2, fond, trait, 1, plus_fond) +
            f'<text x="{x + l / 2}" y="{y + h / 2 + taille * 0.36}" font-size="{taille}" text-anchor="middle">{spans}</text>')


def fleche(x1, y1, x2, y2, couleur, ep=2, tirets=False):
    style = ' stroke-dasharray="5 6"' if tirets else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{couleur}" stroke-width="{ep}" '
            f'stroke-linecap="round"{style} marker-end="url(#pointe)"/>')


def definitions(couleur):
    return (f'<defs><marker id="pointe" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M1 1 L9 5 L1 9" fill="none" stroke="{couleur}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')


def document(l, h, titre, corps, couleur_fleche="#888"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {l} {h}" width="{l}" height="{h}" role="img" '
            f'aria-label="{ech(titre)}"><title>{ech(titre)}</title>{definitions(couleur_fleche)}{corps}</svg>\n')


# ---------------------------------------------------------------- pictogrammes (cadre de 40 × 40)

def picto(nom, x, y, couleur, ep=2.2):
    t = f'fill="none" stroke="{couleur}" stroke-width="{ep}" stroke-linecap="round" stroke-linejoin="round"'
    formes = {
        "navigateur": f'<rect x="4" y="7" width="32" height="26" rx="5" {t}/><path d="M4 15 H36" {t}/>'
                      f'<circle cx="9.5" cy="11" r="1.3" fill="{couleur}"/><circle cx="14" cy="11" r="1.3" fill="{couleur}"/>',
        "terminal": f'<rect x="4" y="7" width="32" height="26" rx="5" {t}/><path d="M11 16 L16 20 L11 24 M19 25 H27" {t}/>',
        "bulle": f'<path d="M8 8 H32 a4 4 0 0 1 4 4 V24 a4 4 0 0 1 -4 4 H19 L12 34 V28 H8 a4 4 0 0 1 -4 -4 V12 a4 4 0 0 1 4 -4 Z" {t}/>'
                 f'<path d="M12 15 H28 M12 21 H22" {t}/>',
        "maison": f'<path d="M5 19 L20 6 L35 19 M9 16 V33 H31 V16 M17 33 V24 H23 V33" {t}/>',
        "personne": f'<circle cx="20" cy="13" r="6.5" {t}/><path d="M7 34 a13 13 0 0 1 26 0" {t}/>',
        "demande": f'<rect x="8" y="5" width="24" height="30" rx="4" {t}/><path d="M14 14 H26 M14 20 H26 M14 26 H21" {t}/>',
        "cle": f'<circle cx="13" cy="20" r="7" {t}/><path d="M20 20 H36 M30 20 V26 M35 20 V24" {t}/>',
        "globe": f'<circle cx="20" cy="20" r="14" {t}/><path d="M6 20 H34 M20 6 c-7 8 -7 20 0 28 M20 6 c7 8 7 20 0 28" {t}/>',
        "fichiers": f'<path d="M11 5 H23 L31 13 V31 a4 4 0 0 1 -4 4 H11 a4 4 0 0 1 -4 -4 V9 a4 4 0 0 1 4 -4 Z M23 5 V13 H31" {t}/>'
                    f'<path d="M13 22 H25 M13 28 H21" {t}/>',
        "main": f'<path d="M14 20 V9 a3 3 0 0 1 6 0 V18 M20 17 V7 a3 3 0 0 1 6 0 V18 M26 18 V11 a3 3 0 0 1 6 0 V24 '
                f'c0 7 -4 11 -10 11 c-5 0 -8 -2 -11 -7 L7 21 a3 3 0 0 1 5 -3 L14 20" {t}/>',
        "cadenas": f'<rect x="8" y="17" width="24" height="18" rx="4" {t}/><path d="M13 17 V12 a7 7 0 0 1 14 0 V17" {t}/>',
    }
    return f'<g transform="translate({x} {y})">{formes[nom]}</g>'


def coche(x, y, couleur, fond):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{fond}"/><path d="M{x - 5} {y} l3.5 3.8 l6.5 -7.2" fill="none" '
            f'stroke="{couleur}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def croix(x, y, couleur, fond):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{fond}"/><path d="M{x - 4.5} {y - 4.5} l9 9 M{x + 4.5} {y - 4.5} l-9 9" '
            f'fill="none" stroke="{couleur}" stroke-width="2.4" stroke-linecap="round"/>')


# ---------------------------------------------------------------- bannière (une seule version, bleu marine)

LOGO_N = ("M56.66,81l50.79,59.46a14.17,14.17,0,0,0,25-9.2V42.39a14.17,14.17,0,0,0-28.34,0V92.65L53.32,33.26"
          "a14.17,14.17,0,0,0-25,9.13V93.18a14.17,14.17,0,0,0,28.34,0Z")
LOGO_MOT = [
    "M233.82,82a16,16,0,1,0,16,16A16,16,0,0,0,233.82,82Zm0,24a8,8,0,1,1,8-8A8,8,0,0,1,233.82,106Z",
    "M201.34,95.48,182.81,70.79h-8v38.26a4.44,4.44,0,0,0,4.59,4.2h4V87.5l19.15,25.75h7.4V70.79h-8.59Z",
    "M369.2,70.79V86.61A11.47,11.47,0,0,0,359.83,82c-7.12,0-13.68,5.61-13.68,15.86V98c0,10.25,6.67,15.92,13.68,15.92"
    "a11,11,0,0,0,9.37-5v.39a4,4,0,0,0,4,4h4.53V70.79ZM369.31,98c0,5.09-3.31,8.47-7.29,8.47s-7.35-3.38-7.35-8.47v-.11"
    "c0-5.16,3.37-8.48,7.35-8.48s7.29,3.38,7.29,8.48Z",
    "M299.24,113.26a4,4,0,0,1-4-4V96.14c0-4.12-1.81-6.23-5-6.23s-5.16,2.11-5.16,6.23v17.12h-4.52a4,4,0,0,1-4-4V96.14"
    "c0-4.12-1.81-6.23-5-6.23S266.4,92,266.4,96.14v17.12h-4.53a4,4,0,0,1-4-4V82.58h8.52v4.35c2-2.58,4.54-4.93,8.86-4.93"
    "a9,9,0,0,1,8.47,4.87A12.3,12.3,0,0,1,293.6,82c6.34,0,10.17,3.9,10.17,11.28v20Z",
    "M335.6,85.45c-2.13-2.17-5.5-3.43-10.15-3.43a40,40,0,0,0-11.63,2v7.52a34.88,34.88,0,0,1,10.39-2.08c4.26,0,6.45,2,"
    "6.45,5.61v.75a21.07,21.07,0,0,0-7.34-1.25c-7.13,0-12.12,3.09-12.12,9.78v.12c0,6.07,4.66,9.45,10.32,9.45,4.15,0,"
    "7.88-1.71,9.14-4.71v.06a4,4,0,0,0,4,4h4.51v-18A13.7,13.7,0,0,0,335.6,85.45Zm-4.94,17c0,3.15-2.69,5.39-6.67,5.39"
    "-2.75,0-4.66-1.38-4.66-3.72V104c0-2.75,2.24-4.24,5.89-4.24a12.93,12.93,0,0,1,5.44,1.15Z",
]


def logo(x, y, echelle, couleur="#ffffff"):
    mot = "".join(f'<path d="{d}" fill="{couleur}"/>' for d in LOGO_MOT)
    return (f'<g transform="translate({x} {y}) scale({echelle})"><circle cx="42.63" cy="131.26" r="14.17" fill="{VERT}"/>'
            f'<path d="{LOGO_N}" fill="{couleur}"/>{mot}</g>')


def banniere():
    L, H = 1280, 440
    c = []
    c.append('<defs><clipPath id="cadre"><rect width="1280" height="440" rx="28"/></clipPath>'
             '<radialGradient id="lueur" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#3fad77" stop-opacity=".34"/>'
             '<stop offset="1" stop-color="#3fad77" stop-opacity="0"/></radialGradient>'
             '<pattern id="points" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#ffffff" opacity=".09"/></pattern></defs>')
    c.append(f'<g clip-path="url(#cadre)"><rect width="{L}" height="{H}" fill="{MARINE}"/>'
             f'<rect x="640" width="640" height="{H}" fill="url(#points)"/>'
             '<circle cx="1120" cy="30" r="430" fill="url(#lueur)"/></g>')
    # Colonne de gauche
    c.append(logo(50, 22, 0.56))
    c.append(texte(64, 196, "DOCUMENTATION PUBLIQUE", 14, VERT, 700, plus=' letter-spacing="2.6"'))
    c.append(texte(62, 262, "L’API de Nomad", 62, "#ffffff", 800, plus=' letter-spacing="-1.2"'))
    c.append(texte(64, 306, "Branchez votre site, vos outils et vos assistants IA", 22, "#c9cce6"))
    c.append(texte(64, 336, "sur votre agence immobilière.", 22, "#c9cce6"))
    x = 64
    for nom, detail in [("API ouverte", "sans clé"), ("API de gestion", "clé d’agence"), ("Serveur MCP", "assistants IA")]:
        l = largeur(nom, 15) + largeur(detail, 15) + 50
        c.append(rect(x, 370, l, 38, 19, "none", "#ffffff", 1, ' stroke-opacity=".22"'))
        c.append(pastille_double(x, 370, l, 38, [("●", VERT, 400, SANS), (nom, "#ffffff", 700, SANS), (detail, "#c9cce6", 400, SANS)],
                                 15, "#ffffff", plus_fond=' fill-opacity=".09"'))
        x += l + 10

    # Carte de code
    c.append('<g transform="rotate(-2.2 990 150)">')
    c.append(rect(772, 48, 452, 206, 16, "#15172d", "#454a7c", 1.2))
    for i, couleur in enumerate(["#ff6b63", "#ffc24a", "#39c867"]):
        c.append(f'<circle cx="{796 + i * 18}" cy="70" r="5" fill="{couleur}" opacity=".85"/>')
    c.append(rect(792, 92, 44, 24, 6, VERT) + texte(814, 109, "GET", 13, "#0f2a1d", 800, "middle", MONO))
    c.append(texte(848, 109, "/site/v1/properties", 15, "#ffffff", 600, police=MONO))
    lignes = [
        [("{", "#8f95c2")],
        [('  "count"', "#7fe0b0"), (": ", "#8f95c2"), ("12", "#ffc98a"), (",", "#8f95c2")],
        [('  "properties"', "#7fe0b0"), (": [{", "#8f95c2")],
        [('    "reference"', "#7fe0b0"), (": ", "#8f95c2"), ('"IA-001"', "#ffffff"), (",", "#8f95c2")],
        [('    "city"', "#7fe0b0"), (": ", "#8f95c2"), ('"Paris"', "#ffffff"), (",", "#8f95c2"), (' "price"', "#7fe0b0"),
         (": ", "#8f95c2"), ("450000", "#ffc98a")],
    ]
    for i, morceaux in enumerate(lignes):
        spans = "".join(f'<tspan fill="{couleur}">{ech(m)}</tspan>' for m, couleur in morceaux)
        c.append(f'<text x="794" y="{142 + i * 23}" font-family="{MONO}" font-size="14.5" xml:space="preserve">{spans}</text>')
    c.append('</g>')

    # Carte de clé
    c.append('<g transform="rotate(1.6 1010 300)">')
    c.append(rect(846, 274, 372, 52, 26, "#ffffff"))
    c.append(picto("cle", 858, 280, MARINE, 2.4))
    c.append(texte(906, 306, "Bearer nomad_ag_", 15, MARINE, 700, police=MONO))
    c.append(texte(906 + largeur("Bearer nomad_ag_", 15, True) + 2, 306, "••••••••••", 15, "#9aa0c0", 700, police=MONO))
    c.append('</g>')

    # Conversation
    c.append(rect(858, 346, 262, 36, 18, VERT) + texte(989, 369.5, "Crée le client Marie Dupont", 15, "#0f2a1d", 700, "middle"))
    c.append(rect(930, 390, 290, 36, 18, "#ffffff", plus=' fill-opacity=".12"') + rect(930, 390, 290, 36, 18, "none", "#ffffff", 1, ' stroke-opacity=".25"'))
    c.append(coche(952, 408, "#0f2a1d", VERT) + texte(972, 413.5, "Client créé dans votre agence", 15, "#ffffff", 600))
    return document(L, H, "L’API de Nomad : API ouverte, API de gestion et serveur MCP", "".join(c))


# ---------------------------------------------------------------- les trois portes

def trois_portes(t):
    L, H = 1200, 672
    c = []
    centres = [210, 600, 990]
    appelants = [
        ("navigateur", "Le site de l’agence", "JavaScript dans le navigateur"),
        ("terminal", "Vos scripts et vos outils", "curl, Node, Python…"),
        ("bulle", "Votre assistant IA", "Claude, ChatGPT, Grok, Cursor…"),
    ]
    for cx, (icone, titre, detail) in zip(centres, appelants):
        c.append(rect(cx - 165, 12, 330, 92, 16, t["fond"], t["trait"]))
        c.append(rect(cx - 147, 30, 56, 56, 14, t["carte"], t["trait"], 1) + picto(icone, cx - 139, 38, t["accent"]))
        c.append(texte(cx - 76, 53, titre, 18, t["texte"], 700))
        c.append(texte(cx - 76, 78, detail, 14.5, t["discret"]))
        c.append(fleche(cx, 110, cx, 160, t["discret"]))

    portes = [
        ("API ouverte", "Sans clé", "nomad.immo/api/agencies/{agence}/site/v1",
         ["Biens publiés sur le site", "Membres de l’équipe", "Demande de contact"]),
        ("API de gestion", "Clé nomad_ag_…", "nomad.immo/api/agency/v1",
         ["Biens, clients et critères", "Demandes et leur statut", "Notes, tâches et visites"]),
        ("Serveur MCP", "OAuth ou clé", "mcp.nomad.immo",
         ["26 outils en français", "Imports et point d’activité", "Site hébergé et domaine"]),
    ]
    for i, (cx, (titre, badge, adresse, points)) in enumerate(zip(centres, portes)):
        x = cx - 175
        c.append(rect(x, 168, 350, 262, 18, t["carte"], t["trait"]))
        c.append(f'<path d="M{x + 18} 168 H{x + 332} a18 18 0 0 1 18 18 v0 H{x} v0 a18 18 0 0 1 18 -18 Z" fill="{t["accent"]}"/>')
        c.append(rect(x, 180, 350, 12, 0, t["carte"]))
        c.append(f'<circle cx="{x + 38}" cy="222" r="15" fill="{t["doux"]}"/>' + texte(x + 38, 227.5, str(i + 1), 16, t["sur_doux"], 800, "middle"))
        c.append(texte(x + 64, 229, titre, 22, t["texte"], 800))
        svg, _ = pastille(x + 24, 250, badge, t["doux"], t["sur_doux"], 13)
        c.append(svg)
        c.append(rect(x + 24, 290, 302, 34, 8, t["fond"]) + texte(x + 36, 311.5, adresse, 11, t["texte"], 600, police=MONO))
        for j, point in enumerate(points):
            c.append(f'<circle cx="{x + 32}" cy="{350 + j * 27}" r="3.5" fill="{t["accent"]}"/>')
            c.append(texte(x + 46, 355 + j * 27, point, 15.5, t["texte"]))
        c.append(fleche(cx, 438, cx if i == 1 else (cx + 90 if i == 0 else cx - 90), 492, t["discret"]))

    c.append(rect(40, 500, 1120, 132, 20, t["fort"]))
    c.append(texte(600, 546, "Votre agence dans Nomad", 25, t["sur_fort"], 800, "middle"))
    etiquettes = ["Biens", "Clients", "Critères", "Demandes", "Notes, tâches, visites", "Site", "Équipe"]
    total = sum(largeur(e, 14.5) + 24 for e in etiquettes) + 10 * (len(etiquettes) - 1)
    x = 600 - total / 2
    for e in etiquettes:
        l = largeur(e, 14.5) + 24
        c.append(rect(x, 570, l, 32, 16, "#ffffff", plus=' fill-opacity=".12"') + texte(x + l / 2, 591, e, 14.5, "#ffffff", 600, "middle"))
        x += l + 10
    c.append(picto("cadenas", 356, 640, t["discret"], 1.8).replace("translate(356 640)", "translate(352 642) scale(.55)"))
    c.append(texte(382, 660, "Chaque accès ne voit qu’une seule agence : celle qui l’a créé.", 15, t["discret"]))
    return document(L, H, "Trois portes d’entrée : API ouverte, API de gestion et serveur MCP, vers votre agence dans Nomad", "".join(c), t["discret"])


# ---------------------------------------------------------------- modèle de données

def modele(t):
    L, H = 1200, 470
    c = []
    xs = [40, 430, 820]
    haut = [
        ("maison", "Bien", "properties", ["Adresse, prix, surfaces,", "mandat, honoraires…"]),
        ("demande", "Demande", "orders", ["Un bien présenté à un client,", "avec son statut et ses notes."]),
        ("personne", "Client", "clients", ["Identité et coordonnées,", "préférences de contact…"]),
    ]
    for x, (icone, titre, ressource, lignes) in zip(xs, haut):
        fort = titre == "Demande"
        c.append(rect(x, 20, 340, 158, 18, t["fort"] if fort else t["carte"], None if fort else t["trait"]))
        c.append(rect(x + 20, 40, 56, 56, 14, "#ffffff" if fort else t["fond"], plus=' fill-opacity=".14"' if fort else "") +
                 picto(icone, x + 28, 48, "#ffffff" if fort else t["accent"]))
        c.append(texte(x + 92, 66, titre, 24, t["sur_fort"] if fort else t["texte"], 800))
        svg, _ = pastille(x + 92, 76, ressource, t["accent"] if fort else t["doux"], "#0f2a1d" if fort else t["sur_doux"], 12.5, True, 700, 24)
        c.append(svg)
        for j, ligne in enumerate(lignes):
            c.append(texte(x + 22, 130 + j * 22, ligne, 15, t["fort_discret"] if fort else t["discret"]))
    c.append(fleche(386, 99, 424, 99, t["discret"], 2.4))
    c.append(fleche(814, 99, 776, 99, t["discret"], 2.4))

    bas = [
        ("Événements du bien", "property-events", ["Note, tâche ou visite. La visite", "se fait avec un propriétaire du bien."]),
        ("Événements de la demande", "order-events", ["Note, tâche ou visite. Ceux que", "Nomad écrit se lisent seulement."]),
        ("Critères de recherche", "search-criteria", ["Budget, secteurs, pièces, surface,", "ascenseur, parking, jardin…"]),
    ]
    for x, (titre, ressource, lignes) in zip(xs, bas):
        c.append(fleche(x + 170, 184, x + 170, 236, t["discret"], 2, True))
        c.append(rect(x, 244, 340, 150, 18, t["fond"], t["trait"]))
        c.append(texte(x + 22, 280, titre, 18.5, t["texte"], 700))
        svg, _ = pastille(x + 22, 294, ressource, t["carte"], t["texte"], 12.5, True, 700, 24)
        c.append(svg)
        for j, ligne in enumerate(lignes):
            c.append(texte(x + 22, 346 + j * 22, ligne, 15, t["discret"]))
    c.append(texte(600, 440, "Rien ne se supprime par l’API : ni bien, ni client, ni demande, ni événement.", 15.5, t["discret"], 500, "middle"))
    return document(L, H, "Les ressources : un bien et un client reliés par une demande, chacun avec ses événements ou ses critères", "".join(c), t["discret"])


# ---------------------------------------------------------------- statuts d'une demande

def statuts(t):
    L, H = 1200, 352
    c = []
    rang1 = [("Nouveau", "new"), ("Présenté", "presented"), ("Consulté", "consulted"),
             ("Visite à organiser", "visit_to_organize"), ("Visite programmée", "visit_scheduled")]
    rang2 = [("Visité", "visited"), ("Intéressé", "interested"), ("Offre en cours", "offer_in_progress"),
             ("Offre acceptée", "offer_accepted"), ("Terminé", "completed")]

    def case(x, y, nom, code, style="carte"):
        fond = {"carte": t["carte"], "doux": t["doux"], "fort": t["accent"]}[style]
        bord = None if style == "fort" else (t["accent"] if style == "doux" else t["trait"])
        c.append(rect(x, y, 196, 76, 16, fond, bord))
        c.append(texte(x + 98, y + 33, nom, 17, "#0f2a1d" if style == "fort" else t["texte"], 700, "middle"))
        c.append(texte(x + 98, y + 57, code, 12.5, "#0f2a1d" if style == "fort" else t["discret"], 600, "middle", MONO))

    for i, (nom, code) in enumerate(rang1):
        x = 20 + i * 241
        case(x, 14, nom, code, "doux" if i == 0 else "carte")
        if i < 4:
            c.append(fleche(x + 202, 52, x + 235, 52, t["discret"]))
    c.append(f'<path d="M1082 96 V122 a12 12 0 0 1 -12 12 H130 a12 12 0 0 0 -12 12 V160" fill="none" stroke="{t["discret"]}" '
             f'stroke-width="2" stroke-linecap="round" marker-end="url(#pointe)"/>')
    for i, (nom, code) in enumerate(rang2):
        x = 20 + i * 241
        case(x, 170, nom, code, "fort" if i == 4 else "carte")
        if i < 4:
            c.append(fleche(x + 202, 208, x + 235, 208, t["discret"]))
    c.append(texte(20, 304, "Autres statuts :", 15.5, t["discret"], 600))
    x = 150
    for nom, code in [("Pas intéressé", "not_interested"), ("Intercabinet", "intercabinet")]:
        l = largeur(nom, 15) + largeur(code, 13, True) + 36
        c.append(pastille_double(x, 282, l, 34, [(nom, t["texte"], 700, SANS), (code, t["discret"], 600, MONO)], 14.5, t["fond"], t["trait"]))
        x += l + 12
    c.append(texte(20, 342, "L’ordre est celui où Nomad présente les statuts : l’API ne l’impose pas, elle vérifie seulement que le statut existe.", 14.5, t["discret"]))
    return document(L, H, "Les statuts d’une demande, de Nouveau à Terminé", "".join(c), t["discret"])


# ---------------------------------------------------------------- site hébergé

def site_heberge(t):
    L, H = 1200, 520
    c = []
    etapes = [
        ("fichiers", "Publier les fichiers", "site_publier", ["index.html est obligatoire,", "bien.html sert /biens/{reference}."], False),
        ("globe", "Déclarer le domaine", "domaine_configurer", ["Nomad renvoie les", "enregistrements DNS à créer."], False),
        ("main", "Créer le DNS, à la main", "chez votre registrar", ["Un TXT de vérification", "et un A vers Nomad."], True),
        ("cadenas", "En ligne en HTTPS", "domaine_verifier", ["Activation automatique", "dès que le DNS arrive."], False),
    ]
    for i, (icone, titre, outil, lignes, humain) in enumerate(etapes):
        x = 20 + i * 295
        c.append(rect(x, 14, 275, 196, 18, t["alerte"] if humain else t["carte"], t["trait_alerte"] if humain else t["trait"]))
        c.append(f'<circle cx="{x + 34}" cy="48" r="16" fill="{t["sur_alerte"] if humain else t["accent"]}"/>' +
                 texte(x + 34, 54, str(i + 1), 17, t["alerte"] if humain else "#0f2a1d", 800, "middle"))
        c.append(picto(icone, x + 218, 28, t["sur_alerte"] if humain else t["accent"]))
        c.append(texte(x + 20, 98, titre, 18.5, t["sur_alerte"] if humain else t["texte"], 800))
        svg, _ = pastille(x + 20, 112, outil, t["carte"] if humain else t["doux"], t["sur_alerte"] if humain else t["sur_doux"], 12.5, not humain, 700, 24)
        c.append(svg)
        for j, ligne in enumerate(lignes):
            c.append(texte(x + 20, 164 + j * 21, ligne, 14.5, t["sur_alerte"] if humain else t["discret"]))
        if i < 3:
            c.append(fleche(x + 279, 112, x + 291, 112, t["discret"], 2.2))

    # Aperçu du site
    c.append(rect(20, 250, 660, 256, 18, t["carte"], t["trait"]))
    c.append(f'<path d="M20 296 H680" stroke="{t["trait"]}" stroke-width="1.5"/>')
    for i in range(3):
        c.append(f'<circle cx="{44 + i * 18}" cy="273" r="5" fill="{t["trait"]}"/>')
    c.append(rect(108, 259, 548, 28, 14, t["fond"]) + picto("cadenas", 118, 264, t["accent"], 2.4).replace("translate(118 264)", "translate(120 265) scale(.42)"))
    c.append(texte(144, 278.5, "mon-agence.fr/biens/IA-001", 13.5, t["texte"], 600, police=MONO))
    for i, (prix, lieu) in enumerate([("450 000 €", "Paris 11e · 3 pièces"), ("298 000 €", "Lyon 6e · 2 pièces"), ("1 150 €/mois", "Nantes · studio")]):
        x = 40 + i * 213
        c.append(rect(x, 314, 196, 174, 12, t["fond"]))
        c.append(rect(x + 10, 324, 176, 92, 8, t["doux"]))
        c.append(picto("maison", x + 78, 350, t["accent"]))
        c.append(texte(x + 12, 444, prix, 17, t["texte"], 800))
        c.append(texte(x + 12, 468, lieu, 13.5, t["discret"]))

    # API ouverte
    c.append(fleche(820, 378, 690, 378, t["accent"], 2.6))
    c.append(texte(755, 364, "annonces", 13.5, t["discret"], 600, "middle"))
    c.append(rect(826, 250, 354, 256, 18, t["fort"]))
    c.append(texte(848, 292, "API ouverte", 22, t["sur_fort"], 800))
    svg, _ = pastille(848, 306, "Sans clé", t["accent"], "#0f2a1d", 13)
    c.append(svg)
    c.append(rect(848, 348, 310, 34, 8, "#ffffff", plus=' fill-opacity=".1"') + texte(860, 370, "fetch(api + '/properties')", 13.5, "#ffffff", 600, police=MONO))
    for j, ligne in enumerate(["Un bien diffusé sur le canal", "« Site de l’agence » apparaît", "seul, en 5 minutes environ."]):
        c.append(texte(848, 414 + j * 23, ligne, 15.5, t["fort_discret"]))
    return document(L, H, "Mettre en ligne le site de l’agence : publier, déclarer le domaine, créer le DNS à la main, puis HTTPS automatique", "".join(c), t["discret"])


# ---------------------------------------------------------------- périmètre du connecteur

def perimetre(t):
    L, H = 1200, 388
    c = []
    fait = ["Créer et consulter les biens", "Créer, consulter et modifier les clients et leurs critères",
            "Créer les demandes et suivre leur statut", "Tenir les notes, les tâches et les visites",
            "Importer des listes, avec un essai d’abord", "Publier le site de l’agence et lire son équipe"]
    reste = ["Envoyer une fiche, un e-mail, un WhatsApp ou un SMS", "Modifier la fiche d’un bien",
             "Supprimer un bien, un client, une demande ou un événement", "Mandats, offres signées, bons de visite, signatures",
             "Photos et diffusion sur les portails", "Créer les enregistrements DNS de votre domaine"]
    for x, titre, lignes, ok in [(20, "Ce que fait le connecteur", fait, True), (610, "Ce qu’il ne fait pas", reste, False)]:
        c.append(rect(x, 14, 570, 360, 18, t["carte"], t["trait"]))
        c.append(rect(x + 20, 32, 530, 46, 12, t["doux"] if ok else t["fond"]))
        c.append(texte(x + 38, 62, titre, 19.5, t["sur_doux"] if ok else t["texte"], 800))
        for j, ligne in enumerate(lignes):
            y = 112 + j * 43
            c.append(coche(x + 38, y, t["sur_doux"], t["doux"]) if ok else croix(x + 38, y, t["sur_refus"], t["refus"]))
            c.append(texte(x + 62, y + 5.5, ligne, 15.5, t["texte"]))
    return document(L, H, "Ce que fait le connecteur et ce qu’il ne fait pas", "".join(c), t["discret"])


def main():
    SORTIE.mkdir(exist_ok=True)
    (SORTIE / "banniere.svg").write_text(banniere(), encoding="utf-8")
    for nom, dessin in [("trois-portes", trois_portes), ("modele", modele), ("statuts-demande", statuts),
                        ("site-heberge", site_heberge), ("perimetre-connecteur", perimetre)]:
        for theme, palette in THEMES.items():
            (SORTIE / f"{nom}-{theme}.svg").write_text(dessin(palette), encoding="utf-8")
    print("Illustrations écrites dans", SORTIE)


if __name__ == "__main__":
    main()
