#!/usr/bin/env bash
# Les gestes de base de l’API de gestion, avec curl.
#
#   export NOMAD_CLE="nomad_ag_…"     la clé de l’agence (Paramètres → Agence → API de gestion)
#   ./gestion.sh                      lit seulement : ne crée et ne modifie rien
#
# Les créations et modifications sont données plus bas, en commentaire, à lancer une par une.
set -euo pipefail

: "${NOMAD_CLE:?Définissez NOMAD_CLE avec la clé de l’agence}"
API="https://nomad.immo/api/agency/v1"

lire() {
  curl --fail-with-body -sS -H "Authorization: Bearer ${NOMAD_CLE}" "$1"
  echo
}

echo "── Présentation de l’API (vérifie la clé)"
lire "${API}"

echo "── Les 5 derniers biens modifiés"
lire "${API}/properties?limit=5"

echo "── Les 5 derniers clients modifiés"
lire "${API}/clients?limit=5"

echo "── Les 5 dernières demandes modifiées"
lire "${API}/orders?limit=5"

echo "── 5 événements des demandes, de la date la plus tardive à la plus ancienne"
lire "${API}/order-events?limit=5"

# ── Créer un client, avec ses critères de recherche
# curl -X POST "${API}/clients" \
#   -H "Authorization: Bearer ${NOMAD_CLE}" -H "Content-Type: application/json" \
#   -d '{"first_name":"Marie","last_name":"Dupont","email":"marie@example.com","phone":"+33600000000","budget_max":450000,"locations":["Paris 11e"],"min_rooms":3}'

# ── Changer ses critères (456 : l’identifiant du client)
# curl -X PATCH "${API}/search-criteria/456" \
#   -H "Authorization: Bearer ${NOMAD_CLE}" -H "Content-Type: application/json" \
#   -d '{"budget_max":480000,"has_balcony":true}'

# ── Présenter le bien 123 au client 456 : rien n’est envoyé au client (il voit la demande dans son espace client)
# curl -X POST "${API}/orders" \
#   -H "Authorization: Bearer ${NOMAD_CLE}" -H "Content-Type: application/json" \
#   -d '{"property_id":123,"client_id":456}'

# ── Programmer une visite sur la demande 789
# curl -X POST "${API}/order-events" \
#   -H "Authorization: Bearer ${NOMAD_CLE}" -H "Content-Type: application/json" \
#   -d '{"order_id":789,"type":"visit","event_date":"2027-01-14","event_time":"14:30","description":"Visite avec Marie Dupont"}'

# ── Passer la demande 789 en « Visite programmée »
# curl -X PATCH "${API}/orders/789" \
#   -H "Authorization: Bearer ${NOMAD_CLE}" -H "Content-Type: application/json" \
#   -d '{"status":"visit_scheduled"}'
