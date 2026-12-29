# Erreurs et limites

## La forme d’une erreur

L’API ouverte et l’API de gestion répondent en JSON, avec un message en français :

```json
{ "error": "Un client avec cet email ou ce téléphone existe déjà dans cette agence." }
```

Le message nomme le champ en cause ou la règle qui bloque : il est fait pour être lu, par vous ou par un assistant qui corrige sa demande. Le serveur MCP, lui, répond en JSON-RPC (voir plus bas).

Une exception : au-delà de 10 requêtes par seconde, c’est le serveur web qui répond `429`, avec une page HTML et non du JSON. Contrôlez le code HTTP avant de lire le corps. Dans un navigateur, depuis un autre site, cette réponse n’est pas lisible : `fetch()` échoue sans donner le code.

## API de gestion

| Code | Cas | Exemple de message |
|---|---|---|
| `400` | JSON invalide | `JSON invalide.` |
| `400` | Champ manquant, valeur refusée, doublon | `Le prix est obligatoire.` · `Cette référence de propriété existe déjà.` · `Une demande existe déjà pour ce bien et ce client.` |
| `400` | Création qui désigne une fiche absente de l’agence | `Bien introuvable dans cette agence.` · `Demande introuvable dans cette agence.` · `Le bien et le client doivent appartenir à cette agence.` |
| `400` | Valeur au mauvais format (un prix à virgule, une date impossible) | `Le prix doit être un nombre entier.` · `La date de naissance n’existe pas dans le calendrier.` · `Une valeur n’a pas le format attendu (nombre, date ou choix).` |
| `401` | Clé absente, inconnue ou révoquée | `Clé API invalide ou révoquée.` |
| `403` | Modification d’un bien avec la connexion d’un assistant | `Un assistant ne modifie pas la fiche d’un bien : elle se modifie dans Nomad, menu Ventes.` |
| `404` | Ressource inconnue | `Ressource API inconnue.` |
| `404` | Lecture ou modification d’une fiche absente de cette agence | `Ressource introuvable dans cette agence.` · `Client introuvable dans cette agence.` |
| `413` | Corps de plus de 1 Mo (`POST`, `PATCH`) | `Requête trop volumineuse.` |
| `429` | Plus de 10 requêtes par seconde | Page HTML du serveur web |
| `500` | Lecture impossible | `Impossible de consulter cette ressource.` |
| `500` | Enregistrement impossible, sans que la donnée envoyée soit en cause | `Impossible de créer cette ressource.` · `Impossible de modifier cette ressource.` |
| `503` | Contrôle de la clé impossible pour l’instant | `Service API temporairement indisponible.` |

Une fiche qui appartient à une autre agence est traitée comme une fiche qui n’existe pas. Une création refusée répond `400`, avec sa raison, même quand elle désigne un bien ou un client introuvable. Une modification répond `404` quand la fiche à modifier est absente de l’agence, et `400` pour toute autre donnée refusée. Une panne du service répond `500`, sans détail technique : aucun message de la base de données n’est renvoyé.

## API ouverte

| Code | Cas | Message |
|---|---|---|
| `400` | Corps JSON invalide | `Corps JSON invalide` |
| `400` | Demande de contact incomplète, ou champ trop long | `Téléphone ou email requis` · `Le message est requis` · `Les informations envoyées sont invalides.` |
| `403` | Connexion bloquée sur le site de cette agence, après 3 demandes ou plus dans une rafale | `Les demandes depuis cette connexion sont suspendues. Contactez l'agence par téléphone.` |
| `404` | Agence inconnue | `Agence introuvable` |
| `404` | Bien absent ou non publié | `Bien publié introuvable` · `Propriété introuvable` |
| `429` | Plus de 10 demandes de contact en une heure, pour ce bien et cette adresse IP | `Trop de demandes envoyées depuis cette connexion, veuillez réessayer plus tard.`, avec `retryAfter` en secondes |
| `429` | Plus de 10 demandes de contact en une minute sur le site de l’agence, toutes connexions confondues | `Trop de demandes en ce moment sur ce site. Réessayez dans une minute, ou contactez l'agence par téléphone.`, avec l’en-tête `Retry-After: 60` |
| `429` | Plus de 10 requêtes par seconde | Page HTML du serveur web |
| `500` | Erreur pendant le traitement d’une demande de contact, qui peut déjà être enregistrée | `Votre message n'a pas pu être envoyé. Réessayez dans quelques instants.` |

## Serveur MCP

Le serveur répond en JSON-RPC. Il distingue deux sortes d’échec :

- **L’outil refuse la demande** (champ manquant, valeur invalide, fiche introuvable) : la réponse est un résultat normal, avec `isError: true` et le message. L’assistant peut corriger et recommencer.
- **La requête elle-même est fautive** : la réponse est une erreur JSON-RPC.

