# Site hébergé

Une agence peut faire son site elle-même, avec son assistant IA, et le faire **héberger par Nomad** sur son propre domaine. Le site est fait de fichiers statiques ; ses annonces et son équipe viennent de l’[API ouverte](api-ouverte.md) et se mettent à jour seules.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/site-heberge-sombre.svg">
    <img src="../images/site-heberge-clair.svg" alt="Quatre étapes : publier les fichiers avec site_publier, déclarer le domaine avec domaine_configurer, créer le DNS à la main chez le registrar, puis le site passe en ligne en HTTPS. Le site affiche les annonces en appelant l’API ouverte" width="100%">
  </picture>
</p>

Tout se fait par quatre outils du [serveur MCP](connecteur-mcp.md) :

| Outil | Rôle | Type |
|---|---|---|
| `site_etat` | Montre les fichiers du site, l’état du domaine, les enregistrements DNS à créer et les adresses de l’API ouverte | Lecture |
| `site_publier` | Dépose, remplace ou retire des fichiers du site | Écriture |
| `domaine_configurer` | Enregistre le domaine et donne les enregistrements DNS, avec la marche à suivre | Écriture |
| `domaine_verifier` | Contrôle le DNS tout de suite et active le domaine s’il est prêt | Écriture |

Ces outils ne sont visibles que pour une clé ou une connexion créée après leur mise en service. Un accès plus ancien ne les reçoit pas : créez une nouvelle clé, ou déconnectez puis reconnectez l’assistant.

## 1. Publier les fichiers

L’assistant dépose vos fichiers avec `site_publier`.

- `index.html` est la page d’accueil. Sans lui, le domaine ne s’active pas.
- `bien.html` sert toutes les adresses `/biens/{reference}` : une seule page affiche n’importe quel bien. Elle est servie aussi pour une référence inconnue : c’est à elle d’afficher « bien introuvable » quand l’API ouverte répond `404`.
- `404.html` est servi, avec le code `404`, pour une page introuvable.

Pour une adresse `/contact`, Nomad cherche dans l’ordre `contact`, `contact.html`, puis `contact/index.html`.

Un fichier s’envoie en texte, ou en `base64` pour une image ou une police. Son nom ne contient que des lettres sans accent, des chiffres, `.`, `_`, `-` et `/` : ni espace, ni accent, ni fichier caché (`.htaccess`), 255 caractères au plus.

**Une publication n’ajoute et ne remplace que les fichiers envoyés.** Les autres restent en ligne et comptent dans les limites : pour en enlever un, nommez-le dans `retirer`. Un envoi est contrôlé en entier avant d’être écrit : si un fichier est refusé, rien n’est publié. Nomad ne garde pas l’ancienne version d’un fichier remplacé : **conservez votre dossier**, c’est votre copie du site.

Il n’y a pas d’adresse d’aperçu : les fichiers ne sont visibles qu’une fois le domaine actif. Avant cela, regardez le site sur votre ordinateur. Un fichier republié apparaît en une minute, le temps du cache des navigateurs.

| Limite | Valeur |
|---|---|
| Taille d’un fichier | 2 Mo. Un appel à `site_publier` ne dépasse pas 2 Mo non plus, tous fichiers de l’appel compris : en pratique 1,5 Mo environ pour une image ou une police (envoyée en `base64`, un tiers plus lourde), un peu moins de 2 Mo pour un fichier texte. Un site plus lourd se publie en plusieurs appels |
| Taille du site | 20 Mo |
| Nombre de fichiers | 200 |
| Domaine | Un par agence |
| Formats | html, css, js, json, txt, xml, webmanifest, svg, png, jpg, jpeg, webp, gif, ico, woff, woff2, pdf |

Le site est statique : son JavaScript s’exécute dans le navigateur du visiteur. Il n’y a pas de code côté serveur, et le domaine ne répond qu’aux lectures (`GET`, `HEAD`).

Nomad sert le site avec une politique de sécurité fixe : scripts et styles en ligne acceptés, ressources extérieures (polices, images, scripts, appels d’API) en `https` seulement, et affichage du site dans un cadre (`iframe`) d’un autre site refusé.

## 2. Déclarer le domaine

`domaine_configurer` enregistre le domaine et renvoie les enregistrements à créer. Donnez le domaine sans `www` (`votre-domaine.fr`) :

| Type | Nom | Valeur |
|---|---|---|
| `TXT` | `_nomad-verification.votre-domaine.fr` | Le jeton donné par l’outil |
| `A` | `votre-domaine.fr` | `164.68.109.10` |
| `A` | `www.votre-domaine.fr` (facultatif) | `164.68.109.10` |

- **Le `www`.** Il n’est pris en compte qu’au moment de l’activation : créez son enregistrement `A` en même temps que les autres. Ajouté après, il n’est pas servi : écrivez à [support@nomad.immo](mailto:support@nomad.immo).
- **Domaine déjà pris.** Un domaine qui sert déjà un site Nomad d’agence, le vôtre compris, ou le site hébergé d’une autre agence, est refusé : prenez un autre domaine ou un sous-domaine, par exemple `biens.votre-domaine.fr`.
- **Changer de domaine.** Tant que le domaine n’est pas actif, rappelez `domaine_configurer` avec le nouveau : le jeton `TXT` change avec lui. Une fois le site actif, le changement passe par [support@nomad.immo](mailto:support@nomad.immo).

## 3. Créer le DNS, à la main

