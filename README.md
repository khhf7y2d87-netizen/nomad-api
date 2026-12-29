<p align="center">
  <img src="images/banniere.svg" alt="L’API de Nomad : API ouverte, API de gestion et serveur MCP" width="100%">
</p>

# L’API de Nomad

[Nomad](https://nomad.immo) est un logiciel de gestion pour les agences immobilières : biens, clients, demandes, agenda et site de l’agence. Cette documentation décrit comment un **site web**, un **script** ou un **assistant IA** se branche sur les données d’une agence.

Il y a trois portes d’entrée, chacune avec son usage. L’API ouverte ne montre que ce qu’une agence publie déjà sur son site. Une clé ou une connexion n’agit que sur l’agence qui l’a donnée.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/trois-portes-sombre.svg">
    <img src="images/trois-portes-clair.svg" alt="Le site de l’agence appelle l’API ouverte, vos scripts appellent l’API de gestion, votre assistant IA appelle le serveur MCP : les trois mènent à votre agence dans Nomad" width="100%">
  </picture>
</p>

| | Pour quoi faire | Authentification |
|---|---|---|
| **[API ouverte](docs/api-ouverte.md)** | Afficher les annonces et l’équipe sur un site, recevoir les demandes de contact | Aucune |
| **[API de gestion](docs/api-gestion.md)** | Lire, créer et modifier les biens, les clients, les demandes et leurs événements depuis un script | Clé d’agence `nomad_ag_…` |
| **[Serveur MCP](docs/connecteur-mcp.md)** | Confier à un assistant IA le secrétariat de l’agence, en langage courant | OAuth 2.1 ou clé d’agence |

```text
API ouverte      https://nomad.immo/api/agencies/{agence}/site/v1
API de gestion   https://nomad.immo/api/agency/v1
Serveur MCP      https://mcp.nomad.immo
```

## Sommaire

| Page | Contenu |
|---|---|
| [API ouverte](docs/api-ouverte.md) | Les annonces publiées, l’équipe, la demande de contact. Sans clé, depuis un navigateur. |
| [API de gestion](docs/api-gestion.md) | Les six ressources, leurs champs, les règles de création et de modification. |
| [Serveur MCP](docs/connecteur-mcp.md) | Connecter Claude, ChatGPT, Grok, Cursor, VS Code ou Claude Code. Ce que le connecteur fait et ne fait pas. |
| [Référence des outils](docs/reference-outils.md) | Les 26 outils du serveur MCP, avec chaque champ. |
| [Connexion et clés](docs/authentification.md) | Créer une clé d’agence, connexion OAuth, durée des jetons, révocation. |
| [Site hébergé](docs/site-heberge.md) | Publier le site de l’agence chez Nomad et brancher son domaine. |
| [Erreurs et limites](docs/erreurs-et-limites.md) | Codes de réponse, messages, tailles et débits maximum. |
| [`openapi.yaml`](openapi.yaml) | Description OpenAPI 3.1 de l’API ouverte et de l’API de gestion. |
| [`exemples/`](exemples) | Une page d’annonces prête à publier, et des scripts en shell, JavaScript et Python. |

## Démarrage

### 1. Sans clé : les annonces d’une agence

L’API ouverte répond à tout le monde. Remplacez `nom-de-votre-agence` par le nom qui figure dans l’adresse du site de l’agence sur nomad.immo (`https://nomad.immo/agencies/nom-de-votre-agence`).

```bash
curl https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1/properties
```

```json
{
  "agency": { "name": "Votre agence", "slug": "nom-de-votre-agence" },
  "count": 1,
  "properties": [
    {
      "reference": "IA-001",
      "type": "Appartement",
      "city": "Paris",
      "postal_code": "75011",
      "price": 450000,
      "transaction_type": "vente",
      "rooms": 3,
      "total_area": "52",
      "description": "Trois pièces traversant, au calme.",
      "images": ["https://images.nomad.immo/…"],
      "urls": {
        "nomad": "https://nomad.immo/agencies/nom-de-votre-agence/IA-001",
        "personnalisee": null
      }
    }
  ]
}
```

L’exemple est abrégé : la liste complète des champs est dans [API ouverte](docs/api-ouverte.md).

### 2. Avec une clé : votre agence

Le directeur de l’agence crée une clé dans Nomad : [Paramètres → Agence → API de gestion](https://nomad.immo/admin/parametre#agence). Elle commence par `nomad_ag_` et ne s’affiche qu’une fois. Tant que l’agence n’a pas d’abonnement payant, chaque membre a les droits du directeur (voir [Connexion et clés](docs/authentification.md#qui-peut-donner-un-accès)).

```bash
export NOMAD_CLE="nomad_ag_…"

# Les cinq derniers clients modifiés
curl -H "Authorization: Bearer $NOMAD_CLE" \
  "https://nomad.immo/api/agency/v1/clients?limit=5"

# Créer un client avec ses critères de recherche.
# Attention : cette commande crée un vrai client dans votre agence.
curl -X POST https://nomad.immo/api/agency/v1/clients \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Marie",
    "last_name": "Dupont",
    "email": "marie@example.com",
    "phone": "+33600000000",
    "budget_min": 300000,
    "budget_max": 450000,
    "locations": ["Paris 11e"],
    "min_rooms": 3
  }'
```

### 3. Avec un assistant IA

Dans Claude ou Grok, ajoutez un connecteur personnalisé à l’adresse `https://mcp.nomad.immo`, puis connectez-vous avec votre compte Nomad (pour ChatGPT, Cursor et VS Code, voir [Serveur MCP](docs/connecteur-mcp.md)). Avec Claude Code :

```bash
claude mcp add --transport http nomad https://mcp.nomad.immo
```

```bash
claude mcp login nomad
```

L’assistant reçoit alors 26 outils en français (`lister_biens`, `creer_client`, `point_activite`…) et vous lui parlez normalement : « Crée le client Marie Dupont, budget 300 000 à 450 000 €, Paris 11e. »

<p align="center">
  <img src="images/conversation-assistant.png" alt="Une conversation : l’agent demande d’ajouter des clients, de créer leur demande et de noter une visite ; l’assistant répond que c’est fait dans Nomad" width="420">
</p>

## Les données

Une **demande** relie un **bien** à un **client** : c’est un bien présenté à un client, avec son statut. Les notes, les tâches et les visites s’accrochent à une demande ou à un bien. Les critères de recherche font partie de la fiche du client.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/modele-sombre.svg">
    <img src="images/modele-clair.svg" alt="Un bien et un client reliés par une demande ; le bien et la demande ont leurs événements, le client a ses critères de recherche" width="100%">
  </picture>
</p>

## Règles communes

- **Une agence par accès.** Une clé ou une connexion ne voit que l’agence qui l’a créée. Un identifiant d’agence envoyé dans une requête est ignoré.
- **Aucune fiche ne se supprime.** Il n’y a aucune route `DELETE` et aucun outil de suppression pour un bien, un client, une demande ou un événement. Seuls les fichiers du site hébergé peuvent être remplacés ou retirés.
- **Tout est attribué au compte qui a donné l’accès.** Ce qu’une clé ou un assistant crée appartient, dans Nomad, au membre qui a créé la clé ou autorisé la connexion.
- **Les mêmes contrôles que dans Nomad.** Une valeur obligatoire dans le formulaire l’est aussi par l’API. Une requête incomplète est refusée avec un message qui nomme le champ.
- **Aucun message ne part vers un client.** Ni l’API de gestion ni le serveur MCP n’ont de quoi envoyer un e-mail, une fiche, un WhatsApp ou un SMS. Deux exceptions, voulues : la demande de contact de l’API ouverte, qui se comporte comme le formulaire du site de l’agence ; et la mise à jour d’une invitation de visite que l’agent a déjà envoyée, qui repart vers le client si la visite est déplacée ou si l’adresse du bien change.
- **Des erreurs en français.** Les deux API renvoient `{ "error": "…" }` avec un code HTTP adapté ; le serveur MCP répond en JSON-RPC. Détails dans [Erreurs et limites](docs/erreurs-et-limites.md).

## In English

Nomad is a CRM for French real-estate agencies. This repository documents its three public interfaces:

- an **open API** (no key, CORS enabled) that returns an agency’s published listings and team members, and accepts contact requests, so that any website can display them;
- a **management API** (agency key, `Authorization: Bearer nomad_ag_…`) to read, create and update properties, clients, search criteria, buyer requests and their events;
- an **MCP server** (`https://mcp.nomad.immo`, streamable HTTP, OAuth 2.1 with PKCE or agency key) that gives an AI assistant 26 tools to do an agent’s secretarial work.

A key or a connection is always scoped to a single agency. No property, client, request or event can be deleted; only hosted-site files can be replaced or removed. Neither the management API nor the MCP server has any way to message an agency’s clients. Record field names are in English; tool names, tool-specific parameters and error messages are in French. The pages linked above are written in French; [`openapi.yaml`](openapi.yaml) is the quickest way in for an English-speaking developer.

## Aide

Une question ou un problème : [support@nomad.immo](mailto:support@nomad.immo). Pour la protection des données : [dpo@nomad.immo](mailto:dpo@nomad.immo). La politique de confidentialité est sur [nomad.immo/confidentialite](https://nomad.immo/confidentialite).

**Une faille de sécurité ?** Écrivez à [support@nomad.immo](mailto:support@nomad.immo), sans ouvrir de ticket public.

Les exemples de ce dépôt sont faits pour être copiés et adaptés dans vos projets.

---

<sub>Nomad — édité par LCoNCI, 23 rue Baron, 75017 Paris. <a href="https://nomad.immo">nomad.immo</a></sub>
