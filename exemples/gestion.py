#!/usr/bin/env python3
"""Un client, une demande et une visite, avec l’API de gestion. Python 3.8 ou plus, sans dépendance.

    export NOMAD_CLE="nomad_ag_…"
    python3 gestion.py                 lit les derniers biens et clients, ne crée rien
    python3 gestion.py --creer 123     crée un client d’exemple, lui présente le bien 123
                                       et programme une visite : ce sont de vraies fiches

--creer ne marche qu’une fois par agence : le client d’exemple existe ensuite, et un doublon
est refusé. Changez son adresse e-mail pour recommencer.
Rien n’est envoyé au client : l’API n’envoie ni e-mail, ni WhatsApp, ni SMS.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta

API = "https://nomad.immo/api/agency/v1"
CLE = os.environ.get("NOMAD_CLE")


def nomad(methode, chemin, corps=None):
    """Appelle l’API et renvoie le contenu de `data`. Une erreur porte le message de Nomad."""
    requete = urllib.request.Request(API + chemin, method=methode)
    requete.add_header("Authorization", f"Bearer {CLE}")
    donnees = None
    if corps is not None:
        requete.add_header("Content-Type", "application/json")
        donnees = json.dumps(corps).encode("utf-8")
    try:
        with urllib.request.urlopen(requete, donnees, timeout=30) as reponse:
            return json.load(reponse)["data"]
    except urllib.error.HTTPError as erreur:
        try:
            message = json.load(erreur).get("error", "réponse inattendue")
        except ValueError:
            message = "réponse inattendue"
        raise SystemExit(f"{erreur.code} {methode} {chemin} : {message}")


def lire():
    biens = nomad("GET", "/properties?limit=5")
    print(f"{len(biens)} bien(s) :")
    for bien in biens:
        print(f"  n° {bien['id']}  {bien.get('reference')}  {bien.get('type')}  {bien.get('city')}  {bien.get('price')} €")

    clients = nomad("GET", "/clients?limit=5")
    print(f"{len(clients)} client(s) :")
    for client in clients:
        personne = client.get("client_user") or {}
        print(f"  n° {client['id']}  {personne.get('first_name') or ''} {personne.get('last_name') or ''}".rstrip())


def creer(bien_id):
    client = nomad("POST", "/clients", {
        "first_name": "Marie",
        "last_name": "Dupont",
        "email": "marie.dupont@example.com",
        "budget_min": 300000,
        "budget_max": 450000,
        "locations": ["Paris 11e"],
        "min_rooms": 3,
    })
    print(f"Client créé : n° {client['id']}")

    demande = nomad("POST", "/orders", {"property_id": bien_id, "client_id": client["id"]})
    print(f"Demande créée : n° {demande['id']}, statut {demande.get('status')}")

    dans_7_jours = (date.today() + timedelta(days=7)).isoformat()
    visite = nomad("POST", "/order-events", {
        "order_id": demande["id"],
        "type": "visit",
        "event_date": dans_7_jours,
        "event_time": "14:30",
        "description": "Visite avec Marie Dupont",
    })
    print(f"Visite programmée : n° {visite['id']}, le {dans_7_jours} à 14:30")

    suivie = nomad("PATCH", f"/orders/{demande['id']}", {"status": "visit_scheduled"})
    print(f"Demande n° {suivie['id']} : statut {suivie.get('status')}")


if __name__ == "__main__":
    if not CLE:
        raise SystemExit("Définissez NOMAD_CLE avec la clé de l’agence.")
    if len(sys.argv) >= 2 and sys.argv[1] == "--creer":
        if len(sys.argv) < 3 or not sys.argv[2].isdigit() or int(sys.argv[2]) < 1:
            raise SystemExit("Donnez le numéro d’un bien de l’agence : python3 gestion.py --creer 123")
        creer(int(sys.argv[2]))
    else:
        lire()
