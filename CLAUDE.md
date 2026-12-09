# CLAUDE.md — Contexte du projet Paris Batterie

Ce fichier est chargé automatiquement par Claude au début de chaque session sur
ce dépôt. Il permet de reprendre le travail sans réexpliquer le métier, les
règles légales ni les choix techniques.

## Le projet

Site vitrine de **Paris Batterie** : changement de batterie de voiture à
domicile, au travail ou au parking, à Paris et en petite couronne.

- Domaine : **parisbatterie.fr** (adresse canonique **sans www**, en HTTPS).
- Hébergement : **LWS** (hébergement mutualisé Apache, DNS `lwsdns.com`).
  **Ce n'est pas Cloudflare Pages** : pas de fichier `_headers`, les réglages
  serveur passent par `static/.htaccess`.
- Mise en ligne : **automatique depuis le 9 décembre 2026**. Un push sur
  `main` qui modifie `site/` lance la GitHub Action « Mise en ligne LWS »
  (`.github/workflows/deploy-lws.yml`) : elle envoie `site/` par FTP (lftp) à
  la racine web LWS, puis compare le site en ligne aux fichiers du dépôt.
  Gratuit (dépôt public). Secrets GitHub : `FTP_HOST`, `FTP_USER`,
  `FTP_PASSWORD`, `FTP_DIR` (saisis par l'utilisateur, jamais dans le chat).
  Sécurités : aucune suppression sur le serveur ; envoi annulé si `FTP_DIR`
  ne contient pas déjà `paris-75/` et `batterie-start-stop/`. Tant que les
  secrets manquent, l'action ne fait rien (avertissement) : envoi manuel du
  contenu de `site/` via le gestionnaire de fichiers LWS. **Conséquence :
  tout push sur `main` part en ligne. Vérifier avant de pousser.**
- Stack : HTML / CSS / JS natifs, générés par un petit script Python
  (`tools/build.py`). Aucune dépendance, aucun CDN, aucun framework.
- Dépôt : `karim-abbes/parisbatterie`.

## Identité légale et coordonnées (ne pas modifier sans confirmation de l'utilisateur)

| Champ | Valeur |
|---|---|
| Nom commercial | Paris Batterie |
| Éditeur | GGOAT, entrepreneur individuel (EI) |
| Nom et prénom de l'entrepreneur | Abdelkarim Chaati (confirmé par l'utilisateur le 7 décembre 2026) |
| SIRET | 510 542 533 00029 |
| Adresse | 52 allée du Luxembourg, 93320 Les Pavillons-sous-Bois |
| TVA | Franchise en base, art. 293 B du CGI : prix TTC, aucune TVA facturée |
| Téléphone et WhatsApp | 07 81 99 13 38 (+33 7 81 99 13 38), le même que la fiche Google |
| E-mail | contact@parisbatterie.fr (boîte existante) |
| Formulaire | Formspree `https://formspree.io/f/myewqqvl` (envoi en AJAX) |
| Fiche Google | https://maps.app.goo.gl/mFaKsCkPHjoSyPVQ8 |
| Hébergeur | LWS (Ligne Web Services), 10 rue Penthièvre, 75008 Paris, 01 77 62 30 03 |
| Médiateur | **Aucun affiché** (retiré le 7 décembre 2026, l'inscription CM2C n'était pas faite). L'obligation légale de proposer un médiateur demeure : à remettre quand l'utilisateur aura adhéré. |
| Google Ads | Compte 273-325-1821 (le même que Fortivan, campagne séparée), balise `AW-18109183112` |

## Offre et règles commerciales

- Services : fourniture et pose de batteries 12 V neuves de voiture, sur le
  lieu où se trouve le véhicule ; **redémarrage sur place au booster** avec
  test de la batterie, **à partir de 49 €** (prix ferme annoncé avant le
  départ). Pas de batterie de traction haute tension (hybrides, électriques).
- Zone : Paris (75), Hauts-de-Seine (92), Seine-Saint-Denis (93),
  Val-de-Marne (94). Grande couronne sur demande.
