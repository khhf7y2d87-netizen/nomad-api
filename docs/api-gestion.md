# API de gestion

L’API de gestion sert aux **scripts et aux outils** de l’agence : reprendre un fichier de clients, alimenter un tableau de bord, relier Nomad à un autre logiciel. Elle lit, crée et modifie les biens, les clients, leurs critères de recherche, les demandes et leurs événements.

```
https://nomad.immo/api/agency/v1
```

Chaque requête porte la clé de l’agence :

```
Authorization: Bearer nomad_ag_…
```

La clé se crée dans Nomad, par le directeur de l’agence : [Paramètres → Agence → API de gestion](https://nomad.immo/admin/parametre#agence). Voir [Connexion et clés](authentification.md).

Tout ce que l’API crée (bien, client, demande, événement) est attribué, dans Nomad, au compte qui a créé la clé. Aucun champ ne permet de désigner un autre membre de l’agence.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/modele-sombre.svg">
    <img src="../images/modele-clair.svg" alt="Un bien et un client reliés par une demande ; le bien et la demande ont leurs événements, le client a ses critères de recherche" width="100%">
  </picture>
</p>

## Les ressources

| Ressource | Adresse | Lire | Créer | Modifier |
|---|---|---|---|---|
| Biens | `/properties` | `GET` | `POST` | `PATCH /{id}` |
| Clients | `/clients` | `GET` | `POST` | `PATCH /{id}` |
| Critères de recherche | `/search-criteria` | `GET` | `POST` | `PATCH /{client_id}` |
| Demandes | `/orders` | `GET` | `POST` | `PATCH /{id}` |
| Événements d’une demande | `/order-events` | `GET` | `POST` | `PATCH /{id}` |
| Événements d’un bien | `/property-events` | `GET` | `POST` | `PATCH /{id}` |

Il n’y a **aucune route `DELETE`**.

## Quatre gestes

| Geste | Requête | Réponse |
|---|---|---|
| Lister | `GET /{ressource}?limit=50` | `200` et `{ "data": [ … ] }` |
| Lire | `GET /{ressource}/{id}` | `200` et `{ "data": { … } }` |
| Créer | `POST /{ressource}` avec un objet JSON | `201` et `{ "data": { … } }` |
| Modifier | `PATCH /{ressource}/{id}` avec les seuls champs à changer | `200` et `{ "data": { … } }` |

- `limit` va de 1 à 100 et vaut 50 par défaut. Les listes commencent par les dernières fiches modifiées. Les événements sont triés par date d’événement, de la plus tardive à la plus ancienne : les tâches et les visites à venir sortent en premier.
- **Il n’y a ni page suivante ni filtre.** Une liste donne au plus 100 éléments. Au-delà, une fiche se lit par son identifiant (`GET /{ressource}/{id}`) : gardez les `id` que l’API renvoie à la création.
- Une réponse contient **la fiche entière**, telle que Nomad l’enregistre : les champs décrits ici, plus des champs de suivi (`id`, `created_at`, `updated_at`…). Les nombres à virgule (surfaces) reviennent en texte (`"52.00"`).
- Un champ inconnu est ignoré. En modification, **n’envoyez que les champs à changer** : une fiche lue par `GET` ne se renvoie pas telle quelle (voir chaque ressource).
- Un nombre s’écrit en nombre ou en texte (`450000` ou `"450000"`, sans espace ni symbole), un booléen en `true` / `false`. Une date s’écrit `AAAA-MM-JJ`, une heure `HH:MM`, à l’heure de Paris.
- Une erreur renvoie `{ "error": "…" }` : voir [Erreurs et limites](erreurs-et-limites.md).

Pour vérifier une clé et lire la présentation de l’API :

```bash
curl -H "Authorization: Bearer $NOMAD_CLE" https://nomad.immo/api/agency/v1
```

## Biens

`/properties`

```bash
curl -X POST https://nomad.immo/api/agency/v1/properties \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{
    "reference": "IA-001",
    "type": "Appartement",
    "address": "12 rue Exemple",
    "postal_code": "75011",
    "city": "Paris",
    "price": 450000,
    "total_area": 52,
    "rooms": 3,
    "copropriete": true,
    "mandate_type": "Mandat simple",
    "min_budget": 430000,
    "commission": 4,
    "commission_type": "percentage",
    "commission_payable_by": "seller"
  }'
```

**Obligatoires à la création**

| Champ | Règle |
|---|---|
| `reference` | Référence du bien, 100 caractères au plus. Elle est unique dans tout Nomad, toutes agences confondues : choisissez un préfixe qui vous est propre. Deux références courtes qui ne diffèrent que par la casse, les accents ou la ponctuation (`IA 001`, `ia-001`) comptent pour la même. Une référence déjà utilisée est refusée |
| `type` | `Appartement`, `Maison`, `Terrain`, `Commerce`, `Bureaux`, `Immeuble`, `Parking`, `Bateau`, `Hôtel particulier` ou `Autre` |
| `type_other` | Type en clair, obligatoire si `type` vaut `Autre` |
| `address`, `postal_code`, `city` | Adresse du bien |
| `price` | Prix en euros, ou loyer pour une location. Nombre entier strictement positif, sans centimes |
| `total_area` | Surface totale pondérée en m². Strictement positive |
| `rooms` | Nombre de pièces, entier d’au moins 1 |
| `copropriete` | `true` ou `false` |
| `mandate_type` | Type de mandat, à écrire exactement : `Prise d'information simple` (avec une apostrophe droite), `Mandat simple`, `Mandat exclusif`, `Mandat semi-exclusif` ou `Délégation de mandat` |
| `min_budget` | Prix minimum en euros, nombre entier. Obligatoire, sauf pour une location (`location`, `location_courte`) ou un viager |
| `commission` | Honoraires, strictement positifs. Obligatoires, sauf pour une location (`location`, `location_courte`) |

**Facultatifs**

| Champ | Règle |
|---|---|
| `transaction_type` | `vente` (par défaut), `location`, `location_courte`, `programme_neuf` ou `viager` |
| `commission_type` | `percentage` (par défaut) : `commission` est en %. `absolute` : en euros |
| `commission_payable_by` | `seller` (vendeur, par défaut) ou `buyer` (acquéreur) |
| `living_area` | Surface habitable en m² |
| `bedrooms`, `bathrooms`, `shower_rooms` | Chambres, salles de bain, salles d’eau. Entiers, 0 accepté |
| `floor`, `total_floors` | Étage (0 pour le rez-de-chaussée, pas de valeur négative) et nombre d’étages |
| `has_elevator`, `is_rented` | Ascenseur, bien loué |
| `status` | Statut du bien, `Nouveau` par défaut : `Nouveau`, `Prospection`, `En vente`, `Présentation aux clients`, `Mandat simple`, `Mandat exclusif`, `Intercabinet`, `Sous-offre`, `Sous-compromis`, `À louer`, `En location`, `Vendu` ou `Archivé` |
| `designation` | Désignation du bien, telle qu’elle figure au mandat |
| `description` | Texte de l’annonce |
| `special_clauses` | Clauses particulières du mandat |
| `advertising_type` | Diffusion prévue au mandat, `libre` par défaut |
| `locations` | Secteurs du bien, en liste de textes |
| `spec` | Autres caractéristiques, en objet JSON, telles qu’une lecture les renvoie |

> [!IMPORTANT]
> `status`, `mandate_type` et `advertising_type` sont des textes libres : l’API ne les compare à aucune liste. Écrivez la valeur à la lettre, accents et majuscules compris : une faute est enregistrée sans erreur, et Nomad ne la reconnaîtra pas. Une lecture peut renvoyer d’autres libellés, saisis dans Nomad.

**À la lecture**, la fiche d’un bien contient aussi :

- les honoraires dans `price_detail` (`commission_value` et `commission_type`), et non dans `commission` ;
- les adresses des photos dans `images` ;
- les coordonnées des propriétaires (`contacts`) et les informations d’accès au bien (`access_information`) : ne recopiez pas la fiche telle quelle dans un outil ouvert à d’autres.

Les photos se déposent dans Nomad. Publier un bien sur le site ou sur les portails se fait aussi dans Nomad, menu Publications.

### Modifier un bien

`PATCH /properties/{id}` change les champs fournis. Trois précautions :

- `spec`, `locations` et `images` se remplacent en entier. Ne renvoyez pas `images` : la liste envoyée remplacerait les photos du bien.
- Modifier `commission` réécrit tout `price_detail`. Envoyez toujours `commission_type` avec `commission`, sinon il repasse à `percentage`. Pour un viager ou une location, dont `price_detail` porte d’autres valeurs (rente, dépôt de garantie, frais), modifiez plutôt les honoraires dans Nomad. `commission_type` envoyé seul ne change rien.
- Cette modification est réservée aux clés d’agence. Avec la connexion OAuth d’un assistant IA, elle est refusée (`403`), parce qu’un assistant crée et consulte les biens sans modifier leur fiche.

## Clients

`/clients`

```bash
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

Un client a besoin d’**un e-mail ou d’un téléphone**. Le téléphone s’écrit au format international, avec son indicatif (`+33600000000`). Un client déjà présent dans l’agence, avec le même e-mail ou le même téléphone, est refusé.

À la création, Nomad met les coordonnées en forme, puis relie le client à son compte Nomad s’il en a déjà un, ou crée ce compte.

**Identité et coordonnées**

| Champ | Règle |
|---|---|
| `first_name`, `last_name` | Prénom et nom |
| `email` | Adresse e-mail valide |
| `phone` | Téléphone international avec indicatif |
| `gender` | Civilité : `M.` ou `Mme` |
| `address` | Adresse postale |
| `profession` | Profession |
| `birth_date` | Date de naissance, `AAAA-MM-JJ` |
| `contact_type` | `Particulier`, `Professionnel`, `Marchand de bien`, `Foncière` ou `Promoteur` |
| `communication_preference` | Préférences de contact notées dans la fiche : `email`, `whatsapp`, `telephone` |
| `imessage` | Le client reçoit les iMessage : `true`, `false`, ou absent si on ne sait pas |

Ces champs s’envoient à plat, comme dans l’exemple, ou regroupés dans un objet `client_user`, mais pas les deux : si `client_user` est présent, les champs d’identité à plat sont ignorés. Une lecture les renvoie dans `client_user`.

L’API ne compare `gender`, `birth_date` et `contact_type` à aucune liste : respectez les valeurs du tableau. Une autre valeur est le plus souvent enregistrée telle quelle. Exception : à la création d’un client qui n’a pas encore de compte Nomad, une `birth_date` qui n’est pas une date `AAAA-MM-JJ` est refusée (`400`, message technique).

**Critères de recherche**

| Champ | Règle |
|---|---|
| `budget_min`, `budget_max` | Budget en euros, nombres entiers. Envoyés ensemble, le minimum ne dépasse pas le maximum |
| `locations` | Villes ou secteurs recherchés |
| `preferred_areas` | Quartiers préférés |
| `property_type_wanted` | Types de bien recherchés, par exemple `Appartement` ou `Maison` |
| `min_rooms`, `max_rooms` | Nombre de pièces. Même règle : le minimum ne dépasse pas le maximum |
| `min_bedrooms` | Nombre minimum de chambres, entier |
| `min_area`, `max_area` | Surface en m². Même règle |
| `has_elevator`, `has_parking`, `has_balcony`, `has_terrace`, `has_garden` | Souhaits du client |
| `requirements` | Autres exigences, en texte de 10 000 caractères au plus |
| `tags` | Étiquettes de la fiche client |

À la lecture, `property_type_wanted` revient en texte JSON (`"[\"Appartement\",\"Maison\"]"`), à décoder, et `min_rooms`, `max_rooms`, `min_area`, `max_area` reviennent en texte (`"3"`).

### Modifier un client

`PATCH /clients/{id}` accepte les mêmes champs, plus `status` (`active` ou `inactive`). Envoyer `null` efface une valeur, sauf `status`. Un client garde toujours un e-mail ou un téléphone.

- **Ne renvoyez pas la fiche lue telle quelle.** L’objet `client_user` relu contient `id`, le compte Nomad du client, que l’API refuse : envoyez les champs à plat, ou `client_user` sans son `id`. Envoyez `property_type_wanted` en liste.
- Le refus des doublons ne joue qu’à la création : en modification, l’API ne vérifie pas que l’e-mail ou le téléphone est libre dans l’agence.
- Un minimum envoyé seul n’est pas comparé au maximum déjà enregistré.

## Critères de recherche

`/search-criteria`

Les critères font partie de la fiche du client : cette ressource en donne une vue resserrée, pratique pour un rapprochement avec des annonces.

```bash
# Les critères du client 456
curl -H "Authorization: Bearer $NOMAD_CLE" \
  https://nomad.immo/api/agency/v1/search-criteria/456

# Les changer
curl -X PATCH https://nomad.immo/api/agency/v1/search-criteria/456 \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{ "budget_max": 480000, "has_balcony": true }'
```

L’identifiant est celui du client. `POST /search-criteria` fait la même chose en donnant `client_id` dans le corps : il répond `201`, et `400` si le client n’est pas dans l’agence. La réponse contient `client_id`, les critères, `tags` et `updated_at`.

## Demandes

`/orders`

Une demande, c’est un bien de l’agence présenté à un client. Il ne peut y en avoir qu’une par bien et par client.

```bash
curl -X POST https://nomad.immo/api/agency/v1/orders \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{ "property_id": 123, "client_id": 456 }'
```

| Champ | Règle |
|---|---|
| `property_id` | Bien présenté. Obligatoire à la création, il appartient à l’agence |
| `client_id` | Client à qui il est présenté. Obligatoire à la création, il appartient à l’agence |
| `status` | Statut, `new` par défaut |
| `notes` | Notes de la demande. À la modification seulement |

Créer une demande n’envoie rien au client. Elle apparaît en revanche dans son espace client, avec le bien : il la voit s’il s’y connecte. `PATCH /orders/{id}` change `status` ou `notes`.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/statuts-demande-sombre.svg">
    <img src="../images/statuts-demande-clair.svg" alt="Les statuts d’une demande : Nouveau, Présenté, Consulté, Visite à organiser, Visite programmée, Visité, Intéressé, Offre en cours, Offre acceptée, Terminé ; et à part Pas intéressé et Intercabinet" width="100%">
  </picture>
</p>

| Statut | Code |
|---|---|
| Nouveau | `new` |
| Présenté | `presented` |
| Consulté | `consulted` |
| Visite à organiser | `visit_to_organize` |
| Visite programmée | `visit_scheduled` |
| Visité | `visited` |
| Intéressé | `interested` |
| Offre en cours | `offer_in_progress` |
| Offre acceptée | `offer_accepted` |
| Terminé | `completed` |
| Pas intéressé | `not_interested` |
| Intercabinet | `intercabinet` |

Sept anciens codes restent acceptés et peuvent revenir en lecture : `incorrect_phone`, `wa_sent`, `contact_taken`, `pending`, `confirmed`, `cancelled`, `in_progress`. Ne les écrivez pas : Nomad affiche `pending`, `contact_taken` et `wa_sent` comme « Présenté », `cancelled` comme « Pas intéressé », et les trois autres sans libellé. Tout autre code est refusé.

> [!IMPORTANT]
> La fiche d’une demande contient `access_token`, le code court de la demande. Seul, il n’ouvre rien : la page d’une demande, dans l’espace client, exige que le client soit connecté. Ne le publiez pas pour autant. Le serveur MCP ne le transmet jamais à un assistant.

## Événements d’une demande

`/order-events`

```bash
curl -X POST https://nomad.immo/api/agency/v1/order-events \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": 789,
    "type": "visit",
    "event_date": "2027-01-14",
    "event_time": "14:30",
    "description": "Visite avec Marie Dupont"
  }'