| Code HTTP | Code JSON-RPC | Cas |
|---|---|---|
| `200` | `-32600` | Message mal formé (dans un lot, les autres messages sont traités) |
| `200` | `-32601` | Méthode non prise en charge |
| `200` | `-32602` | Outil inconnu |
| `400` | `-32700` | JSON invalide |
| `400` | `-32600` | Lot vide ou de plus de 50 messages, ou en-tête `MCP-Protocol-Version` inconnu sur une requête sans `initialize` |
| `401` | `-32001` | Accès absent, invalide, expiré ou révoqué |
| `403` | `-32600` | En-tête `Origin` d’un autre site que `localhost`, nomad.immo ou celui d’un assistant pris en charge |
| `413` | | Corps de plus de 2 Mo : la réponse est une page HTML du serveur web, pas du JSON-RPC |
| `429` | `-32000` | Plus de 300 messages JSON-RPC en une minute, avec l’en-tête `Retry-After` |
| `503` | `-32603` | Contrôle de l’accès impossible pour l’instant |

Une notification (message sans `id`) reçoit `202`, sans corps. `GET` et `DELETE` reçoivent `405`, avec `Allow: POST` : le serveur ne tient pas de session. Un navigateur qui ouvre l’adresse reçoit une page d’explication. Dans `initialize`, une version du protocole inconnue n’est pas une erreur : le serveur répond avec la version `2025-11-25`.

## Limites

| Sujet | Limite |
|---|---|
| Toute adresse `https://nomad.immo/api/…` | 10 requêtes par seconde et par adresse IP, avec une tolérance de 20 requêtes d’un coup |
| Liste de l’API de gestion | 50 éléments par défaut, 100 au plus (`limit`), sans page suivante |
| Corps d’une requête de l’API de gestion | 1 Mo |
| Textes longs (`description`, `designation`, `special_clauses`, notes) | 20 000 caractères (`requirements` : 10 000) |
| Objets libres (`spec`, `price_detail`, `client_user`) | 50 000 caractères une fois en JSON |
| Listes de textes (`locations`, `tags`…) | 200 éléments de 2 000 caractères au plus par envoi ; les 50 premiers sont gardés, sans vides ni doublons |
| Serveur MCP | 300 messages JSON-RPC par minute et par accès |
| Lot JSON-RPC | 1 à 50 messages |
| Import | 200 lignes par appel |
| Demande de contact de l’API ouverte | 10 par heure, par adresse IP et par bien ; 10 par minute sur le site d’une agence, toutes connexions confondues |
| Cache de l’API ouverte | 5 minutes au plus |
| Appel au serveur MCP | 2 Mo pour le corps entier de la requête, lot compris. Au-delà : `413` |
| Site hébergé | 20 Mo et 200 fichiers par site, un domaine par agence. Par fichier : un peu moins de 2 Mo pour un texte, 1,5 Mo environ pour une image ou une police, envoyée en `base64` (limite d’un appel) |
| Jeton d’accès OAuth | 1 heure |
| Jeton de renouvellement OAuth | 90 jours, redonné à chaque renouvellement |

## Quand ça ne marche pas

| Ce que vous voyez | Ce qu’il faut regarder |
|---|---|
| `401` avec une clé que vous venez de copier | La clé est-elle entière ? Elle commence par `nomad_ag_`. L’en-tête est-il `Authorization: Bearer …` ? |
| `401` du jour au lendemain | La clé a pu être révoquée. Ou le compte qui l’a créée a été désactivé, a quitté l’agence ou n’a plus les droits de directeur : c’est le cas des membres qui ne sont pas directeurs, le jour où l’agence prend un abonnement. |
| `429` avec une page HTML | Plus de 10 requêtes par seconde : espacez vos appels. |
| L’assistant ne voit pas les outils du site | L’accès est plus ancien que ces outils : créez une nouvelle clé, ou reconnectez l’assistant. |
| Un bien n’apparaît pas dans l’API ouverte | Est-il diffusé sur le canal « Site de l’agence » (menu Publications) ? Attendez 5 minutes de cache. |
| `Le téléphone doit inclure son indicatif international (ex. +33600000000).` | Écrivez `+33600000000`, pas `06 00 00 00 00`. Seul l’import de clients convertit les numéros français. |
| Une valeur enregistrée sans erreur, mais que Nomad n’affiche pas | `status`, `mandate_type` et `advertising_type` d’un bien ne sont pas contrôlés : vérifiez l’orthographe exacte, accents et apostrophe droite compris. |
| `site_publier` répond `413` | L’appel dépasse 2 Mo : publiez moins de fichiers à la fois, et réduisez les images à 1,5 Mo au plus. |
| Le domaine du site ne s’active pas | Demandez `domaine_verifier` : il dit ce qui manque (enregistrement DNS, ou fichier `index.html`). |
| Les demandes de contact d’un site répondent `429` | Trop de demandes sur ce site dans la minute, ou plus de 10 dans l’heure pour ce bien et cette connexion : attendez le délai indiqué (`Retry-After` ou `retryAfter`). |
| Les demandes de contact d’un site répondent `403` | La connexion a été bloquée après des envois en rafale : écrivez à support@nomad.immo. |

Une question ou un problème : [support@nomad.immo](mailto:support@nomad.immo).
