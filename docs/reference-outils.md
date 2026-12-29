# Référence des outils

Les 26 outils du [serveur MCP](connecteur-mcp.md), tels que le serveur les annonce à un assistant (`tools/list`). Cette page est produite à partir de cette liste : les noms, les descriptions et les champs sont ceux que l’assistant reçoit.

- Un outil **en lecture seule** ne change rien. Un outil **en écriture** agit dès qu’il est appelé.
- Un outil de fiche (`lister_…`, `lire_…`, `creer_…`, `modifier_…`) refuse un champ inconnu, avec la liste des champs acceptés. Les autres outils l’ignorent.
- À la modification, seuls les champs fournis changent.
- Les outils marqués « droit site » ne sont visibles que pour un accès créé après leur mise en service.

## Sommaire

- **Comprendre et faire le point** : [`guide_nomad`](#guide_nomad), [`point_activite`](#point_activite), [`lister_membres`](#lister_membres)
- **Biens** : [`lister_biens`](#lister_biens), [`lire_bien`](#lire_bien), [`creer_bien`](#creer_bien)
- **Clients et critères de recherche** : [`lister_clients`](#lister_clients), [`lire_client`](#lire_client), [`creer_client`](#creer_client), [`modifier_client`](#modifier_client)
- **Demandes** : [`lister_demandes`](#lister_demandes), [`lire_demande`](#lire_demande), [`creer_demande`](#creer_demande), [`modifier_demande`](#modifier_demande)
- **Notes, tâches et visites d’une demande** : [`lister_evenements_demandes`](#lister_evenements_demandes), [`creer_evenement_demande`](#creer_evenement_demande), [`modifier_evenement_demande`](#modifier_evenement_demande)
- **Notes, tâches et visites d’un bien** : [`lister_evenements_biens`](#lister_evenements_biens), [`creer_evenement_bien`](#creer_evenement_bien), [`modifier_evenement_bien`](#modifier_evenement_bien)
- **Imports** : [`importer_clients`](#importer_clients), [`importer_biens`](#importer_biens)
- **Site et domaine** : [`site_etat`](#site_etat), [`site_publier`](#site_publier), [`domaine_configurer`](#domaine_configurer), [`domaine_verifier`](#domaine_verifier)

## Comprendre et faire le point

### `guide_nomad`

**Comprendre Nomad** · Lecture seule

Explique comment fonctionne Nomad et ce que le connecteur fait ou laisse à l’interface : biens, clients, demandes et statuts, notes, tâches et agenda, envoi des fiches et des messages (dans Nomad), mandats et offres signées, site de l’agence, imports, point d’activité. Sert à répondre à une question sur Nomad et à savoir où une action se fait dans l’interface.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `sujet` | texte |  | Sans sujet : le rôle du connecteur, ce qui se fait dans Nomad et où. Valeurs : `connecteur`, `biens`, `clients`, `demandes`, `evenements`, `messages`, `mandats-offres`, `site`, `imports`, `activite`. |

### `point_activite`

**Faire le point sur l’activité** · Lecture seule

Résume l’activité de l’agence sur les derniers jours : biens et clients, demandes par statut et demandes à traiter, fiches envoyées et consultées, visites, offres signées, agenda à venir et tâches en retard, e-mails refusés. Lecture seule.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `jours` | entier |  | Période passée en jours (7 par défaut). (au moins 1, au plus 90) |
| `a_venir` | entier |  | Jours d’agenda à venir (7 par défaut). (au moins 1, au plus 31) |

### `lister_membres`

**Lister les membres de l’agence** · Lecture seule

Liste les membres actifs de l’agence tels que son site peut les présenter : nom, fonction, téléphone, e-mail, photo de profil et langues. Sert à préparer la page « Équipe » du site. Lecture seule ; les membres se gèrent dans Nomad.

Aucun paramètre.

## Biens

### `lister_biens`

**Lister les biens** · Lecture seule

Liste les biens de l’agence, les derniers modifiés d’abord.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `limit` | entier |  | Nombre maximum d’éléments (50 par défaut). (au moins 1, au plus 100) |

### `lire_bien`

**Lire un bien** · Lecture seule

Lit la fiche d’un bien de l’agence, avec ses contacts.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `property_id` | entier | Oui | Bien à lire. |

### `creer_bien`

**Créer un bien** · Écriture

Crée un bien dans l’agence, avec les mêmes contrôles que le formulaire Nomad. Une référence déjà utilisée est refusée.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `reference` | texte | Oui | Référence du bien, unique dans Nomad. |
| `type` | texte | Oui | Type de bien. Valeurs : `Appartement`, `Maison`, `Terrain`, `Commerce`, `Bureaux`, `Immeuble`, `Parking`, `Bateau`, `Hôtel particulier`, `Autre`. |
| `address` | texte | Oui | Adresse du bien. |
| `postal_code` | texte | Oui | Code postal. |
| `city` | texte | Oui | Ville. |
| `price` | nombre | Oui | Prix en euros (loyer pour une location). |
| `total_area` | nombre | Oui | Surface totale pondérée, en m². |
| `rooms` | entier | Oui | Nombre de pièces. |
| `copropriete` | vrai / faux | Oui | Bien en copropriété. |
| `mandate_type` | texte | Oui | Type de mandat : Prise d'information simple, Mandat simple, Mandat exclusif, Mandat semi-exclusif ou Délégation de mandat. |
| `type_other` | texte |  | Type en clair, obligatoire si type vaut « Autre ». |
| `transaction_type` | texte |  | vente par défaut. Valeurs : `vente`, `location`, `location_courte`, `programme_neuf`, `viager`. |
| `min_budget` | nombre |  | Prix minimum en euros. Obligatoire à la création, sauf location ou viager. |
| `commission` | nombre |  | Honoraires, en pourcentage ou en euros selon commission_type. Obligatoires à la création, sauf location. |
| `commission_type` | texte |  | À donner avec commission. percentage (par défaut) : en %. absolute : en euros. |
| `commission_payable_by` | texte |  | Qui paie les honoraires : seller (vendeur, par défaut) ou buyer (acquéreur). |
| `living_area` | nombre |  | Surface habitable, en m². |
| `bedrooms` | entier |  | Nombre de chambres. |
| `bathrooms` | entier |  | Nombre de salles de bain. |
| `shower_rooms` | entier |  | Nombre de salles d’eau. |
| `floor` | entier |  | Étage, 0 pour le rez-de-chaussée. |
| `total_floors` | entier |  | Nombre d’étages de l’immeuble. |
| `has_elevator` | vrai / faux |  | Ascenseur. |
| `is_rented` | vrai / faux |  | Bien loué. |
| `status` | texte |  | Statut du bien : Nouveau (par défaut), Prospection, En vente, Présentation aux clients, Mandat simple, Mandat exclusif, Intercabinet, Sous-offre, Sous-compromis, À louer, En location, Vendu ou Archivé. |
| `designation` | texte |  | Désignation du bien, telle qu’elle figure au mandat. |
| `description` | texte |  | Texte de l’annonce. |
| `special_clauses` | texte |  | Clauses particulières du mandat. |
| `advertising_type` | texte |  | Diffusion prévue au mandat, « libre » par défaut. |
| `locations` | liste de textes |  | Secteurs du bien. |
| `spec` | objet |  | Autres caractéristiques, telles que lire_bien les renvoie. |

## Clients et critères de recherche

### `lister_clients`

**Lister les clients** · Lecture seule

Liste les clients de l’agence, les derniers modifiés d’abord : identité et coordonnées dans client_user, critères de recherche à côté.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `limit` | entier |  | Nombre maximum d’éléments (50 par défaut). (au moins 1, au plus 100) |

### `lire_client`

**Lire un client** · Lecture seule

Lit la fiche d’un client de l’agence : identité et coordonnées dans client_user, critères de recherche à côté.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `client_id` | entier | Oui | Client à lire. |

### `creer_client`

**Créer un client** · Écriture

Crée un client de l’agence, avec ses critères de recherche s’ils sont connus. Un e-mail ou un téléphone est nécessaire ; un client déjà présent dans l’agence est refusé.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `first_name` | texte |  | Prénom. |
| `last_name` | texte |  | Nom. |
| `email` | texte |  | Adresse e-mail. E-mail ou téléphone : au moins l’un des deux. |
| `phone` | texte |  | Téléphone international, par exemple +33600000000. |
| `gender` | texte |  | Civilité : M. ou Mme. |
| `address` | texte |  | Adresse postale. |
| `profession` | texte |  | Profession. |
| `birth_date` | texte |  | Date de naissance, AAAA-MM-JJ. |
| `contact_type` | texte |  | Type de contact. Valeurs : `Particulier`, `Professionnel`, `Marchand de bien`, `Foncière`, `Promoteur`. |
| `communication_preference` | liste de textes |  | Préférences de contact notées dans la fiche. Le connecteur n’envoie aucun message. Valeurs : `email`, `whatsapp`, `telephone`. |
| `imessage` | vrai / faux |  | Le client reçoit les iMessage. Absent : inconnu. |
| `budget_min` | nombre |  | Critère : budget minimum en euros. |
| `budget_max` | nombre |  | Critère : budget maximum en euros. |
| `locations` | liste de textes |  | Critère : villes ou secteurs recherchés. |
| `preferred_areas` | liste de textes |  | Critère : quartiers préférés. |
| `property_type_wanted` | liste de textes |  | Critère : types de bien recherchés, par exemple Appartement ou Maison. |
| `min_rooms` | entier |  | Critère : nombre minimum de pièces. |
| `max_rooms` | entier |  | Critère : nombre maximum de pièces. |
| `min_bedrooms` | entier |  | Critère : nombre minimum de chambres. |
| `min_area` | nombre |  | Critère : surface minimum en m². |
| `max_area` | nombre |  | Critère : surface maximum en m². |
| `has_elevator` | vrai / faux |  | Critère : ascenseur. |
| `has_parking` | vrai / faux |  | Critère : parking. |
| `has_balcony` | vrai / faux |  | Critère : balcon. |
| `has_terrace` | vrai / faux |  | Critère : terrasse. |
| `has_garden` | vrai / faux |  | Critère : jardin. |
| `requirements` | texte |  | Critère : autres exigences du client. |
| `tags` | liste de textes |  | Étiquettes de la fiche client. |

### `modifier_client`

**Modifier un client** · Écriture

Modifie les champs fournis d’un client de l’agence : coordonnées ou critères de recherche. L’ancienne valeur est remplacée ; les autres champs ne changent pas.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `client_id` | entier | Oui | Client à modifier. |
| `first_name` | texte |  | Prénom. |
| `last_name` | texte |  | Nom. |
| `email` | texte |  | Adresse e-mail. E-mail ou téléphone : au moins l’un des deux. |
| `phone` | texte |  | Téléphone international, par exemple +33600000000. |
| `gender` | texte |  | Civilité : M. ou Mme. |
| `address` | texte |  | Adresse postale. |
| `profession` | texte |  | Profession. |
| `birth_date` | texte |  | Date de naissance, AAAA-MM-JJ. |
| `contact_type` | texte |  | Type de contact. Valeurs : `Particulier`, `Professionnel`, `Marchand de bien`, `Foncière`, `Promoteur`. |
| `communication_preference` | liste de textes |  | Préférences de contact notées dans la fiche. Le connecteur n’envoie aucun message. Valeurs : `email`, `whatsapp`, `telephone`. |
| `imessage` | vrai / faux |  | Le client reçoit les iMessage. Absent : inconnu. |
| `budget_min` | nombre |  | Critère : budget minimum en euros. |
| `budget_max` | nombre |  | Critère : budget maximum en euros. |
| `locations` | liste de textes |  | Critère : villes ou secteurs recherchés. |
| `preferred_areas` | liste de textes |  | Critère : quartiers préférés. |
| `property_type_wanted` | liste de textes |  | Critère : types de bien recherchés, par exemple Appartement ou Maison. |
| `min_rooms` | entier |  | Critère : nombre minimum de pièces. |
| `max_rooms` | entier |  | Critère : nombre maximum de pièces. |
| `min_bedrooms` | entier |  | Critère : nombre minimum de chambres. |
| `min_area` | nombre |  | Critère : surface minimum en m². |
| `max_area` | nombre |  | Critère : surface maximum en m². |
| `has_elevator` | vrai / faux |  | Critère : ascenseur. |
| `has_parking` | vrai / faux |  | Critère : parking. |
| `has_balcony` | vrai / faux |  | Critère : balcon. |
| `has_terrace` | vrai / faux |  | Critère : terrasse. |
| `has_garden` | vrai / faux |  | Critère : jardin. |
| `requirements` | texte |  | Critère : autres exigences du client. |
| `tags` | liste de textes |  | Étiquettes de la fiche client. |
| `status` | texte |  | active ou inactive. |
| `champs_a_vider` | liste de textes |  | Champs dont la valeur est effacée, par exemple un critère que le client abandonne. Valeurs : `first_name`, `last_name`, `email`, `phone`, `gender`, `address`, `profession`, `birth_date`, `imessage`, `budget_min`, `budget_max`, `locations`, `preferred_areas`, `property_type_wanted`, `min_rooms`, `max_rooms`, `min_bedrooms`, `min_area`, `max_area`, `has_elevator`, `has_parking`, `has_balcony`, `has_terrace`, `has_garden`, `requirements`, `tags`. |

## Demandes

### `lister_demandes`

**Lister les demandes** · Lecture seule

Liste les demandes de l’agence (un bien présenté à un client) avec leur statut, les dernières modifiées d’abord.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `limit` | entier |  | Nombre maximum d’éléments (50 par défaut). (au moins 1, au plus 100) |

### `lire_demande`

**Lire une demande** · Lecture seule

Lit une demande de l’agence : bien, client, statut et notes.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `order_id` | entier | Oui | Demande à lire. |

### `creer_demande`

**Créer une demande** · Écriture

Crée une demande : un bien de l’agence présenté à un client. Rien n’est envoyé au client. Une seule demande par bien et par client.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `property_id` | entier | Oui | Bien présenté. |
| `client_id` | entier | Oui | Client à qui il est présenté. |
| `status` | texte |  | Statut, new par défaut. Nouveau (new), Présenté (presented), Consulté (consulted), Visite à organiser (visit_to_organize), Visite programmée (visit_scheduled), Visité (visited), Intéressé (interested), Offre en cours (offer_in_progress), Offre acceptée (offer_accepted), Terminé (completed), Pas intéressé (not_interested), Intercabinet (intercabinet). |

### `modifier_demande`

**Modifier une demande** · Écriture

Change le statut ou les notes d’une demande. L’ancienne valeur est remplacée.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `order_id` | entier | Oui | Demande à modifier. |
| `status` | texte |  | Nouveau (new), Présenté (presented), Consulté (consulted), Visite à organiser (visit_to_organize), Visite programmée (visit_scheduled), Visité (visited), Intéressé (interested), Offre en cours (offer_in_progress), Offre acceptée (offer_accepted), Terminé (completed), Pas intéressé (not_interested), Intercabinet (intercabinet). |
| `notes` | texte |  | Notes de la demande. |

## Notes, tâches et visites d’une demande

### `lister_evenements_demandes`

**Lister les événements des demandes** · Lecture seule

Liste les événements des demandes de l’agence : notes, tâches, visites, envois, consultations et offres, du plus récent au plus ancien.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `limit` | entier |  | Nombre maximum d’éléments (50 par défaut). (au moins 1, au plus 100) |

### `creer_evenement_demande`

**Ajouter un événement à une demande** · Écriture

Ajoute une note, une tâche ou une visite à une demande. Rien n’est envoyé au client.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `order_id` | entier | Oui | Demande concernée. |
| `type` | texte | Oui | note, task (tâche) ou visit (visite). |
| `event_date` | texte |  | Date, AAAA-MM-JJ. Obligatoire pour une tâche ou une visite. |
| `event_time` | texte |  | Heure de Paris, HH:MM. Obligatoire pour une tâche ou une visite. |
| `description` | texte |  | Texte de l’événement. |
| `status` | texte |  | pending (à faire), completed (fait) ou cancelled (annulé). |

### `modifier_evenement_demande`

**Modifier un événement de demande** · Écriture

Modifie les champs fournis d’une note, d’une tâche ou d’une visite d’une demande : la reporter, la corriger, la marquer faite ou annulée. Les événements écrits par Nomad ne se modifient pas.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `event_id` | entier | Oui | Événement à modifier, donné par lister_evenements_demandes. |
| `type` | texte |  | note, task (tâche) ou visit (visite). |
| `event_date` | texte |  | Date, AAAA-MM-JJ. Obligatoire pour une tâche ou une visite. |
| `event_time` | texte |  | Heure de Paris, HH:MM. Obligatoire pour une tâche ou une visite. |
| `description` | texte |  | Texte de l’événement. |
| `status` | texte |  | pending (à faire), completed (fait) ou cancelled (annulé). |

## Notes, tâches et visites d’un bien

### `lister_evenements_biens`

**Lister les événements des biens** · Lecture seule

Liste les événements des biens de l’agence : notes, tâches, visites et anciens échanges, du plus récent au plus ancien.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `limit` | entier |  | Nombre maximum d’éléments (50 par défaut). (au moins 1, au plus 100) |

### `creer_evenement_bien`

**Ajouter un événement à un bien** · Écriture

Ajoute une note, une tâche ou une visite à un bien. Une tâche ou une visite rejoint l’agenda de l’agent.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `property_id` | entier | Oui | Bien concerné. |
| `type` | texte | Oui | note, task (tâche) ou visit (visite avec un propriétaire du bien). |
| `client_id` | entier |  | Propriétaire déjà lié au bien dans Nomad. Obligatoire pour une visite. |
| `event_date` | texte |  | Date, AAAA-MM-JJ. Obligatoire pour une tâche ou une visite. |
| `event_time` | texte |  | Heure de Paris, HH:MM. Obligatoire pour une tâche ou une visite. |
| `description` | texte |  | Texte de l’événement. |
| `status` | texte |  | scheduled (prévu), completed (fait) ou cancelled (annulé). |

### `modifier_evenement_bien`

**Modifier un événement de bien** · Écriture

Modifie les champs fournis d’une note, d’une tâche ou d’une visite d’un bien. Les événements écrits par Nomad ne se modifient pas.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `event_id` | entier | Oui | Événement à modifier, donné par lister_evenements_biens. |
| `type` | texte |  | note, task (tâche) ou visit (visite avec un propriétaire du bien). |
| `client_id` | entier |  | Propriétaire déjà lié au bien dans Nomad. Obligatoire pour une visite. |
| `event_date` | texte |  | Date, AAAA-MM-JJ. Obligatoire pour une tâche ou une visite. |
| `event_time` | texte |  | Heure de Paris, HH:MM. Obligatoire pour une tâche ou une visite. |
| `description` | texte |  | Texte de l’événement. |
| `status` | texte |  | scheduled (prévu), completed (fait) ou cancelled (annulé). |

## Imports

### `importer_clients`

**Importer des clients** · Écriture

Importe jusqu’à 200 clients d’un coup, depuis un CSV ou un tableau. Chaque ligne passe les contrôles de creer_client ; un client déjà présent (même email ou téléphone) est ignoré ou mis à jour. Par défaut (essai: true), rien n’est écrit : l’outil renvoie le bilan ligne par ligne. essai: false importe réellement.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `csv` | texte |  | Texte CSV avec une ligne d’en-tête (prenom;nom;email;telephone;budget_max;villes). Séparateur ; , ou tabulation détecté. |
| `elements` | liste d’objets |  | Tableau de clients, mêmes champs que creer_client. |
| `separateur` | texte |  | Séparateur du CSV si la détection se trompe : « ; », « , » ou « \t ». |
| `doublons` | texte |  | Que faire d’un élément qui existe déjà dans l’agence (ignorer par défaut). Valeurs : `ignorer`, `mettre_a_jour`. |
| `essai` | vrai / faux |  | true par défaut : vérifie tout sans rien écrire. false pour importer réellement. |

### `importer_biens`

**Importer des biens** · Écriture

Crée jusqu’à 200 biens d’un coup, depuis un CSV ou un tableau. Chaque ligne passe les contrôles de creer_bien ; un bien déjà présent (même référence) est ignoré, jamais modifié. Par défaut (essai: true), rien n’est écrit : l’outil renvoie le bilan ligne par ligne. essai: false importe réellement.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `csv` | texte |  | Texte CSV avec une ligne d’en-tête (reference;type;adresse;code_postal;ville;prix;surface;pieces;copropriete;mandat;prix_minimum;honoraires). Séparateur ; , ou tabulation détecté. |
| `elements` | liste d’objets |  | Tableau de biens, mêmes champs que creer_bien. |
| `separateur` | texte |  | Séparateur du CSV si la détection se trompe : « ; », « , » ou « \t ». |
| `essai` | vrai / faux |  | true par défaut : vérifie tout sans rien écrire. false pour importer réellement. |

## Site et domaine

### `site_etat`

**Voir le site et son domaine** · Lecture seule · droit « site »

Donne l’état du site hébergé : fichiers, domaine, enregistrements DNS à créer à la main chez le registrar, et adresses de l’API ouverte des annonces et de l’équipe.

Aucun paramètre.

### `site_publier`

**Publier des fichiers du site** · Écriture · droit « site »

Dépose ou remplace des fichiers du site, et en retire. Le site est en ligne dès que son domaine est actif. index.html est obligatoire ; bien.html sert les adresses /biens/{reference}. Un fichier remplacé ou retiré n’est pas conservé.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `fichiers` | liste d’objets |  | Fichiers à déposer : `chemin` (relatif, par exemple `index.html` ou `css/site.css`), `contenu`, et `encodage` (`texte` ou `base64`, pour une image ou une police). |
| `retirer` | liste de textes |  | Chemins à retirer du site. |

### `domaine_configurer`

**Configurer le domaine du site** · Écriture · droit « site »

Enregistre le domaine du site et renvoie les enregistrements DNS, avec la marche à suivre. L’outil ne touche pas au DNS : l’agent crée lui-même ces enregistrements chez son registrar.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `domaine` | texte | Oui | Exemple : mon-agence.fr |

### `domaine_verifier`

**Vérifier le domaine du site** · Écriture · droit « site »

Contrôle le DNS tout de suite et, s’il est prêt, active le domaine en HTTPS. Sinon, indique ce qui manque. Un contrôle automatique tourne aussi en continu.

Aucun paramètre.

## Règles qui dépendent du cas

- **Bien.** `min_budget` est obligatoire sauf pour une location (`location`, `location_courte`) ou un viager ; `commission` sauf pour une location ; `type_other` si `type` vaut « Autre ».
- **Client.** `email` ou `phone` : au moins l’un des deux. Le téléphone s’écrit au format international, par exemple `+33600000000`.
- **Tâche ou visite.** `event_date` et `event_time` sont obligatoires.
- **Visite sur un bien.** `client_id` est obligatoire : un propriétaire déjà lié au bien dans Nomad.
- **Demande.** Une seule demande par bien et par client.
