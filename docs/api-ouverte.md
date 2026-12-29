# API ouverte

L’API ouverte sert au **site de l’agence** : elle donne les annonces publiées et l’équipe, et reçoit les demandes de contact. Elle ne demande **aucune clé**, parce qu’elle ne renvoie que ce que le site de l’agence montre déjà à tout le monde.

```
https://nomad.immo/api/agencies/{agence}/site/v1
```

`{agence}` est le nom de l’agence dans l’adresse de son site sur nomad.immo : pour `https://nomad.immo/agencies/nom-de-votre-agence`, c’est `nom-de-votre-agence`. Avec le serveur MCP, l’outil `site_etat` donne l’adresse exacte.

| Méthode | Adresse | Rôle |
|---|---|---|
| `GET` | `/site/v1` | Présentation de l’API et de ses règles |
| `GET` | `/site/v1/properties` | Les biens publiés |
| `GET` | `/site/v1/properties/{reference}` | Un bien publié |
| `GET` | `/site/v1/members` | Les membres actifs de l’agence |
| `POST` | `/site/v1/properties/{reference}/requests` | Une demande de contact |

## Ce qu’il faut savoir

- **Appelable depuis un navigateur.** Toutes les réponses de l’API portent `Access-Control-Allow-Origin: *` : une page hébergée n’importe où peut les lire en JavaScript. Une exception : le `429` du serveur web (plus de 10 requêtes par seconde) ne le porte pas. Dans un navigateur, `fetch()` échoue alors sans donner le code.
- **Cinq minutes de cache.** Les lectures réussies portent `Cache-Control: public, max-age=300, s-maxage=300` : un navigateur ou un cache peut montrer un bien publié ou retiré avec 5 minutes de retard au plus.
- **Seulement les biens publiés.** Un bien figure dans la liste quand l’agent l’a diffusé sur le canal « Site de l’agence » (menu Publications de Nomad), qu’il est actif et qu’il n’est pas vendu.
- **Seulement des champs publics.** Ni adresse exacte, ni propriétaire, ni donnée interne : la réponse est une liste fermée de champs, la même que celle des pages publiques du site.

## Lire les biens

```bash
curl https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1/properties
```

```json
{
  "agency": { "name": "Votre agence", "slug": "nom-de-votre-agence" },
  "count": 1,
  "properties": [ { "reference": "IA-001", "…": "…" } ]
}
```

Les biens arrivent du plus récent au plus ancien. Pour un seul bien :

```bash
curl https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1/properties/IA-001
```

```json
{
  "agency": { "name": "Votre agence", "slug": "nom-de-votre-agence" },
  "property": { "reference": "IA-001", "…": "…" }
}
```

Une référence inconnue, ou un bien qui n’est pas publié, renvoie `404` avec `{ "error": "Bien publié introuvable" }`. Une agence inconnue renvoie `404` avec `{ "error": "Agence introuvable" }`.

### Les champs d’un bien

