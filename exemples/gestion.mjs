// Un client, une demande et une visite, avec l’API de gestion. Node 18 ou plus, sans dépendance.
//
//   export NOMAD_CLE="nomad_ag_…"
//   node gestion.mjs                 lit les derniers biens et clients, ne crée rien
//   node gestion.mjs --creer 123     crée un client d’exemple, lui présente le bien 123
//                                    et programme une visite : ce sont de vraies fiches
//
// --creer ne marche qu’une fois par agence : le client d’exemple existe ensuite, et un doublon
// est refusé. Changez son adresse e-mail pour recommencer.
// Rien n’est envoyé au client : l’API n’envoie ni e-mail, ni WhatsApp, ni SMS.

const API = 'https://nomad.immo/api/agency/v1'
const CLE = process.env.NOMAD_CLE

if (!CLE) {
  console.error('Définissez NOMAD_CLE avec la clé de l’agence.')
  process.exit(1)
}

/** Appelle l’API et renvoie le contenu de `data`. Une erreur porte le message de Nomad. */
async function nomad(methode, chemin, corps) {
  const reponse = await fetch(API + chemin, {
    method: methode,
    headers: {
      Authorization: `Bearer ${CLE}`,
      ...(corps ? { 'Content-Type': 'application/json' } : {}),
    },
    body: corps ? JSON.stringify(corps) : undefined,
  })
  const json = await reponse.json().catch(() => ({}))
  if (!reponse.ok) {
    throw new Error(`${reponse.status} ${methode} ${chemin} : ${json.error || 'réponse inattendue'}`)
  }
  return json.data
}

async function lire() {
  const biens = await nomad('GET', '/properties?limit=5')
  console.log(`${biens.length} bien(s) :`)
  for (const bien of biens) {
    console.log(`  n° ${bien.id}  ${bien.reference}  ${bien.type}  ${bien.city}  ${bien.price} €`)
  }

  const clients = await nomad('GET', '/clients?limit=5')
  console.log(`${clients.length} client(s) :`)
  for (const client of clients) {
    const personne = client.client_user || {}
    console.log(`  n° ${client.id}  ${personne.first_name || ''} ${personne.last_name || ''}`.trimEnd())
  }
}

async function creer(bienId) {
  const client = await nomad('POST', '/clients', {
    first_name: 'Marie',
    last_name: 'Dupont',
    email: 'marie.dupont@example.com',
    budget_min: 300000,
    budget_max: 450000,
    locations: ['Paris 11e'],
    min_rooms: 3,
  })
  console.log(`Client créé : n° ${client.id}`)

  const demande = await nomad('POST', '/orders', { property_id: bienId, client_id: client.id })
  console.log(`Demande créée : n° ${demande.id}, statut ${demande.status}`)

  const dans7Jours = new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString().slice(0, 10)
  const visite = await nomad('POST', '/order-events', {
    order_id: demande.id,
    type: 'visit',
    event_date: dans7Jours,
    event_time: '14:30',
    description: 'Visite avec Marie Dupont',
  })
  console.log(`Visite programmée : n° ${visite.id}, le ${dans7Jours} à 14:30`)

  const suivie = await nomad('PATCH', `/orders/${demande.id}`, { status: 'visit_scheduled' })
  console.log(`Demande n° ${suivie.id} : statut ${suivie.status}`)
}

const [action, valeur] = process.argv.slice(2)

try {
  if (action === '--creer') {
    const bienId = Number(valeur)
    if (!Number.isInteger(bienId) || bienId < 1) {
      throw new Error('Donnez le numéro d’un bien de l’agence : node gestion.mjs --creer 123')
    }
    await creer(bienId)
  } else {
    await lire()
  }
} catch (erreur) {
  console.error(erreur.message)
  process.exit(1)
}
