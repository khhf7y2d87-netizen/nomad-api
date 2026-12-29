#!/usr/bin/env bash
# L’API ouverte d’une agence, sans clé.
#
#   ./api-ouverte.sh nom-de-votre-agence            la liste des biens publiés et l’équipe
#   ./api-ouverte.sh nom-de-votre-agence IA-001     un bien publié
#
# Le premier argument est le nom de l’agence dans l’adresse de son site :
# https://nomad.immo/agencies/nom-de-votre-agence
set -euo pipefail

AGENCE="${1:?Donnez le nom de l’agence, par exemple : ./api-ouverte.sh nom-de-votre-agence}"
REFERENCE="${2:-}"
API="https://nomad.immo/api/agencies/${AGENCE}/site/v1"

if [ -n "$REFERENCE" ]; then
  echo "── Le bien ${REFERENCE}"
  # Une référence est un texte libre (espaces, accents) : elle s’encode avant d’entrer dans l’adresse.
  REFERENCE_ENCODEE="$(printf '%s' "$REFERENCE" | python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.stdin.read(), safe=""))')"
  curl --fail-with-body -sS "${API}/properties/${REFERENCE_ENCODEE}"
  echo
  exit 0
fi

echo "── Présentation de l’API"
curl --fail-with-body -sS "${API}"
echo

echo "── Biens publiés"
curl --fail-with-body -sS "${API}/properties"
echo

echo "── Équipe"
curl --fail-with-body -sS "${API}/members"
echo

# La demande de contact n’est pas lancée ici : elle crée un vrai client et une vraie demande
# dans Nomad, et écrit au visiteur. Voir docs/api-ouverte.md.
