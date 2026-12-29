# Serveur MCP

Le serveur MCP donne à un **assistant IA** le travail de secrétariat de l’agent : il crée et consulte des fiches, tient l’historique, importe des listes, fait le point sur l’activité et publie le site de l’agence. Vous lui parlez en langage courant, il appelle les outils.

```
https://mcp.nomad.immo
```

Le serveur parle le [protocole MCP](https://modelcontextprotocol.io) en HTTP (« Streamable HTTP »). Il se connecte en OAuth (« Se connecter avec Nomad ») ou avec une clé d’agence.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/perimetre-connecteur-sombre.svg">
    <img src="../images/perimetre-connecteur-clair.svg" alt="Ce que fait le connecteur : créer et consulter les biens, gérer les clients et leurs critères, créer les demandes, tenir notes, tâches et visites, importer des listes, publier le site. Ce qu’il ne fait pas : envoyer un message, modifier la fiche d’un bien, supprimer un bien, un client, une demande ou un événement, produire un mandat ou une signature, gérer les photos et la diffusion, créer les enregistrements DNS" width="100%">
  </picture>
</p>

Ce que le connecteur ne fait pas se fait dans Nomad, sauf les enregistrements DNS, que vous créez chez votre registrar. L’assistant sait l’expliquer et vous indiquer l’écran à ouvrir : c’est le rôle de l’outil `guide_nomad`.

## Avant de commencer

- Un compte Nomad rattaché à une agence ([nomad.immo](https://nomad.immo)).
- Avoir les **droits de directeur de l’agence** pour autoriser la connexion (voir [Qui peut donner un accès](authentification.md#qui-peut-donner-un-accès)). Les autres membres demandent au directeur.
- Un assistant compatible MCP : Claude (web, ordinateur, mobile), ChatGPT, Grok, Cursor, VS Code ou Claude Code.

## Connecter un assistant

<p align="center">
  <img src="../images/connexion-assistant.png" alt="Étape 1 : dans l’assistant, ajouter un connecteur personnalisé à l’adresse https://mcp.nomad.immo. Étape 2 : sur nomad.immo, le directeur vérifie l’agence et clique sur Autoriser" width="420">
</p>

### Claude

1. Dans Claude, ouvrez **Réglages → Connecteurs**, puis **Ajouter un connecteur personnalisé**.
2. Adresse : `https://mcp.nomad.immo`. Authentification : **Se connecter maintenant**. Client OAuth : **Utiliser l’identité publiée de Claude**.
3. Cliquez sur **Se connecter**. Claude ouvre nomad.immo : connectez-vous si besoin.
4. Sur la page « Connecter Claude à Nomad », vérifiez l’agence affichée puis cliquez sur **Autoriser**.

### ChatGPT

OpenAI prévoit l’ajout d’un serveur MCP personnalisé pour les offres **Business, Enterprise et Edu**, sur le site de ChatGPT. C’est l’administrateur de l’espace ChatGPT qui l’ajoute ([aide d’OpenAI](https://help.openai.com/en/articles/12584461)).

1. Dans ChatGPT, ouvrez **Plugins**, cliquez sur **+**, puis sur l’ajout d’un serveur MCP personnalisé (« Add custom MCP server »).
2. Adresse : `https://mcp.nomad.immo`, authentification **OAuth**.
3. ChatGPT ouvre nomad.immo : connectez-vous, puis cliquez sur **Autoriser**.

### Grok

1. Sur [grok.com/connectors](https://grok.com/connectors), choisissez **Nouveau connecteur → Personnalisé** (pour Grok Business ou Enterprise, l’administrateur de votre espace l’ajoute d’abord).
2. Adresse : `https://mcp.nomad.immo`, authentification **OAuth**.
3. Grok ouvre nomad.immo : connectez-vous, puis cliquez sur **Autoriser**.

### Claude Code, sans clé

```bash
claude mcp add --transport http nomad https://mcp.nomad.immo
```

```bash
claude mcp login nomad
```

Votre navigateur ouvre nomad.immo : vérifiez l’agence affichée, puis cliquez sur **Autoriser** sans attendre. La connexion ne vaut que pour le dossier où vous avez lancé la commande. Si vous dirigez plusieurs agences, choisissez d’abord la bonne dans Nomad (menu du compte, « Agence affichée ») : l’accès est donné à cette agence.

### Cursor, VS Code, ou tout client avec une clé

1. Dans Nomad, ouvrez [Paramètres → Agence → API de gestion](https://nomad.immo/admin/parametre#agence).
2. Dans « Connecter un assistant IA », donnez un nom à la clé puis cliquez sur **Créer la clé**. Elle commence par `nomad_ag_` et n’est affichée qu’une fois.
3. Cliquez sur **Ajouter à Cursor**, **Ajouter à VS Code** ou **Copier la commande Claude Code**.

À la main, la clé va dans l’en-tête `Authorization: Bearer nomad_ag_…` (ou `X-API-Key`) :

```bash
claude mcp add --transport http nomad https://mcp.nomad.immo --header "Authorization: Bearer nomad_ag_…"
```

## Les outils

Chaque action a son propre outil, en français. Le détail de chaque champ est dans la [référence des outils](reference-outils.md).

| Famille | Outils | Type |
|---|---|---|
| Comprendre et faire le point | `guide_nomad`, `point_activite`, `lister_membres` | Lecture |
| Biens | `lister_biens`, `lire_bien` | Lecture |
| | `creer_bien` | Écriture |
| Clients et critères | `lister_clients`, `lire_client` | Lecture |
| | `creer_client`, `modifier_client` | Écriture |
| Demandes | `lister_demandes`, `lire_demande` | Lecture |
| | `creer_demande`, `modifier_demande` | Écriture |
| Notes, tâches et visites d’une demande | `lister_evenements_demandes` | Lecture |
| | `creer_evenement_demande`, `modifier_evenement_demande` | Écriture |
| Notes, tâches et visites d’un bien | `lister_evenements_biens` | Lecture |
| | `creer_evenement_bien`, `modifier_evenement_bien` | Écriture |
| Imports | `importer_clients`, `importer_biens` | Écriture |
| Site et domaine | `site_etat` | Lecture |
| | `site_publier`, `domaine_configurer`, `domaine_verifier` | Écriture |

Il n’y a pas d’outil pour modifier la fiche d’un bien : elle se corrige dans Nomad. Les critères de recherche font partie de la fiche client : ils se lisent et se changent avec elle.

**Les écritures sont réelles.** Dès que l’assistant appelle un outil qui écrit, l’action est faite. Nomad signale à l’assistant chaque outil qui écrit ; c’est votre assistant, selon ses réglages, qui vous demande une confirmation.

**Les outils du site et du domaine dépendent du droit de l’accès.** Ils ne sont visibles que pour une clé ou une connexion créée après leur mise en service. Un accès plus ancien ne les reçoit pas : créez une nouvelle clé, ou déconnectez puis reconnectez l’assistant.

## Ce qu’on lui demande

- « Liste mes 10 derniers clients. »
- « Fais-moi le point sur la semaine : demandes à traiter, visites, tâches en retard. »
- « Comment je fais signer un mandat dans Nomad ? »
- « Crée le client Marie Dupont, marie@example.com, budget 300 000 à 450 000 €, Paris 11e. »
- « Crée le bien IA-001 : appartement 3 pièces de 52 m² en copropriété, 12 rue Exemple, 75011 Paris, 450 000 €, prix minimum 430 000 €, honoraires 4 %, mandat simple. »
- « Crée une demande pour Marie Dupont sur le bien IA-001, puis ajoute une visite demain à 14 h 30. »
- « Passe la demande 789 au statut visité et ajoute une note : intéressée, rappeler vendredi. »
- « Importe les clients de ce fichier CSV : fais d’abord un essai et montre-moi les lignes en erreur. »
- « Crée une page d’accueil pour l’agence avec nos annonces, publie-la et branche-la sur mon-agence.fr. »

## Importer une liste

Pour reprendre un fichier de clients ou de biens (export d’un autre logiciel, tableur), l’assistant importe jusqu’à 200 lignes par appel, depuis un CSV ou un tableau. Chaque ligne passe les mêmes contrôles que `creer_client` ou `creer_bien`.

```mermaid
flowchart LR
    A["Votre fichier<br/>CSV ou tableau"] --> B["Essai<br/>essai: true"]
    B --> C{"Bilan<br/>ligne par ligne"}
    C -->|"Des erreurs"| D["Corriger<br/>le fichier"]
    D --> B
    C -->|"Vous validez"| E["Import réel<br/>essai: false"]
    E --> F["Fiches créées<br/>dans Nomad"]
```

- **Essai d’abord.** Par défaut, rien n’est écrit. L’outil renvoie le bilan ligne par ligne : créé, mis à jour, ignoré, ou erreur avec sa raison. L’import réel se lance avec `essai: false`.
- **En-têtes.** Les noms des champs de l’API, ou des en-têtes courants en français : `prenom`, `nom`, `telephone`, `ville`, `code_postal`, `prix`, `surface`, `pieces`… Le séparateur `;`, `,` ou tabulation est détecté.
- **Téléphones.** Dans un import de clients, un numéro français `06 00 00 00 00` est converti en `+33600000000`.
- **Valeurs.** Un nombre s’écrit sans espace ni symbole, avec un point pour les décimales (`450000`, `52.5`). Vrai ou faux s’écrit `true` ou `false`. `oui`, `450 000` ou `52,5` donnent une erreur sur la ligne. Une colonne dont l’en-tête n’est pas reconnu est ignorée. Exception : dans un import de clients, une colonne `id` ou `user_id` remplie fait refuser la ligne. Retirez-la du fichier.
- **Doublons.** Pour les clients, `doublons: "ignorer"` (par défaut) ou `"mettre_a_jour"`. Un bien déjà présent, avec la même référence, est toujours ignoré, jamais modifié.

## Le guide et le point d’activité

`guide_nomad` explique Nomad à l’assistant, un sujet par appel :

| Sujet | Titre |
|---|---|
| `connecteur` | Le connecteur : le secrétariat de l’agent |
| `biens` | Les biens (menu Ventes) |
| `clients` | Les clients (menu Contacts) |
| `demandes` | Les demandes (menu Demandes) |
| `evenements` | Notes, tâches, visites et agenda |
| `messages` | Fiches, e-mails, WhatsApp et SMS : dans Nomad |
| `mandats-offres` | Mandats, offres et bons de visite : dans Nomad |
| `site` | Le site de l’agence |
| `imports` | Importer des listes de clients ou de biens |
| `activite` | Faire le point sur l’activité |

`point_activite` résume les derniers jours (7 par défaut, 90 au plus) et l’agenda à venir (7 jours par défaut, 31 au plus) :

| Partie | Contenu |
|---|---|
| `biens` | Biens en commercialisation, nouveaux biens, répartition par statut |
| `clients` | Clients actifs et nouveaux clients |
| `periode` | Nombre de jours retenus, pour le passé et pour l’agenda |
| `demandes` | Demandes ouvertes, nouvelles, par statut, et les 10 plus anciennes demandes encore au statut Nouveau |
| `echanges` | Fiches envoyées, consultations, visites, bons de visite, offres signées |
| `agenda` | 30 événements à venir au plus, et les 10 tâches en retard les plus anciennes |
| `emails_refuses` | E-mails refusés, avec les derniers cas |

## Pour les développeurs

Le serveur fonctionne sans session : chaque requête `POST` porte un message JSON-RPC, ou un lot de 1 à 50 messages. Les méthodes prises en charge sont `initialize`, `ping`, `tools/list` et `tools/call`. Les versions du protocole acceptées sont `2025-11-25`, `2025-06-18`, `2025-03-26` et `2024-11-05`.

```bash
curl -X POST https://mcp.nomad.immo \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

```bash
curl -X POST https://mcp.nomad.immo \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": { "name": "lister_clients", "arguments": { "limit": 5 } }
  }'
```

Le résultat d’un outil est un texte, le plus souvent du JSON :

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [{ "type": "text", "text": "[ { \"id\": 456, \"client_user\": { … } } ]" }],
    "isError": false
  }
}
```

Quand un outil refuse une demande, `isError` vaut `true` et le texte explique ce qui manque, pour que l’assistant corrige. Un outil de fiche (`lister_…`, `lire_…`, `creer_…`, `modifier_…`) refuse un champ inconnu, avec la liste des champs acceptés ; les autres outils l’ignorent.

Chaque outil de fiche rejoue la route correspondante de l’[API de gestion](api-gestion.md) : mêmes contrôles, même isolement par agence.

```mermaid
sequenceDiagram
    participant V as Vous
    participant A as Assistant IA
    participant M as Serveur MCP
    participant G as API de gestion
    V->>A: « Crée le client Marie Dupont »
    A->>M: tools/call creer_client
    M->>G: POST /clients, avec le même accès
    G-->>M: 201 et la fiche créée
    M-->>A: Résultat de l'outil
    A-->>V: « C'est fait dans Nomad »
```

Sans accès valide, le serveur répond `401` et indique où se connecter, dans l’en-tête `WWW-Authenticate` : voir [Connexion et clés](authentification.md). Un accès est limité à 300 messages JSON-RPC par minute : chaque message d’un lot compte pour un. Au-delà, toute la requête est refusée (`429`, avec l’en-tête `Retry-After` en secondes). Le serveur s’appelle de serveur à serveur, ou depuis une application installée. Il ne renvoie pas d’en-têtes CORS : le JavaScript d’une page web ne peut pas l’appeler depuis un navigateur. Une requête dont l’en-tête `Origin` désigne un autre site que `localhost`, nomad.immo ou celui d’un assistant pris en charge reçoit `403`.

## Sécurité

- **Une seule agence.** L’accès est lié à l’agence qui l’a autorisé. Un identifiant d’agence envoyé par l’assistant est ignoré.
- **Aucun envoi.** Le connecteur n’a aucun outil qui écrit à un client. Fiches, e-mails, WhatsApp et SMS partent de Nomad, par l’agent. Un seul message peut suivre un appel : si l’agent a déjà envoyé au client l’invitation à une visite, déplacer cette visite fait partir l’invitation mise à jour, comme dans Nomad.
- **Aucune suppression** de bien, de client, de demande ni d’événement. Seuls les fichiers du site peuvent être remplacés ou retirés.
- **Le code d’une demande ne sort pas.** Le code court qui désigne une demande dans l’espace du client n’est jamais transmis à un assistant.
- **Tout est au nom de celui qui a autorisé.** Les fiches créées lui sont attribuées dans Nomad, et les tâches et visites rejoignent son agenda.
- **Autorisation par le directeur.** Seul un membre qui a les droits de directeur peut connecter un assistant.
- **Révocation immédiate.** Chaque connexion apparaît comme une clé dans [Paramètres → Agence → Clés API](https://nomad.immo/admin/parametre#agence) ; **Révoquer** coupe l’accès tout de suite.

## Données et confidentialité

Les données renvoyées par les outils sont transmises à l’assistant que vous avez choisi, qui les traite selon sa propre politique de confidentialité. Nomad ne reçoit pas vos conversations : seulement les demandes d’outils et leurs paramètres. Détails dans la [politique de confidentialité de Nomad, article 15](https://nomad.immo/confidentialite#assistants-ia).

Une version de cette page pensée pour l’agent, pas pour le développeur, est en ligne sur [mcp.nomad.immo/docs](https://mcp.nomad.immo/docs).
