# Connexion et clés

L’[API ouverte](api-ouverte.md) ne demande rien. L’[API de gestion](api-gestion.md) et le [serveur MCP](connecteur-mcp.md) demandent un **accès d’agence**, de l’une de ces deux formes :

| | Clé d’agence | Connexion OAuth |
|---|---|---|
| Pour | Un script, Cursor, VS Code, tout client MCP qui accepte un en-tête | Claude, ChatGPT, Grok, Claude Code |
| Forme | `nomad_ag_…`, copiée une fois | « Se connecter avec Nomad », sans rien copier |
| Créée par | Un membre qui a les droits de directeur, dans les paramètres de l’agence | Un membre qui a les droits de directeur, sur la page d’autorisation |
| Durée | Jusqu’à sa révocation | Jeton d’une heure, renouvelé sans rien redemander tant que l’assistant sert au moins une fois tous les 90 jours |
| Fiche d’un bien | Se crée, se lit et se modifie (API de gestion) | Se crée et se lit, ne se modifie pas |

Dans les deux cas, l’accès est lié à **une seule agence**, et chaque accès apparaît dans la même liste, où il se révoque.

## Clé d’agence

### La créer

1. Dans Nomad, ouvrez [Paramètres → Agence → API de gestion](https://nomad.immo/admin/parametre#agence). Seul un membre qui a les droits de directeur peut y créer une clé : les autres voient la partie, avec un message qui les renvoie vers le directeur.
2. Donnez un nom à la clé, par exemple « Tableau de bord » ou « Assistant IA immobilier », puis créez-la.
3. Copiez-la tout de suite : **elle ne s’affiche qu’une fois**. Nomad n’en garde que l’empreinte (SHA-256) et les premiers caractères, affichés dans la liste pour la reconnaître : il ne peut pas vous la redonner.

Une clé commence par `nomad_ag_`.

### L’envoyer

```
Authorization: Bearer nomad_ag_…
```

L’en-tête `X-API-Key: nomad_ag_…` est accepté aussi.

```bash
curl -H "Authorization: Bearer $NOMAD_CLE" https://nomad.immo/api/agency/v1
```

```json
{
  "version": "v1",
  "agency_id": 1234,
  "authentication": "Authorization: Bearer <clé API>",
  "isolation": "Toutes les données retournées et modifiées sont limitées à l’agence liée à cette clé.",
  "resources": { "…": "…" },
  "deletion": "Aucune route DELETE n’est disponible."
}
```

### La protéger

- Ne la mettez ni dans une page web, ni dans une application distribuée, ni dans un dépôt de code : gardez-la dans une variable d’environnement ou un coffre de secrets.
- Créez une clé par usage. Vous pourrez en révoquer une sans arrêter les autres.
- Pour afficher des annonces sur un site, n’utilisez pas de clé : l’[API ouverte](api-ouverte.md) est faite pour cela.

## Connexion OAuth

Les assistants se connectent en **OAuth 2.1 avec PKCE**. Personne ne copie de clé : l’assistant ouvre nomad.immo, le directeur vérifie l’agence affichée et clique sur **Autoriser**. La connexion apparaît ensuite dans la liste des clés, comme une clé d’agence.

```mermaid
sequenceDiagram
    participant A as Assistant IA
    participant M as mcp.nomad.immo
    participant N as nomad.immo
    participant D as Directeur de l'agence
    A->>M: Première requête, sans accès
    M-->>A: 401 et l'adresse où se connecter
    A->>M: Lecture des métadonnées OAuth
    A->>N: Ouvre la page d'autorisation (PKCE)
    N->>D: « Connecter l'assistant à Nomad »
    D-->>N: Autoriser
    N-->>A: Code d'autorisation
    A->>M: Échange du code contre des jetons
    M-->>A: Jeton d'accès (1 h) et jeton de renouvellement
    A->>M: Requêtes MCP avec le jeton
```

### Pour qui écrit un client

Sans accès valide, le serveur répond `401` avec l’adresse de ses métadonnées :

```
WWW-Authenticate: Bearer resource_metadata="https://mcp.nomad.immo/.well-known/oauth-protected-resource", scope="agence"
```

| Élément | Valeur |
|---|---|
| Métadonnées de la ressource | `https://mcp.nomad.immo/.well-known/oauth-protected-resource` |
| Métadonnées du serveur d’autorisation | `https://mcp.nomad.immo/.well-known/oauth-authorization-server` |
| Autorisation | `https://nomad.immo/api/oauth/authorize` |
| Jetons | `https://mcp.nomad.immo/api/oauth/token` |
| Enregistrement du client | `https://mcp.nomad.immo/api/oauth/register` |
| Types d’échange | `authorization_code`, `refresh_token` |
| PKCE | Obligatoire, méthode `S256` |
| Authentification du client | Aucune (client public) |
| Portées | `agence`, `offline_access` |

- **Identité du client.** Le serveur accepte un client qui publie son identité (« Client ID Metadata Document » : `client_id` est l’adresse HTTPS du document) et l’enregistrement automatique (« Dynamic Client Registration »).
- **Adresse de retour.** Elle est en `https`, ou en `http` vers `localhost`, `127.0.0.1` ou `[::1]` pour une application installée, et sans fragment (`#…`). Elle doit être l’une des adresses déclarées par le client, à l’identique ; seul le port d’une adresse locale peut changer d’une connexion à l’autre. À l’enregistrement automatique, un client déclare 10 adresses au plus.
- **Échange du code.** `POST` sur l’adresse des jetons, en formulaire ou en JSON, avec `grant_type=authorization_code`, `code`, `code_verifier` et la même `redirect_uri` qu’à l’autorisation. Un code ne sert qu’une fois.
- **Durées.** Le code d’autorisation vaut 5 minutes. Le jeton d’accès vaut 1 heure. Le jeton de renouvellement vaut 90 jours, et chaque renouvellement en donne un nouveau : la connexion dure tant que l’assistant s’en sert au moins une fois tous les 90 jours, jusqu’à sa révocation. L’ancien jeton de renouvellement reste valable jusqu’à son échéance.
- **Destinataire.** Un jeton est émis pour `https://mcp.nomad.immo` : un jeton émis pour un autre serveur est refusé.

## Qui peut donner un accès

Seul un membre qui a les **droits de directeur** crée une clé ou autorise un assistant. S’il dirige plusieurs agences, une clé est créée pour l’agence affichée dans Nomad, et une connexion OAuth pour l’agence nommée sur la page d’autorisation.

> [!NOTE]
> Tant qu’une agence n’a pas d’abonnement payant, tous ses membres professionnels ont les droits de directeur : chacun peut donc créer une clé ou connecter un assistant. Le jour où l’agence s’abonne, seuls les directeurs en titre gardent ces droits, et les accès créés par les autres membres cessent de fonctionner.

Un accès appartient au compte qui l’a créé : ce qu’il crée dans Nomad est attribué à ce compte. Il fonctionne tant que ce compte est actif, membre de l’agence et en droit de la diriger. Si le compte est désactivé, retiré de l’agence ou perd ces droits, ses accès sont refusés aussitôt (`401`), sans attendre une révocation. Ils ne sont pas révoqués pour autant : ils fonctionnent de nouveau si le compte retrouve ses droits. Pour couper un accès pour de bon, révoquez-le.

## Révoquer un accès

Chaque clé et chaque connexion autorisée apparaît dans [Paramètres → Agence → Clés API](https://nomad.immo/admin/parametre#agence). Une connexion porte le nom de l’assistant et de la personne, par exemple « Claude — connexion de Marie Durand ».

Cliquez sur **Révoquer** : l’accès est coupé immédiatement, et un assistant ne peut plus renouveler son jeton. Une clé révoquée ne se réactive pas : créez-en une nouvelle.

## Ce qu’un accès ne permet jamais

- Voir ou modifier une autre agence. Un identifiant d’agence envoyé dans une requête est ignoré.
- Supprimer un bien, un client, une demande ou un événement.
- Envoyer un e-mail, une fiche, un WhatsApp ou un SMS. Une seule suite possible : si l’agent a déjà envoyé au client l’invitation à une visite, déplacer cette visite, ou changer l’adresse du bien, fait partir l’invitation mise à jour.
- Gérer les membres, les paramètres ou les clés elles-mêmes.