- Horaires affichés : 7 jours sur 7, de 7 h à 21 h. Délai : « en général
  moins de 2 h, selon disponibilités ». Durée : environ 30 minutes sur place.
- Prix TTC, déplacement compris : standard 169 €, standard grande capacité
  199 €, Start & Stop EFB 229 €, Start & Stop AGM jusqu'à 70 Ah 299 €,
  Start & Stop AGM 80 Ah et plus 349 € (Golf TDI, Classe A récente, berlines
  et SUV allemands), déplacement avec diagnostic sans remplacement 49 €,
  redémarrage à partir de 49 €. Même montant de 49 € si le client est
  absent ou annule après le départ. Pas de supplément soir, week-end, urgence.
- Paiement **après** l'intervention, sans acompte : carte sur place ou lien
  de paiement par SMS ; virement pour les professionnels.
- Batteries : **neuves, jamais reconditionnées**, Varta, Bosch ou autre
  marque adaptée au véhicule ; marque et référence sur la facture.
- Garantie : **2 ans pièces et main-d'œuvre** (garantie commerciale), en plus
  des garanties légales.
- Expérience : « remplacement de batteries à domicile en Île-de-France
  **depuis 2017** ». Ne pas écrire « depuis 10 ans » (faux).
- **Pourquoi deux prix AGM (décision du 9 décembre 2026)** : une AGM 80 Ah
  Varta coûte 147 à 214 € TTC en ligne, donc 299 € ne laissait presque plus
  de marge sur les grosses AGM. Prix identiques à ceux de
  batterie-start-and-stop.fr depuis le 09/12/2026 : tout changement de prix
  se répercute sur les deux sites. Clé `agm80` dans `CONFIG.prices`.
- Les prix sont centralisés dans `CONFIG` (`src/js/site.js`) **et** écrits en
  dur dans `tools/build.py` (tableaux, JSON-LD, CGV) et `static/llms.txt` :
  un changement de prix se fait aux trois endroits, puis on régénère.

## Ton et rédaction (décision de l'utilisateur)

- **Première personne : « je »**. C'est l'artisan qui parle (« Je viens là où
  est votre voiture »), jamais « nous » ni « notre technicien ».
- Écrire comme un artisan qui parle à quelqu'un en panne, stressé et méfiant.
  Phrases courtes, concrètes, pas de formules d'IA ni d'emphase commerciale.
- Méthode de **Romain Bouvet** (neuromarketing), appliquée sur chaque page :
  - **erreur de prédiction** : la fausse bonne idée du visiteur (câbles,
    assistance de l'assurance, batterie posée soi-même, voiture qui roule
    peu) ;
  - **peurs levées** : technicien qui ne vient pas, prix qui gonfle,
    batterie bas de gamme, électronique abîmée, « et si ce n'est pas la
    batterie » ;
  - **frictions retirées** : prix visible, appel en un clic, WhatsApp
    pré-rempli, voiture qu'on ne déplace pas ;
  - **aversion à la perte** : bloc « Attendre, ou régler ça aujourd'hui » ;
  - **projection après résolution** : bloc « 30 minutes plus tard ».
- **Intégrité** : aucun avis, chiffre ou témoignage inventé. Pas de schema
  `Review` ni `AggregateRating` (le site n'affiche qu'une sélection d'avis).
- **Avis** : la section `#avis` de l'accueil affiche les 2 avis Google les
  plus récents, recopiés tels quels, avec le critère affiché (« les plus
  récents »). Ne pas écrire « je ne les choisis pas ». Pas de lien vers la
  fiche Google pour l'instant (décision de l'utilisateur).
- Pas de photo d'intervention générée par IA présentée comme réelle. Les
  vraies photos et vidéos de clients viendront plus tard (avec l'accord
  écrit des clients, plaques floutées, sous-titres incrustés, vidéos
  compressées et chargées au clic).
- Typographie française : `tools/build.py` ajoute automatiquement l'espace
  insécable avant `? ! : ;` dans le texte des pages.

## Structure du dépôt