| Champ | Contenu |
|---|---|
| `reference` | Référence du bien, à réutiliser dans les adresses. C’est un texte libre, qui peut contenir des espaces ou des accents : encodez-la avec `encodeURIComponent()` avant de la mettre dans une adresse |
| `title` | Titre de l’annonce, ou `null` |
| `type`, `type_other` | Type de bien, tel qu’il est enregistré. Le plus souvent `Appartement`, `Maison`, `Terrain`, `Commerce`, `Bureaux`, `Immeuble`, `Parking`, `Bateau`, `Hôtel particulier` ou `Autre`. D’anciennes fiches portent d’autres libellés (`Villa`) : traitez-le comme un texte. `type_other` est le libellé libre |
| `transaction_type` | `vente`, `location`, `location_courte`, `programme_neuf` ou `viager`, tel qu’il est enregistré |
| `city`, `postal_code` | Ville et code postal. L’adresse exacte n’est jamais renvoyée |
| `locations`, `tags` | Secteurs et étiquettes, en listes de textes |
| `price` | Prix affiché, en euros : prix de vente (honoraires compris quand ils sont à la charge de l’acquéreur), loyer mensuel charges comprises pour une `location`, tarif par semaine pour une `location_courte`, bouquet pour un `viager` |
| `price_estimated`, `price_initial` | Prix estimé et prix de départ, ou `null` |
| `price_detail` | Honoraires et frais : `commission_value`, `commission_type` (`percentage` ou `absolute`), `monthly_annuity` (rente mensuelle d’un viager), `reference_price`, `security_deposit_months`, `additional_fees` (voir ci-dessous) |
| `commission_payable_by` | Qui paie les honoraires : `seller` ou `buyer` |
| `rooms`, `bedrooms`, `bathrooms` | Pièces, chambres, salles de bain |
| `living_area`, `carrez_area`, `total_area`, `land_area`, `ground_area` | Surfaces en m² |
| `floor`, `total_floors`, `has_elevator` | Étage, nombre d’étages, ascenseur |
| `copropriete`, `is_rented` | Copropriété, bien loué |
| `destination_habitation`, `destination_commercialite`, `destination_profession_liberale_autorisee` | Destinations du bien |
| `commercialization_duration` | Durée de commercialisation estimée : `fast` (vente rapide), `medium` (2 à 6 mois), `slow` (vente longue), ou `null` |
| `parkings`, `cellars`, `service_rooms`, `room_descriptions` | Listes d’éléments `{ type, surface, orientation, description }` |
| `outdoor_space` | Extérieurs du bien, en liste de textes : `Balcon`, `Terrasse`, `Jardin` |
| `outdoor_space_description` | Détail de chaque extérieur, en liste d’éléments `{ type, surface, orientation, description }`. Une ancienne fiche n’a qu’un texte libre : il sort seul dans `description`, avec `type` à `null` |
| `has_renovations`, `renovations_description`, `has_lots_modification`, `has_destination_change` | Travaux et modifications |
| `legal_energy` | Diagnostic et charges : `dpe_class`, `dpe_emission_class`, `dpe_consumption`, `dpe_emission`, `energy_expenses_min`, `energy_expenses_max`, `heating_type`, `hot_water_type`, `orientation`, `ceiling_height`, `charges_amount`, `charges_period`, `property_tax`, `is_dpe_exempt` |
| `description` | Texte de l’annonce |
| `images` | Adresses des photos, dans l’ordre de la fiche |
| `urls` | Les deux adresses publiques du bien (voir ci-dessous) |

Un champ sans valeur vaut `null`, une liste sans élément vaut `[]`. Trois exceptions :

- les booléens (`has_elevator`, `copropriete`, `is_rented`, les `destination_…`, `has_renovations`, `has_lots_modification`, `has_destination_change`, `is_dpe_exempt`) valent `false` quand ils ne sont pas renseignés ;
- `price_detail` et `legal_energy` sont toujours présents ;
- `commission_type` vaut `percentage` par défaut, même sans honoraires saisis (`commission_value` vaut alors `null`).

Les prix et les surfaces peuvent arriver en texte (`"52"`) : convertissez-les avec `Number()` avant un calcul.

`price_detail.additional_fees` est la liste des frais annexes d’une location courte, chacun de la forme `{ id, required, type, custom_type, frequency, price }`. `frequency` vaut `weekly`, `per_stay`, `per_person` ou `per_person_weekly`.

### Les deux adresses d’un bien

- `urls.nomad` : la page du bien sur nomad.immo, toujours présente.
- `urls.personnalisee` : la page du bien sur le domaine de l’agence, ou `null` si elle n’en a pas. Avec un [site hébergé](site-heberge.md), elle a la forme `https://votre-domaine.fr/biens/{reference}`.

```js
const api = 'https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1'
const { properties } = await (await fetch(api + '/properties')).json()

for (const bien of properties) {
  console.log(bien.reference, bien.price, bien.urls.personnalisee || bien.urls.nomad)
}
```

Une page complète, prête à publier, est dans [`exemples/annonces.html`](../exemples/annonces.html).

## Lire l’équipe

```bash
curl https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1/members
```

```json
{
  "agency": { "name": "Votre agence", "slug": "nom-de-votre-agence" },
  "count": 1,
  "members": [
    {
      "name": "Marie Durand",
      "role": "Conseiller immobilier",
      "phone": "+33600000000",
      "email": "marie.durand@example.com",
      "photo": "https://…",
      "languages": ["fr", "en"]
    }
  ]
}
```

| Champ | Contenu |
|---|---|
| `name` | Prénom et nom |
| `role` | Fonction du membre, « Conseiller immobilier » par défaut |
| `phone`, `email` | Téléphone et e-mail du compte, ou `null`. Le téléphone est renvoyé tel qu’il est enregistré, avec ou sans `+` |
| `photo` | Adresse de la photo de profil, ou `null`. À relire à chaque affichage (voir ci-dessous) |
| `languages` | Langues parlées, en codes (`fr`, `en`…) |