> [!IMPORTANT]
> Ni l’assistant ni Nomad ne modifient votre DNS. C’est vous qui créez les enregistrements, chez le registrar de votre domaine.

1. Ouvrez l’espace client du registrar (OVH, Gandi, Ionos, o2switch…), puis la zone DNS du domaine.
2. Créez les enregistrements à l’identique : type, nom et valeur. Supprimez un ancien enregistrement A ou AAAA du même nom s’il pointe ailleurs.
3. Enregistrez la zone. La propagation prend de quelques minutes à quelques heures.

## 4. En ligne en HTTPS

Nomad contrôle en continu les domaines en attente. Dès que le DNS arrive, le domaine est vérifié, le certificat HTTPS est créé et le site est en ligne, sans autre action. `domaine_verifier` lance le contrôle tout de suite et dit ce qui manque.

| État (`statut`) | Sens |
|---|---|
| `waiting_dns` | En attente du DNS ou du fichier `index.html` |
| `provisioning` | Activation en cours (certificat HTTPS) |
| `ready` | En ligne |
| `failed` | L’activation a échoué : corrigez ce que dit le message, puis relancez `domaine_verifier` |

Sur le domaine d’un site hébergé, il n’y a ni connexion ni espace d’administration : ils restent sur nomad.immo. Le code du site n’est servi que sur son domaine, jamais sur nomad.immo.

## Afficher les annonces

Le site charge les annonces en JavaScript depuis l’[API ouverte](api-ouverte.md), sans clé. `site_etat` donne l’adresse exacte pour votre agence.

```js
const api = 'https://nomad.immo/api/agencies/nom-de-votre-agence/site/v1'

// Page d’accueil : la liste
const { properties } = await (await fetch(api + '/properties')).json()

// bien.html : la référence vient de l’adresse /biens/{reference}
const reference = decodeURIComponent(location.pathname.split('/').filter(Boolean).pop())
const reponse = await fetch(api + '/properties/' + encodeURIComponent(reference))
if (!reponse.ok) {
  // 404 : bien retiré, vendu ou référence inconnue
} else {
  const { property } = await reponse.json()
}
```

`await` au premier niveau demande un script chargé en module : `<script type="module">`.

> [!NOTE]
> **Publier un bien sur le site se fait dans Nomad.** Un bien créé dans Nomad ou par l’assistant n’apparaît pas d’office : ouvrez le menu **Publications** et diffusez-le sur le canal « Site de l’agence ». Il apparaît alors en 5 minutes au plus, et disparaît de même quand il est vendu ou retiré. Il n’y a rien à republier.

Écrivez les chemins depuis la racine (`/css/site.css`) : une annonce s’ouvre à l’adresse `/biens/REFERENCE`, et un chemin relatif y serait faux.

Une page d’annonces complète est dans [`exemples/annonces.html`](../exemples/annonces.html).

## Afficher l’équipe

`lister_membres` montre les membres actifs à l’assistant, et l’API ouverte les donne au site :

```js
const { members } = await (await fetch(api + '/members')).json()
for (const membre of members) {
  console.log(membre.name, membre.role, membre.photo)
}
```

Ne recopiez pas l’adresse d’une photo dans le HTML : relisez-la par l’API à chaque affichage, elle peut changer ou expirer. Les membres, leur fonction et leurs langues se gèrent dans Nomad.

## Le faire avec Claude Code

Claude Code écrit les fichiers du site sur votre ordinateur. Vous le regardez, vous demandez des retouches, puis vous le publiez. Tout se demande en français.

1. **Préparez un dossier**, par exemple `site-agence`, avec votre logo et vos photos (1,5 Mo au plus par image : réduisez-les avant, et publiez les gros fichiers un par un).
2. **Connectez Nomad** depuis ce dossier (voir [Serveur MCP](connecteur-mcp.md#claude-code-sans-clé)), puis lancez `claude`.
3. **Demandez le site** :

   ```text
   Crée le site de mon agence immobilière dans ce dossier, en français, lisible sur téléphone.
   Il faut : un accueil avec nos annonces, une page par bien (bien.html), une page « Notre agence »
   avec l’équipe (lister_membres, puis l’adresse membres de l’API ouverte), les honoraires,
   les mentions légales et une page 404.
   Utilise le logo du dossier et ses couleurs.
   Lis d’abord guide_nomad de Nomad, sujet « site », puis demande site_etat pour l’adresse de l’API ouverte.
   Affiche les annonces avec elle, et ajoute à chaque bien un formulaire de demande de contact.
   Le site doit rester statique : HTML, CSS et JavaScript, sans serveur.
   Écris les chemins depuis la racine (/css/site.css) : une annonce s’ouvre à l’adresse /biens/REFERENCE.
   Ne publie rien pour l’instant.
   ```

4. **Regardez-le.** « Lance le site sur mon ordinateur et ouvre-le. » Vos annonces publiées s’affichent déjà.
5. **Relisez les pages légales.** Vérifiez vous-même les mentions légales, les honoraires et les coordonnées : l’assistant peut se tromper.
6. **Publiez.** « Vérifie avec site_etat que c’est bien mon agence, puis publie le site avec site_publier. »
7. **Branchez votre domaine.** « Configure le domaine votre-domaine.fr et donne-moi les enregistrements DNS à créer. » Créez-les chez votre registrar, puis demandez : « Le domaine est-il actif ? »

> [!WARNING]
> Une demande de contact envoyée depuis l’aperçu sur votre ordinateur crée un vrai client et une vraie demande dans Nomad, et écrit à l’adresse et au numéro saisis.