```

| Champ | Règle |
|---|---|
| `order_id` | Demande concernée. Obligatoire à la création |
| `type` | `note`, `task` (tâche) ou `visit` (visite). Obligatoire à la création |
| `event_date` | Date. Obligatoire pour une tâche ou une visite ; aujourd’hui par défaut pour une note |
| `event_time` | Heure. Obligatoire pour une tâche ou une visite |
| `description` | Texte de l’événement |
| `status` | `pending` (à faire), `completed` (fait) ou `cancelled` (annulé). Par défaut : `pending` pour une tâche ou une visite, `completed` pour une note |

- **`scheduled` en lecture.** Une tâche ou une visite créée dans Nomad porte le statut `scheduled` (à faire, elle aussi). L’API le renvoie, mais le refuse en écriture : avant de renvoyer un événement lu, retirez `status` ou remplacez `scheduled` par `pending`.
- **À la modification, n’envoyez `type` que pour le changer.** S’il vaut `task` ou `visit`, `event_date` et `event_time` doivent l’accompagner, même si l’événement les a déjà.
- **Agenda.** Une tâche ou une visite rejoint l’agenda du compte qui a créé la clé : c’est lui qui reçoit le rappel.
- **Invitation déjà envoyée.** Si l’agent a envoyé au client, depuis Nomad, l’invitation à une visite, changer ensuite la date ou l’heure de cette visite, par l’API comme dans Nomad, fait partir vers le client l’invitation mise à jour. Changer l’adresse du bien (`PATCH /properties/{id}`) a le même effet pour ses visites à venir.

L’API crée et modifie **les notes, les tâches et les visites**. Les autres événements d’une demande (création, envois, consultations, offres, signatures, fin de commercialisation) sont écrits par Nomad : ils se lisent, mais ne se créent pas et ne se modifient pas par l’API.

## Événements d’un bien

`/property-events`

```bash
curl -X POST https://nomad.immo/api/agency/v1/property-events \
  -H "Authorization: Bearer $NOMAD_CLE" \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": 123,
    "type": "task",
    "event_date": "2027-01-12",
    "event_time": "10:00",
    "description": "Refaire les photos"
  }'
