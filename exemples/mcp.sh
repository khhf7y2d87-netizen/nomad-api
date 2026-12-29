#!/usr/bin/env bash
# Parler au serveur MCP à la main, en JSON-RPC, avec curl.
#
#   export NOMAD_CLE="nomad_ag_…"     la clé de l’agence (Paramètres → Agence → API de gestion)
#   ./mcp.sh
#
# Tout ce qui est appelé ici est en lecture seule.
set -euo pipefail

: "${NOMAD_CLE:?Définissez NOMAD_CLE avec la clé de l’agence}"
MCP="https://mcp.nomad.immo"

appeler() {
  curl --fail-with-body -sS -X POST "${MCP}" \
    -H "Authorization: Bearer ${NOMAD_CLE}" \
    -H "Content-Type: application/json" \
    -d "$1"
  echo
}

echo "── initialize"
appeler '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"exemple-curl","version":"1.0"}}}'

echo "── tools/list : les outils visibles pour cet accès"
appeler '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'

echo "── tools/call : le guide de Nomad, sujet « demandes »"
appeler '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"guide_nomad","arguments":{"sujet":"demandes"}}}'

echo "── tools/call : le point d’activité des 7 derniers jours"
appeler '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"point_activite","arguments":{"jours":7}}}'