Ce sont les comptes actifs de l’agence, avec les informations que la page « Équipe » de son site Nomad montre déjà. Un membre retiré de l’agence ou désactivé disparaît de la liste.

> [!IMPORTANT]
> Ne recopiez pas l’adresse d’une photo dans le HTML : relisez-la par l’API à chaque affichage. Elle change quand le membre change de photo, et certaines adresses sont signées et ne valent qu’une heure.

## Recevoir une demande de contact

```bash
curl -X POST https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1/properties/IA-001/requests \
  -H "Content-Type: application/json" \
  -d '{
    "firstName": "Paul",
    "lastName": "Martin",
    "email": "paul.martin@example.com",
    "message": "Bonjour, ce bien est-il toujours disponible ?"
  }'
```

| Champ | Règle |
|---|---|
| `firstName`, `lastName` | Facultatifs, 120 caractères au plus. Sans eux, le client est créé sous le nom « Contact Agence » |
| `email` | 320 caractères au plus. Son format n’est pas contrôlé : validez-le dans votre formulaire |
| `phone` | 30 caractères au plus, de préférence au format international (`+33600000000`). Il n’est pas contrôlé non plus |
| `message` | Obligatoire, 5 000 caractères au plus |

Il faut au moins `email` ou `phone`. Un champ trop long, ou qui n’est pas un texte, renvoie `400`. Seul `phone` est aussi accepté en nombre.

```json
{ "success": true, "orderId": 789, "created": true, "warnings": [] }
```

`created` vaut `false` quand ce contact avait déjà une demande sur ce bien : le message est alors ajouté à cette demande. `warnings` nomme les messages qui ne sont pas partis (`email-client`, `whatsapp-client`, `email-owner`) : la demande, elle, est bien enregistrée.

> [!WARNING]
> **Cette route agit pour de vrai**, exactement comme le formulaire du site de l’agence. À chaque appel :
>
> - elle crée le client et la demande dans Nomad, et un compte d’espace client pour le visiteur s’il n’en a pas ;
> - le visiteur reçoit la présentation du bien, avec un lien vers son espace client : par e-mail s’il a donné une adresse, par WhatsApp s’il a donné un téléphone ;
> - l’agent est prévenu par e-mail et par notification.
>
> Un essai depuis une page en cours de fabrication crée un vrai client et une vraie demande, et écrit à l’adresse et au numéro saisis.

Limites : 10 demandes par heure, par adresse IP et par bien. Une demande refusée pour un champ manquant ou trop long compte aussi ; un corps JSON invalide, une agence inconnue ou un bien non publié ne comptent pas. Au-delà, la réponse est `429`, avec `retryAfter`, le nombre de secondes à attendre. Ce compteur est commun avec le formulaire du site Nomad de l’agence.

Une seconde limite protège le site de chaque agence : au-delà de 10 demandes en une minute, toutes connexions confondues, chaque nouvelle demande est refusée jusqu’à la fin de la minute. La réponse est `429`, avec l’en-tête `Retry-After: 60` et un message qui invite à réessayer dans une minute. Un visiteur arrivé une seule fois pendant la rafale d’un autre n’est pas bloqué : il réessaie plus tard.

Une connexion qui a elle-même envoyé 3 demandes ou plus dans cette minute est bloquée sur le site de l’agence : elle reçoit ensuite `403`, jusqu’à ce que Nomad la débloque ([support@nomad.immo](mailto:support@nomad.immo)).

Appelez cette route depuis le navigateur du visiteur. Si vos pages l’appellent depuis votre serveur, tous vos visiteurs partagent son adresse IP, donc ses compteurs.

## Réponses

| Code | Cas |
|---|---|
| `200` | Lecture ou demande de contact réussie |
| `204` | Réponse à la requête préalable `OPTIONS` d’un navigateur |
| `400` | Corps JSON invalide, champ trop long, message manquant, ni e-mail ni téléphone |
| `403` | Connexion bloquée sur le site de cette agence, après des demandes en rafale |
| `404` | Agence introuvable, ou bien publié introuvable |
| `429` | Trop de demandes de contact (10 par heure pour ce bien et cette connexion, ou 10 par minute sur le site de l’agence), ou plus de 10 requêtes par seconde (voir [Erreurs et limites](erreurs-et-limites.md)) |
| `500` | Erreur pendant le traitement. La demande peut déjà être enregistrée dans Nomad : un nouvel essai ne crée pas de doublon, il retrouve le client et la demande (`created: false`) |