```

| Champ | Règle |
|---|---|
| `property_id` | Bien concerné. Obligatoire à la création |
| `type` | `note`, `task` (tâche) ou `visit` (visite avec un propriétaire du bien). Obligatoire à la création |
| `client_id` | Propriétaire du bien : un client déjà inscrit dans les contacts du bien, dans Nomad. Facultatif pour une note ou une tâche, obligatoire pour une visite |
| `event_date` | Date. Obligatoire pour une tâche ou une visite ; aujourd’hui par défaut pour une note |
| `event_time` | Heure. Obligatoire pour une tâche ou une visite |
| `description` | Texte de l’événement |
| `status` | `scheduled` (prévu), `completed` (fait) ou `cancelled` (annulé). Par défaut : `scheduled` pour une tâche ou une visite, `completed` pour une note |

- **Agenda.** Une tâche ou une visite rejoint l’agenda du compte qui a créé la clé.
- **Visite.** `client_id` est exigé à la création comme à la modification : une visite enregistrée sans propriétaire (Nomad le permet) ne se modifie qu’en donnant `client_id`. Un bien créé par l’API n’a pas encore de contact : ajoutez le propriétaire dans Nomad avant d’y poser une visite.
- **À la modification, n’envoyez `type` que pour le changer** : s’il vaut `task` ou `visit`, `event_date` et `event_time` doivent l’accompagner.

Une lecture renvoie aussi les événements que Nomad a écrits ou que d’anciens écrans ont créés : `call`, `email`, `appointment`, `estimation`, `follow_up`, `price_change`, `offer`, `message`, `commercialization_end`. Ils se lisent, mais ne se modifient pas par l’API. Les événements de mandat et de signature d’un bien ne sont pas renvoyés : ils n’apparaissent pas dans la liste, et leur lecture par identifiant répond `404`.

## Ce que l’API ne fait pas

- **Supprimer** un bien, un client, une demande ou un événement.
- **Chercher ou filtrer** : pas de recherche par e-mail, par référence, par bien ou par demande, et pas de page suivante.
- **Attribuer** une fiche à un autre membre de l’agence que celui qui a créé la clé.
- **Envoyer** un e-mail, une fiche, un WhatsApp ou un SMS à un client. Seul cas où un message part à la suite d’un appel : la mise à jour d’une invitation de visite que l’agent avait déjà envoyée (voir [Événements d’une demande](#événements-dune-demande)).
- **Produire un document contractuel** : mandats, offres signées, bons de visite et signatures passent par les parcours de Nomad.
- **Publier** un bien sur le site ou sur les portails : cela se fait dans Nomad, menu Publications.
- **Gérer les membres et les paramètres** de l’agence.

## Exemples complets

- [`exemples/gestion.sh`](../exemples/gestion.sh) : les gestes de base avec `curl`.
- [`exemples/gestion.mjs`](../exemples/gestion.mjs) : un client, une demande et une visite, en JavaScript (Node 18 ou plus).
- [`exemples/gestion.py`](../exemples/gestion.py) : la même chose en Python, sans dépendance.
