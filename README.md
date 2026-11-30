# Site Entreprise Felicioni

Site vitrine statique (HTML/CSS/JS, zéro dépendance, zéro build).

- **Hébergement** : Hostinger (plan Business), site `entreprise-felicioni.com`, racine `public_html`
- **Déploiement** : automatique depuis GitHub — un push sur `main` du dépôt `zNk-v/felicioni` redéploie le site
- **Ancienne démo** : https://znk-v.github.io/felicioni/ (GitHub Pages, conservée comme miroir)
- **Domaine** : entreprise-felicioni.com — DNS chez Wix, enregistrement A vers `46.202.172.188`

## Arborescence

```
felicioni/
├── index.html                     Page principale (9 sections)
├── mentions-legales.html
├── politique-confidentialite.html
├── css/styles.css                 Feuille de style unique (tokens en variables CSS)
├── js/main.js                     Menu, scroll-reveal, comparateur, lightbox, formulaire
├── fonts/                         Archivo + IBM Plex Sans (woff2 auto-hébergés)
├── img/                           Images responsives (WebP + fallback JPG, 480/960…)
│   └── brand/                     Logo, favicons, image Open Graph
├── favicon.ico  robots.txt  sitemap.xml  site.webmanifest
├── .htaccess  404.html          Redirections (www, anciennes URL Wix) + page d'erreur
├── assets-source/                 Photos & logo d'origine (NON déployés — sources de travail)
├── PHOTOS.md  DESIGN.md           Documentation de conception
└── README.md
```

> **À déployer** : tout sauf `assets-source/`, `PHOTOS.md`, `DESIGN.md`, `README.md`, `.claude/`.

## Déploiement (Hostinger / FTP)

1. Uploader le contenu du dossier (hors `assets-source/`) à la racine `public_html/`.
2. Vérifier que le domaine pointe bien dessus. Les chemins sont **absolus** (`/css/…`) : le site doit être servi depuis la **racine** du domaine.
3. Forcer le HTTPS.

Test en local : `python3 -m http.server 8787` dans le dossier, puis http://localhost:8787.

## Modifier les textes

Tout est en clair dans `index.html`. Les couleurs, tailles et espacements sont centralisés en variables CSS en haut de `css/styles.css` (`:root`).

## Remplacer / ajouter des photos

1. Déposer l'original dans `assets-source/`.
2. Générer les tailles responsives (script utilisé, nécessite Python + Pillow) :
   ```python
   from PIL import Image, ImageOps
   im = ImageOps.exif_transpose(Image.open("assets-source/MON-IMAGE.jpg")).convert("RGB")
   for w in (480, 960):
       h = round(im.height*w/im.width)
       r = im.resize((w, h), Image.LANCZOS)
       r.save(f"img/NOM-{w}.webp", "WEBP", quality=82, method=6)
       r.convert("RGB").save(f"img/NOM-{w}.jpg", "JPEG", quality=80, progressive=True, optimize=True)
   ```
3. Mettre à jour le `<picture>` correspondant dans `index.html` (srcset + `width`/`height`).

## Comparateur Avant / Après

- Un comparateur par chantier, dans un `.ba__panel` avec son onglet `.ba__tab` (attribut `data-panel` = `id` du panneau).
- Les deux images (`.compare__before` / `.compare__after`) doivent avoir **exactement les mêmes dimensions** et être prises **du même point de vue**, sinon l'effet est illisible.
- Pour ajouter un chantier : dupliquer le bloc `.ba__panel`, lui donner un nouvel `id`, ajouter l'onglet correspondant, mettre les images `avant-XXX` / `apres-XXX`.

Le comparateur utilise une **vraie paire alignée** fournie par le client (pelouse d'origine → terrasse carrelée terminée). Pour ajouter d'autres chantiers, dupliquer le bloc `.ba__panel` + l'onglet.

## Brancher le formulaire (Formspree)

1. Créer un formulaire gratuit sur https://formspree.io (associé à l'e-mail qui doit recevoir les demandes).
2. Récupérer l'ID (`https://formspree.io/f/XXXXXXX`).
3. Dans `index.html`, remplacer `[FORMSPREE_ID]` dans `action="https://formspree.io/f/[FORMSPREE_ID]"`.
   Tant que ce n'est pas fait, le formulaire renvoie un message invitant à appeler.
- Anti-spam : honeypot `_gotcha` déjà en place.

---

## ✅ Checklist des [À COMPLÉTER] avant mise en ligne

| Où | Quoi |
|----|------|
| `index.html` | `[FORMSPREE_ID]` → ID Formspree réel |
| `index.html` (section Avis) | `[LIEN_FICHE_GOOGLE]` → URL de la fiche Google Business |
| `mentions-legales.html` | Forme juridique, **SIRET**, TVA, directeur de publication |
| `mentions-legales.html` | Assurance décennale : **assureur + n° de contrat** |
| `mentions-legales.html` | **Hébergeur** (nom, adresse, téléphone) |
| `politique-confidentialite.html` | Nom du prestataire de formulaire + e-mail de contact RGPD |
| Global | Confirmer le domaine (`entreprise-felicioni.com`) dans `canonical`, `og:url`, `sitemap.xml`, `robots.txt` |
| `img/brand/og.jpg` | (optionnel) visuel Open Graph dédié si souhaité |

## Données de l'entreprise (intégrées)

- **Nom** : Entreprise Felicioni · **Tél** : 06 87 81 45 85
- **Adresse** : 2 Impasse du Chasselas, 31170 Tournefeuille
- **Horaires** : Lun–Ven 8h–18h · fermé sam/dim
- **Note** : 5,0 / 5 sur 19 avis Google (JSON-LD + hero)
- **Avis Google** (section `#avis`) : 18 cartes recopiées à la main depuis la fiche Google le 29/11/2026 (le 19ᵉ avis est une note sans texte). Photos de profil hébergées dans `img/avis/` (aucun appel à Google au chargement). Chaque `<time datetime>` porte une date approchée : `js/main.js` en tire « il y a X ». Nouvel avis : ajouter une carte `<li class="gr-card">` en tête de liste, sa photo dans `img/avis/`, puis passer le compteur à N+1 (meta description, og, twitter, JSON-LD `reviewCount`, hero, titre et encart de la section).
- **Zone** : Tournefeuille, Colomiers, Plaisance-du-Touch, Cugnaux, Blagnac, Toulouse ouest + limitrophes

## Visibilité dans les IA (30/11/2026)

- `llms.txt` à la racine : fiche d'identité et pages clés pour ChatGPT, Claude, Perplexity. À mettre à jour si le nombre d'avis, les prestations ou les pages changent.
- `robots.txt` autorise nommément les robots IA (OAI-SearchBot, GPTBot, ClaudeBot, PerplexityBot, Google-Extended…).
- Accueil : section FAQ `#faq` + JSON-LD `FAQPage` ; JSON-LD de l'entreprise enrichi (fondateur, date de création, SIRET, sameAs, catalogue de services).
- `ddc82d05b0b449ee9a06578c2cd537eb.txt` : clé IndexNow (Bing, source de ChatGPT et Copilot). Ne jamais la supprimer. Pour signaler une page nouvelle ou modifiée :
  `curl -X POST https://api.indexnow.org/indexnow -H 'Content-Type: application/json' -d '{"host":"entreprise-felicioni.com","key":"ddc82d05b0b449ee9a06578c2cd537eb","urlList":["https://entreprise-felicioni.com/..."]}'`
