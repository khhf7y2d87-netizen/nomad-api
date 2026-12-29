#!/usr/bin/env python3
"""Écrit docs/reference-outils.md à partir de outils/outils-mcp.json (la liste que le serveur MCP annonce).

Lancer depuis la racine du dépôt :  python3 outils/generer-reference.py
"""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
donnees = json.loads((RACINE / "outils" / "outils-mcp.json").read_text(encoding="utf-8"))
outils = {o["name"]: o for o in donnees["record"] + donnees["scoped"]}

FAMILLES = [
    ("Comprendre et faire le point", ["guide_nomad", "point_activite", "lister_membres"]),
    ("Biens", ["lister_biens", "lire_bien", "creer_bien"]),
    ("Clients et critères de recherche", ["lister_clients", "lire_client", "creer_client", "modifier_client"]),
    ("Demandes", ["lister_demandes", "lire_demande", "creer_demande", "modifier_demande"]),
    ("Notes, tâches et visites d’une demande", ["lister_evenements_demandes", "creer_evenement_demande", "modifier_evenement_demande"]),
    ("Notes, tâches et visites d’un bien", ["lister_evenements_biens", "creer_evenement_bien", "modifier_evenement_bien"]),
    ("Imports", ["importer_clients", "importer_biens"]),
    ("Site et domaine", ["site_etat", "site_publier", "domaine_configurer", "domaine_verifier"]),
]
TYPES = {"string": "texte", "number": "nombre", "integer": "entier", "boolean": "vrai / faux", "array": "liste", "object": "objet"}


def cellule(texte):
    return str(texte).replace("|", "\\|").replace("\n", " ")


def type_de(champ):
    nom = TYPES.get(champ.get("type"), champ.get("type", ""))
    if champ.get("type") == "array":
        element = champ.get("items", {})
        nom = {"string": "liste de textes", "object": "liste d’objets"}.get(element.get("type"), "liste de valeurs")
    return nom


def valeurs_de(champ):
    valeurs = champ.get("enum") or champ.get("items", {}).get("enum")
    return ", ".join(f"`{v}`" for v in valeurs) if valeurs else ""


def bornes_de(champ):
    bornes = []
    if "minimum" in champ and champ["minimum"] > 0:
        bornes.append(f"au moins {champ['minimum']}")
    if "maximum" in champ:
        bornes.append(f"au plus {champ['maximum']}")
    return ", ".join(bornes)


def fiche(outil):
    schema = outil["inputSchema"]
    champs = schema.get("properties", {})
    obligatoires = schema.get("required", [])
    ecrit = not outil["annotations"].get("readOnlyHint")
    lignes = [f"### `{outil['name']}`", "", f"**{outil['title']}** · {'Écriture' if ecrit else 'Lecture seule'}"
              + (" · droit « site »" if outil.get("scope") == "site" else ""), "", outil["description"], ""]
    if not champs:
        lignes += ["Aucun paramètre.", ""]
        return lignes
    lignes += ["| Champ | Type | Obligatoire | Description |", "|---|---|---|---|"]
    for nom in obligatoires + [n for n in champs if n not in obligatoires]:
        champ = champs[nom]
        description = champ.get("description", "")
        valeurs = valeurs_de(champ)
        # Une liste longue (champs à vider, types de bien) est donnée une fois, après la description.
        if valeurs and not all(v.strip("`") in description for v in valeurs.split(", ")):
            description = f"{description} Valeurs : {valeurs}.".strip()
        bornes = bornes_de(champ)
        if bornes and "maximum" in champ and str(champ["maximum"]) not in description:
            description = f"{description} ({bornes})".strip()
        if nom == "fichiers":
            description = "Fichiers à déposer : `chemin` (relatif, par exemple `index.html` ou `css/site.css`), `contenu`, et `encodage` (`texte` ou `base64`, pour une image ou une police)."
        lignes.append(f"| `{nom}` | {type_de(champ)} | {'Oui' if nom in obligatoires else ''} | {cellule(description)} |")
    lignes.append("")
    return lignes


sortie = [
    "# Référence des outils",
    "",
    f"Les {len(outils)} outils du [serveur MCP](connecteur-mcp.md), tels que le serveur les annonce à un assistant (`tools/list`). "
    "Cette page est produite à partir de cette liste : les noms, les descriptions et les champs sont ceux que l’assistant reçoit.",
    "",
    "- Un outil **en lecture seule** ne change rien. Un outil **en écriture** agit dès qu’il est appelé.",
    "- Un outil de fiche (`lister_…`, `lire_…`, `creer_…`, `modifier_…`) refuse un champ inconnu, avec la liste des champs acceptés. Les autres outils l’ignorent.",
    "- À la modification, seuls les champs fournis changent.",
    "- Les outils marqués « droit site » ne sont visibles que pour un accès créé après leur mise en service.",
    "",
    "## Sommaire",
    "",
]
for famille, noms in FAMILLES:
    sortie.append(f"- **{famille}** : " + ", ".join(f"[`{n}`](#{n})" for n in noms))
sortie.append("")
vus = set()
for famille, noms in FAMILLES:
    sortie += [f"## {famille}", ""]
    for nom in noms:
        sortie += fiche(outils[nom])
        vus.add(nom)
assert vus == set(outils), sorted(set(outils) - vus)

sortie += [
    "## Règles qui dépendent du cas",
    "",
    "- **Bien.** `min_budget` est obligatoire sauf pour une location (`location`, `location_courte`) ou un viager ; `commission` sauf pour une location ; `type_other` si `type` vaut « Autre ».",
    "- **Client.** `email` ou `phone` : au moins l’un des deux. Le téléphone s’écrit au format international, par exemple `+33600000000`.",
    "- **Tâche ou visite.** `event_date` et `event_time` sont obligatoires.",
    "- **Visite sur un bien.** `client_id` est obligatoire : un propriétaire déjà lié au bien dans Nomad.",
    "- **Demande.** Une seule demande par bien et par client.",
    "",
]
(RACINE / "docs" / "reference-outils.md").write_text("\n".join(sortie), encoding="utf-8")
print(f"docs/reference-outils.md : {len(outils)} outils")