```
tools/build.py        générateur : gabarit commun + contenu des pages intérieures
src/html/accueil.html contenu de la page d'accueil (le <main>)
src/css/              fonts.css + base.css + pages.css → site/assets/css/site.css
src/js/site.js        CONFIG + code commun (appel, WhatsApp, suivi, menus)
src/js/home.js        accueil : voltmètre interactif, estimateur, formulaire
static/               copié tel quel : polices, image d'aperçu, .htaccess,
                      robots.txt, llms.txt
site/                 SITE GÉNÉRÉ, à envoyer chez LWS (ne pas éditer à la main)
```

Pages générées : `/`, `/batterie-start-stop/`, `/paris-75/`,
`/hauts-de-seine-92/`, `/seine-saint-denis-93/`, `/val-de-marne-94/`,
`/mentions-legales/`, `/cgv/`, `/confidentialite/`, `/404.html`. Le
`sitemap.xml` est généré avec elles.

## Comment modifier le site

1. Modifier la source : `tools/build.py` pour les pages intérieures, les
   textes légaux, le menu et le pied de page ; `src/html/accueil.html` pour
   l'accueil ; `src/css/` et `src/js/` pour le style et les scripts.
2. Régénérer : `python3 tools/build.py` (depuis la racine du dépôt).
3. Si `site.css`, `site.js` ou `home.js` a changé, incrémenter `V` en tête de
   `tools/build.py` (cache navigateur de 7 jours).
4. Vérifier le rendu (voir plus bas), puis committer **les sources et
   `site/`** ensemble.
5. Pousser sur `main` : l'action « Mise en ligne LWS » envoie le site, puis
   contrôler qu'elle est verte (`gh api repos/karim-abbes/parisbatterie/actions/runs?per_page=1`).
   Un fichier supprimé du dépôt reste sur le serveur : le retirer à la main
   chez LWS.

## Règles techniques

- **Liens internes en chemin absolu et URL propre** : `/paris-75/`,
  `/#tarifs`, jamais `index.html` ni `../`.
- **Polices auto-hébergées** (`static/assets/fonts/`, Barlow et Barlow
  Condensed, OFL). Ne jamais remettre Google Fonts.
- Dans le CSS commun, les URL de polices sont **absolues** (`/assets/fonts/…`).
  En relatif, elles casseraient depuis `/assets/css/`.
- **Google Ads (depuis le 7 décembre 2026)** : balise `gtag.js` dans le
  `<head>` (constante `GTAG` de `tools/build.py`), **Consent Mode v2 en mode
  avancé** : tout refusé par défaut, bandeau Refuser/Accepter de même poids
  (`site.js`), choix gardé dans `localStorage` (`pb_consent`), lien « Gérer
  les cookies » dans le pied de page. Les conversions sont **toujours**
  envoyées (`track()` dans `site.js`) : sans accord, Google ne reçoit qu'un
  signal sans cookie. Ne jamais remettre de condition de consentement devant
  l'envoi. Libellés de conversion dans `CONFIG.ads.labels` (`call_click`,
  `whatsapp_click`, `generate_lead`) ; un libellé vide = rien n'est envoyé.
  Tout changement de mesure se fait avec la mise à jour de `/confidentialite/`.
- Actions de conversion Google Ads (créées le 7 décembre 2026, catégorie
  « Contact », valeur 40 €, une par clic) : « PB - Clic appel »,
  « PB - Clic WhatsApp », « PB - Formulaire rappel ». L'objectif « Contact »
  n'est pas un objectif par défaut du compte : la campagne Paris Batterie
  l'utilise seule, les campagnes Fortivan n'en dépendent pas.
- Campagne « PB - Recherche IDF - Batterie » (créée le 7 décembre 2026 par
  script, **en pause**) : Recherche seule, sans partenaires, 20 €/jour, CPC
  manuel, Île-de-France (présence), 7 h–21 h, −30 % ordinateur, objectif
  « Contact » seul, 8 groupes / 55 mots-clés / 8 annonces responsives,
  60 exclusions, 6 accroches, 4 liens annexes, appel. Contenu dans `ads/`.
- Pas de CSP pour l'instant (volontaire). Si on en ajoute une plus tard,
  prévoir les domaines Google Ads réels (dont `www.google.fr` et
  `googleads.g.doubleclick.net`) et tester dans la console du navigateur.
- SEO : titres de page de 60 caractères maximum, une description unique par
  page, un seul `h1`, JSON-LD valide (`AutoRepair`, `Service`, `FAQPage`,
  `BreadcrumbList`). La FAQ JSON-LD de l'accueil est extraite automatiquement
  du HTML visible : ne pas la recopier à la main.
- **Pages départements** : chacune doit garder un contenu réellement propre
  (idée reçue locale, situations, villes, FAQ). Pas de pages clones où seul
  le nom change, sinon Google les traite comme des pages satellites.
- GEO / IA : tout le texte est présent dans le HTML au chargement ;
  `static/llms.txt` résume le service et liste les pages. Le mettre à jour
  quand l'offre change.

## Vérifier avant livraison

- Servir `site/` en local (`python3 -m http.server` dans `site/`) et contrôler
  chaque page à 360, 390, 768, 1024 et 1440 px de large : pas de débordement
  horizontal (`scrollWidth` égal à la largeur), aucune erreur JavaScript,
  polices chargées, JSON-LD qui se parse.
- Mobile : un seul bouton « Menu » dans l'en-tête, la barre du bas
  « Appeler » + « WhatsApp ».
- Tester le formulaire en interceptant la requête Formspree (ne pas envoyer de
  fausse demande réelle).

## Pièges déjà rencontrés

- `_headers` ne sert à rien chez LWS (c'est un fichier Cloudflare Pages).
- `.htaccess` est un fichier caché : certains gestionnaires de fichiers ne
  l'envoient pas. Vérifier qu'il est bien sur le serveur.
- LWS place un `robots.txt` par défaut avec `Crawl-delay: 60` : il doit être
  écrasé par celui du dépôt.
- `www.parisbatterie.fr` et `parisbatterie.fr` répondaient tous les deux :
  `.htaccess` redirige en 301 vers l'adresse sans www.
- lftp : `-e` n'exécute pas un bloc de commandes sur plusieurs lignes (rien
  n'est envoyé, sans erreur) ; et `cat` d'un fichier absent reste bloqué.
  Garder les commandes sur une ligne et `cmd:fail-exit yes`.
- Ouvrir une page en double-cliquant le fichier (`file://`) casse les chemins
  absolus (`/assets/…`) : toujours tester via un petit serveur local.

## Reste à faire (côté utilisateur)

- Adhérer à un médiateur de la consommation, puis le remettre dans les
  mentions légales et les CGV.
- Relecture juridique des CGV (droit de rétractation, garantie).
- Ajouter le site dans Google Search Console, envoyer `sitemap.xml`, mettre le
  lien du site sur la fiche Google.
- Plus tard : vraies photos et vidéos clients, avis Google, pages par ville
  pour les villes qui ont du volume de recherche.

## Historique

- Première version : une page unique (logo PB tricolore, voltmètre
  interactif), mise en ligne le 1er décembre 2026.
- Une version « premium » avec animation 3D au défilement (three.js) a été
  faite puis **écartée** par l'utilisateur au profit de la version simple.
  Elle n'est pas dans ce dépôt.
- 1er décembre 2026 : passage au site multipage (accueil, Start & Stop,
  4 départements, pages légales), rédaction en « je ».
- 7 décembre 2026 : balise Google Ads + bandeau de consentement, offre
  redémarrage (à partir de 49 €), 2 avis Google, nom de l'entrepreneur,
  médiateur retiré.
- 9 décembre 2026 : la ligne AGM se divise en deux (jusqu'à 70 Ah 299 €,
  80 Ah et plus 349 €), alignée sur batterie-start-and-stop.fr. Mise en
  ligne automatique par GitHub Action (FTP vers LWS).

## Infrastructure partagée (règle du playbook)

Avant de toucher à la mise en ligne (branche de production, Cloudflare, GitHub Actions), au VPS, aux DNS ou aux comptes : lire `CATALOGUE.md` du dépôt `karim-abbes/playbook` (https://github.com/karim-abbes/playbook) et signaler à Karim tout impact possible sur une autre activité, avant d'agir.
