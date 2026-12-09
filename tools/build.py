#!/usr/bin/env python3
"""Génère le site Paris Batterie (pages statiques) dans out/.
Usage : python3 tools/build.py   (depuis la racine du dépôt)
"""
import json, os, re, shutil, html as H
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
SITE = "https://parisbatterie.fr"
TODAY = date.today().isoformat()  # date des <lastmod> du sitemap
V = "20261209a"  # version des fichiers CSS/JS (à changer après modification)
TEL_I, TEL_D, EMAIL = "+33781991338", "07 81 99 13 38", "contact@parisbatterie.fr"
BIZ_ID = SITE + "/#entreprise"
ADS_ID = "AW-18109183112"  # compte Google Ads (le même que Fortivan, campagne séparée)

# Consent Mode v2 (mode avancé) : tout est refusé par défaut, la balise n'écrit
# aucun cookie tant que le visiteur n'a pas accepté dans le bandeau (site.js).
GTAG = f"""<script>
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
(function(){{var c=null;try{{c=localStorage.getItem("pb_consent");}}catch(e){{}}var g=c==="granted"?"granted":"denied";
gtag("consent","default",{{ad_storage:g,ad_user_data:g,ad_personalization:g,analytics_storage:g,wait_for_update:500}});}})();
gtag("set","ads_data_redaction",true);gtag("set","url_passthrough",true);
gtag("js",new Date());gtag("config","{ADS_ID}");
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={ADS_ID}"></script>
"""

ICON_TEL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>'
ICON_WA = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
LOGO = ('<svg class="logo-mark" viewBox="0 0 62 40" aria-hidden="true"><clipPath id="pbc"><rect width="62" height="40" rx="7"/></clipPath>'
        '<g clip-path="url(#pbc)"><rect width="25" height="40" fill="#0055A4"/><rect x="25" width="12" height="40" fill="#fff"/><rect x="37" width="25" height="40" fill="#E1000F"/></g>'
        '<text x="12.5" y="28.5" text-anchor="middle">P</text><text x="49.5" y="28.5" text-anchor="middle">B</text></svg>')
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3CclipPath id='c'%3E%3Crect y='8' width='64' height='48' rx='8'/%3E%3C/clipPath%3E"
           "%3Cg clip-path='url(%23c)'%3E%3Crect y='8' width='26' height='48' fill='%230055A4'/%3E%3Crect x='26' y='8' width='12' height='48' fill='%23fff'/%3E%3Crect x='38' y='8' width='26' height='48' fill='%23E1000F'/%3E%3C/g%3E"
           "%3Ctext x='13' y='42' font-family='Arial,sans-serif' font-weight='700' font-size='26' fill='%23fff' text-anchor='middle'%3EP%3C/text%3E"
           "%3Ctext x='51' y='42' font-family='Arial,sans-serif' font-weight='700' font-size='26' fill='%23fff' text-anchor='middle'%3EB%3C/text%3E%3C/svg%3E")

DEPTS = [
    ("paris-75", "Paris", "75"),
    ("hauts-de-seine-92", "Hauts-de-Seine", "92"),
    ("seine-saint-denis-93", "Seine-Saint-Denis", "93"),
    ("val-de-marne-94", "Val-de-Marne", "94"),
]

# ------------------------------------------------------------------ gabarit
def head(p):
    url = SITE + p["path"]
    ld = json.dumps({"@context": "https://schema.org", "@graph": p["ld"]}, ensure_ascii=False, indent=1)
    robots = "noindex, follow" if p.get("noindex") else "index, follow, max-image-preview:large"
    canon = "" if p.get("noindex") else f'<link rel="canonical" href="{url}">\n'
    extra_head = p.get("extra_head", "")
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#17345F">
<title>{H.escape(p["title"])}</title>
<meta name="description" content="{H.escape(p["desc"])}">
{canon}<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Paris Batterie">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{H.escape(p.get("og_title", p["title"]))}">
<meta property="og:description" content="{H.escape(p["desc"])}">
<meta property="og:image" content="{SITE}/assets/images/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{GTAG}<link rel="icon" href="{FAVICON}">
<link rel="preload" href="/assets/fonts/barlow-condensed-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={V}">
<script type="application/ld+json">
{ld}
</script>
{extra_head}</head>
"""

def nav(cur):
    def a(href, label):
        cur_attr = ' aria-current="page"' if href == cur else ""
        return f'<a href="{href}"{cur_attr}>{label}</a>'
    zones = "".join(a(f"/{s}/", f"{n} ({c})") for s, n, c in DEPTS)
    zones_m = "".join(f'<a class="sub" href="/{s}/">{n} ({c})</a>' for s, n, c in DEPTS)
    return f"""<div class="top"><div class="wrap">
  <span><strong>Ouvert tous les jours</strong> de 7 h à 21 h</span>
  <span class="hide-s">Paris, Hauts-de-Seine, Seine-Saint-Denis, Val-de-Marne</span>
</div></div>

<header class="site"><div class="wrap">
  <a class="logo" href="/" aria-label="Paris Batterie, accueil">
    {LOGO}
    <span class="logo-txt"><b>Paris Batterie</b>Changement de batterie à domicile</span>
  </a>
  <nav class="mainnav" aria-label="Navigation principale">
    {a("/#tarifs", "Tarifs")}
    {a("/batterie-start-stop/", "Start &amp; Stop")}
    <details><summary>Zones</summary><div class="panel">{zones}</div></details>
    {a("/#faq", "Questions")}
  </nav>
  <a class="btn btn-call head-call js-call" href="tel:{TEL_I}" data-src="header">{ICON_TEL}<span class="js-phone-display">{TEL_D}</span></a>
  <details class="mobmenu"><summary><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>Menu</summary>
    <nav class="panel" aria-label="Menu">
      <a href="/">Accueil</a><a href="/#tarifs">Tarifs</a><a href="/batterie-start-stop/">Batterie Start &amp; Stop</a><span class="label">Zones d'intervention</span>{zones_m}<a href="/#faq">Questions fréquentes</a><a href="/#contact">Être rappelé</a>
    </nav>
  </details>
</div></header>
"""

def footer():
    zones = "".join(f'<li><a href="/{s}/">Batterie à domicile {n} ({c})</a></li>' for s, n, c in DEPTS)
    return f"""<footer>
  <div class="wrap">
    <div>
      <h2>Paris Batterie</h2>
      <p>Changement de batterie de voiture à domicile, au travail ou au parking, en Île-de-France depuis 2017.</p>
      <p>Tous les jours de 7 h à 21 h.</p>
      <p><a class="js-call" href="tel:{TEL_I}" data-src="footer"><span class="js-phone-display">{TEL_D}</span></a> · <a class="js-wa" href="https://wa.me/33781991338" data-src="footer">WhatsApp</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
    <div>
      <h2>Zones</h2>
      <ul>{zones}</ul>
    </div>
    <div>
      <h2>Le service</h2>
      <ul>
        <li><a href="/#tarifs">Tarifs</a></li>
        <li><a href="/batterie-start-stop/">Batterie Start &amp; Stop</a></li>
        <li><a href="/#deroule">Comment ça se passe</a></li>
        <li><a href="/#faq">Questions fréquentes</a></li>
        <li><a href="/#avis">Avis clients</a></li>
      </ul>
    </div>
    <div>
      <h2>Informations</h2>
      <ul>
        <li><a href="/mentions-legales/">Mentions légales</a></li>
        <li><a href="/cgv/">Conditions générales de vente</a></li>
        <li><a href="/confidentialite/">Confidentialité</a></li>
        <li><a href="/confidentialite/#cookies" class="js-cookies">Gérer les cookies</a></li>
      </ul>
    </div>
    <p class="copy">© {date.today().year} Paris Batterie. Prix TTC, TVA non applicable (art. 293 B du CGI).</p>
  </div>
</footer>

<nav class="dock" aria-label="Contact rapide">
  <a class="btn btn-call js-call" href="tel:{TEL_I}" data-src="dock">{ICON_TEL}Appeler</a>
  <a class="btn btn-wa js-wa" href="https://wa.me/33781991338" data-src="dock">WhatsApp</a>
</nav>
"""

def nbsp_fr(html):
    """Espace insécable avant ? ! : ; et après « (typographie française), dans le texte seulement."""
    def fix(m):
        t = re.sub(r" ([?!:;»])", r"&nbsp;\1", m.group(1))
        t = t.replace("« ", "«&nbsp;")
        return ">" + t + "<"
    return re.sub(r">([^<]+)<", fix, html)

def page(p):
    body_attr = f' data-zone="{H.escape(p["zone"])}"' if p.get("zone") else ""
    scripts = f'<script src="/assets/js/site.js?v={V}"></script>\n' + p.get("scripts", "")
    body = nbsp_fr(nav(p["path"]) + "\n<main>\n" + p["main"] + "\n</main>\n\n" + footer())
    return head(p) + f"<body{body_attr}>\n\n" + body + "\n" + scripts + "</body>\n</html>\n"

def write(path, content):
    fp = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(content)

# ------------------------------------------------------------------ blocs réutilisables
def crumbs_html(items):
    lis = []
    for i, (label, href) in enumerate(items):
        lis.append(f'<li><a href="{href}">{label}</a></li>' if i < len(items) - 1 else f'<li aria-current="page">{label}</li>')
    return '<nav class="crumbs" aria-label="Fil d\'Ariane"><ol>' + "".join(lis) + "</ol></nav>"

def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": re.sub("<[^>]+>", "", H.unescape(l)), "item": SITE + h}
        for i, (l, h) in enumerate(items)]}

def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faq]}

def faq_html(faq, title="Questions fréquentes"):
    items = "".join(f"<details><summary>{H.escape(q).replace(' ?', '&nbsp;?')}</summary><p>{a}</p></details>" for q, a in faq)
    return f"""<section class="block alt" id="faq" aria-labelledby="h-faq">
  <div class="wrap">
    <div class="sec-head"><h2 id="h-faq">{title}</h2></div>
    <div class="faq">{items}</div>
  </div>
</section>"""

def hero(crumbs, kicker, h1, sub, side_title, side_price, side_note, zone_src):
    return f"""<section class="hero inner" aria-labelledby="h1">
  <div class="wrap hero-grid">
    <div class="plaque">
      <i class="rivet r1"></i><i class="rivet r2"></i><i class="rivet r3"></i><i class="rivet r4"></i>
      <div class="plaque-in">
        {crumbs_html(crumbs)}
        <p class="plaque-num">{kicker}</p>
        <h1 id="h1">{h1}</h1>
        <p class="hero-sub">{sub}</p>
        <div class="hero-ctas">
          <a class="btn btn-call js-call" href="tel:{TEL_I}" data-src="hero-{zone_src}">{ICON_TEL}Appeler maintenant</a>
          <a class="btn btn-ghost js-wa" href="https://wa.me/33781991338" data-src="hero-{zone_src}">{ICON_WA}Prix exact par WhatsApp</a>
        </div>
      </div>
    </div>
    <div class="side">
      <div class="fiche">
        <p class="from">{side_title}</p>
        <p class="big">{side_price}</p>
        <p>{side_note}</p>
      </div>
      <ul class="assur">
        <li>{CHECK}Prix ferme annoncé avant que je parte</li>
        <li>{CHECK}Rien à payer avant que la voiture démarre</li>
        <li>{CHECK}Garantie 2 ans pièces et main-d'œuvre</li>
      </ul>
    </div>
  </div>
</section>"""

def steps_block(bg=""):
    return f"""<section class="block {bg}" id="deroule" aria-labelledby="h-deroule">
  <div class="wrap">
    <div class="sec-head"><h2 id="h-deroule">Comment ça se passe</h2></div>
    <ol class="steps">
      <li><h3>Vous m'appelez</h3><p>Ou vous m'envoyez votre plaque d'immatriculation sur WhatsApp. Avec la plaque, je sais quelle batterie demande votre voiture.</p></li>
      <li><h3>Je vous donne le prix et l'heure</h3><p>Un forfait ferme et une heure d'arrivée, avant de partir. Pas de surprise une fois sur place.</p></li>
      <li><h3>Je change la batterie</h3><p>Je teste d'abord batterie, démarreur et alternateur. Puis je pose la neuve, réglages conservés. Environ 30 minutes.</p></li>
      <li><h3>Vous payez quand elle démarre</h3><p>Carte bancaire sur place ou lien de paiement par SMS. La facture arrive par e-mail.</p></li>
    </ol>
  </div>
</section>"""

def prices_block(bg="", title="Les prix, déplacement compris"):
    return f"""<section class="block {bg}" id="tarifs" aria-labelledby="h-tarifs">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="h-tarifs">{title}</h2>
      <p class="lead">Le prix dépend seulement de la batterie que demande votre voiture. Je vous le confirme avec la plaque, avant de partir.</p>
    </div>
    <table class="tarifs">
      <thead><tr><th scope="col">Batterie</th><th scope="col">Pour quelles voitures</th><th scope="col">Forfait posé</th></tr></thead>
      <tbody>
        <tr><th scope="row">Standard<span>Plomb classique</span></th><td>Citadines et compactes sans Start &amp; Stop</td><td class="p"><span data-price="std">169</span> €</td></tr>
        <tr><th scope="row">Standard grande capacité<span>Plomb classique, 70 Ah et plus</span></th><td>Berlines, SUV, monospaces, utilitaires et diesels sans Start &amp; Stop</td><td class="p"><span data-price="big">199</span> €</td></tr>
        <tr><th scope="row">Start &amp; Stop EFB<span>Batterie renforcée</span></th><td>La plupart des voitures Start &amp; Stop</td><td class="p"><span data-price="efb">229</span> €</td></tr>
        <tr><th scope="row">Start &amp; Stop AGM<span>Haute performance, jusqu'à 70 Ah</span></th><td>Récupération d'énergie au freinage, premium, beaucoup d'hybrides</td><td class="p"><span data-price="agm">299</span> €</td></tr>
        <tr><th scope="row">Start &amp; Stop AGM grande capacité<span>Haute performance, 80 Ah et plus</span></th><td>Golf TDI, Classe A récente, berlines et SUV allemands</td><td class="p"><span data-price="agm80">349</span> €</td></tr>
      </tbody>
    </table>
    <div class="inclus">
      <ul>
        <li>{CHECK}Batterie neuve Varta, Bosch ou autre marque adaptée au véhicule</li>
        <li>{CHECK}Déplacement compris</li>
        <li>{CHECK}Test batterie, démarreur et alternateur</li>
        <li>{CHECK}Réglages conservés pendant l'échange</li>
        <li>{CHECK}Déclaration de la batterie sur les Start &amp; Stop</li>
        <li>{CHECK}Ancienne batterie reprise et recyclée</li>
        <li>{CHECK}Garantie 2 ans pièces et main-d'œuvre</li>
        <li>{CHECK}Facture avec marque et référence de la batterie</li>
      </ul>
      <div class="note-prix">
        <p><b>Le prix annoncé est le prix payé.</b> Pas de frais de déplacement en plus, pas de supplément le soir, le week-end ou en urgence.</p>
        <p>Si mon test montre que la batterie est bonne, je ne la change pas. Vous payez seulement le déplacement avec diagnostic&nbsp;: <span data-price="diag">49</span> €.</p>
      </div>
    </div>
    <div class="redem" id="redemarrage">
      <h3>Juste besoin de redémarrer&nbsp;?</h3>
      <p>Phares oubliés, voiture restée longtemps au parking&nbsp;: la batterie est vide mais pas forcément morte. Je viens la redémarrer au booster et je la teste sur place. Si elle est usée, je vous le dis et vous décidez&nbsp;; si elle est bonne, vous repartez.</p>
      <p class="redem-prix">Redémarrage sur place <b>à partir de <span data-price="restart">49</span> €</b>, prix ferme annoncé avant que je parte.</p>
    </div>
  </div>
</section>"""

def qui_block(bg=""):
    return f"""<section class="block {bg}" id="qui" aria-labelledby="h-qui">
  <div class="wrap qui">
    <div>
      <h2 id="h-qui">Qui vient chez vous</h2>
      <p class="quote">Je change des batteries à domicile en Île-de-France depuis 2017. C'est moi qui réponds au téléphone, et moi qui viens.</p>
      <p>Une panne de batterie, c'est le moment où l'on a peur de tomber sur n'importe qui. Alors voici exactement ce à quoi vous pouvez vous attendre avec moi.</p>
    </div>
    <ul class="checks">
      <li>{CHECK}<span><b>Une batterie neuve, jamais reconditionnée.</b> Varta, Bosch ou une autre marque adaptée à votre voiture. La marque et la référence sont écrites sur la facture.</span></li>
      <li>{CHECK}<span><b>Le prix avant le déplacement.</b> Je ne découvre pas le tarif une fois devant la voiture, et vous non plus.</span></li>
      <li>{CHECK}<span><b>Un test avant de changer quoi que ce soit.</b> Si la batterie est bonne, je vous le dis et je ne la remplace pas.</span></li>
      <li>{CHECK}<span><b>Vos réglages conservés.</b> Je branche un maintien de mémoire : radio, heure, sièges et GPS restent en place.</span></li>
      <li>{CHECK}<span><b>2 ans de garantie, pièces et main-d'œuvre.</b> Si la batterie lâche pendant cette période, je reviens.</span></li>
      <li>{CHECK}<span><b>Vous payez à la fin.</b> Quand le moteur tourne, pas avant.</span></li>
    </ul>
  </div>
</section>"""

def vs_block(wait_items, call_items, bg="", title="Attendre, ou régler ça aujourd'hui"):
    w = "".join(f"<li>{x}</li>" for x in wait_items)
    c = "".join(f"<li>{x}</li>" for x in call_items)
    return f"""<section class="block {bg}" id="attendre" aria-labelledby="h-vs">
  <div class="wrap">
    <div class="sec-head"><h2 id="h-vs">{title}</h2></div>
    <div class="vs">
      <div class="wait"><h3>Si vous attendez</h3><ul>{w}</ul></div>
      <div class="call"><h3>Si vous m'appelez</h3><ul>{c}</ul></div>
    </div>
  </div>
</section>"""

WAIT_DEFAULT = [
    "Une batterie à plat ne se recharge pas toute seule. Demain matin, la voiture ne démarrera pas davantage.",
    "Des câbles ou un booster la relancent pour la journée. Si elle est usée, elle vous lâche à nouveau au prochain froid.",
    "La dépanneuse remorque la voiture au garage. Ensuite il faut y retourner, attendre, payer la batterie au tarif de l'atelier.",
    "Une batterie qui reste vide plusieurs jours s'abîme encore plus. Elle ne se rattrape pas toujours.",
]
CALL_DEFAULT = [
    "Vous connaissez le prix en deux minutes, au téléphone.",
    "Je viens là où est la voiture. Pas besoin de la déplacer.",
    "Environ 30 minutes sur place, et elle redémarre.",
    "Batterie neuve, garantie 2 ans pièces et main-d'œuvre, facture par e-mail.",
]

def apres_block(text, bg=""):
    return f"""<section class="block {bg}" aria-labelledby="h-apres">
  <div class="wrap">
    <div class="apres">
      <h2 id="h-apres">30 minutes plus tard</h2>
      <p>{text}</p>
    </div>
  </div>
</section>"""

APRES_DEFAULT = ("Le moteur tourne du premier coup. Au premier feu rouge, le Start &amp; Stop coupe le moteur comme avant. "
                 "La radio est sur votre station, l'heure est juste. La facture est dans vos e-mails, l'ancienne batterie est partie avec moi. "
                 "Vous reprenez votre journée là où elle s'était arrêtée.")

def links_block(cur, bg="", title="Je viens aussi"):
    items = []
    for s, n, c in DEPTS:
        if f"/{s}/" == cur:
            continue
        items.append(f'<a href="/{s}/">Batterie à domicile {n}<span>Département {c}, même forfait, déplacement compris</span></a>')
    if cur != "/batterie-start-stop/":
        items.append('<a href="/batterie-start-stop/">Batterie Start &amp; Stop<span>EFB ou AGM, déclarée à la voiture</span></a>')
    return f"""<section class="block {bg}" aria-labelledby="h-links">
  <div class="wrap">
    <div class="sec-head"><h2 id="h-links">{title}</h2></div>
    <div class="links">{''.join(items)}</div>
  </div>
</section>"""

def cta_band(title, lead, src):
    return f"""<section class="block cta-band" id="contact" aria-labelledby="h-cta">
  <div class="wrap">
    <h2 id="h-cta">{title}</h2>
    <p class="lead">{lead}</p>
    <div class="row">
      <a class="btn btn-call js-call" href="tel:{TEL_I}" data-src="cta-{src}">{ICON_TEL}<span class="js-phone-display">{TEL_D}</span></a>
      <a class="btn btn-ghost js-wa" href="https://wa.me/33781991338" data-src="cta-{src}">{ICON_WA}Envoyer ma plaque sur WhatsApp</a>
    </div>
  </div>
</section>"""

def service_ld(path, name, area):
    return {"@type": "Service", "@id": SITE + path + "#service", "name": name,
            "serviceType": "Remplacement de batterie automobile à domicile",
            "provider": {"@id": BIZ_ID}, "areaServed": area,
            "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": "169", "highPrice": "349", "offerCount": "5"}}

# ------------------------------------------------------------------ pages départements
DEPT_CONTENT = {
"paris-75": dict(
    name="Paris", code="75", area={"@type": "City", "name": "Paris"},
    title="Batterie de voiture à domicile à Paris | Paris Batterie",
    desc="Batterie à plat à Paris ? Je change votre batterie dans la rue ou au parking, dans les 20 arrondissements. Prix ferme annoncé avant, paiement après. 7 j/7.",
    h1="Changement de batterie à domicile à Paris",
    sub="Dans les 20 arrondissements, dans la rue ou au parking souterrain. Je change la batterie sur place, vous n'avez pas à bouger la voiture.",
    why_t="À Paris, une batterie lâche souvent pour une raison simple",
    why=["Beaucoup de voitures parisiennes roulent peu : quelques trajets courts dans la semaine, puis plusieurs jours garées. L'alternateur n'a pas le temps de recharger la batterie. Elle se vide petit à petit, et le premier matin froid, elle ne démarre plus.",
         "Le réflexe, c'est de demander des câbles à un voisin. Ça repart. Mais une batterie qui s'est vidée plusieurs fois a perdu une partie de sa capacité. Elle recommencera, souvent au pire moment.",
         "C'est pour ça que je mesure avant de changer : si la batterie est encore bonne, je vous le dis."],
    cases=[("Au parking souterrain", "Je descends si le parking est accessible. Indiquez-moi le niveau et la hauteur maximale à l'entrée. S'il n'y a pas de réseau en bas, on règle le paiement en remontant."),
           ("Dans la rue, garée serrée", "Pas besoin de sortir la voiture de sa place. Je travaille capot ouvert, environ 30 minutes, sans gêner la circulation."),
           ("Devant le bureau", "Vous descendez quelques minutes au début et à la fin, ou vous me laissez la clé et réglez par lien SMS.")],
    villes=["Paris 1er", "Paris 2e", "Paris 3e", "Paris 4e", "Paris 5e", "Paris 6e", "Paris 7e", "Paris 8e", "Paris 9e", "Paris 10e",
            "Paris 11e", "Paris 12e", "Paris 13e", "Paris 14e", "Paris 15e", "Paris 16e", "Paris 17e", "Paris 18e", "Paris 19e", "Paris 20e"],
    villes_t="Les 20 arrondissements",
    wait=["Une batterie à plat ne se recharge pas toute seule, même si la voiture reste garée.",
          "Faire venir une dépanneuse dans une rue étroite ou un parking bas de plafond, c'est souvent compliqué. Et il faut ensuite récupérer la voiture au garage.",
          "Des câbles la relancent pour la journée. Si elle est usée, elle vous lâche au prochain froid.",
          "Une batterie qui reste vide plusieurs jours s'abîme encore plus."],
    faq=[("Intervenez-vous dans tous les arrondissements de Paris ?", "Oui, du 1er au 20e, au même prix. Le déplacement est compris dans le forfait."),
         ("Pouvez-vous venir dans un parking souterrain ?", "Oui, s'il est accessible. Donnez-moi le niveau et la hauteur maximale à l'entrée. Vous devez être présent ou m'ouvrir l'accès."),
         ("Faut-il déplacer la voiture ?", "Non. Je change la batterie là où la voiture est garée."),
         ("Est-ce plus cher à Paris ?", "Non. Le forfait est le même dans toute la zone : batterie, déplacement, pose, déclaration Start &amp; Stop et reprise de l'ancienne batterie.")],
    apres="Le moteur tourne. Vous sortez de la place sans avoir attendu de dépanneuse ni pris rendez-vous au garage. La radio est sur votre station, la facture dans vos e-mails, l'ancienne batterie est partie avec moi."),
"hauts-de-seine-92": dict(
    name="Hauts-de-Seine", code="92", area={"@type": "AdministrativeArea", "name": "Hauts-de-Seine"},
    title="Batterie à domicile Hauts-de-Seine (92) | Paris Batterie",
    desc="Batterie à plat dans le 92 ? Je change votre batterie à domicile, au bureau ou au parking : Boulogne, Nanterre, Courbevoie… Prix annoncé avant, paiement après.",
    h1="Changement de batterie à domicile dans les Hauts-de-Seine",
    sub="Chez vous, au parking de la résidence ou devant le bureau. Je change la batterie sur place, de Boulogne-Billancourt à Gennevilliers.",
    why_t="L'assistance de l'assurance ne règle pas toujours le problème",
    why=["Quand la voiture ne démarre pas, beaucoup appellent l'assistance de leur assurance. Elle envoie une dépanneuse qui relance la voiture, ou qui l'emmène au garage.",
         "Si la batterie est simplement à plat, ça suffit. Si elle est usée, la panne revient dans les jours qui suivent, et il faudra la changer quand même, souvent au garage, au tarif de l'atelier.",
         "Je fais l'inverse : je teste d'abord, et si la batterie est en fin de vie, je la change sur place, au prix annoncé au téléphone."],
    cases=[("Parking de résidence", "Donnez-moi le code ou descendez m'ouvrir. Je travaille sur la place, sans déplacer la voiture."),
           ("Parking de bureau", "À La Défense, à Issy ou à Boulogne, je viens si le parking est accessible aux visiteurs ou si vous venez m'ouvrir."),
           ("Voiture de société", "La facture est au nom de votre entreprise. Pour plusieurs véhicules, demandez-moi un tarif.")],
    villes=["Antony", "Asnières-sur-Seine", "Bagneux", "Bois-Colombes", "Boulogne-Billancourt", "Bourg-la-Reine", "Châtenay-Malabry", "Châtillon",
            "Chaville", "Clamart", "Clichy", "Colombes", "Courbevoie", "Fontenay-aux-Roses", "Garches", "Gennevilliers", "Issy-les-Moulineaux",
            "La Garenne-Colombes", "Le Plessis-Robinson", "Levallois-Perret", "Malakoff", "Meudon", "Montrouge", "Nanterre", "Neuilly-sur-Seine",
            "Puteaux", "Rueil-Malmaison", "Saint-Cloud", "Sceaux", "Sèvres", "Suresnes", "Vanves", "Vaucresson", "Ville-d'Avray", "Villeneuve-la-Garenne"],
    villes_t="Les villes où j'interviens dans le 92",
    wait=WAIT_DEFAULT,
    faq=[("Venez-vous à La Défense ?", "Oui, si le parking est accessible aux visiteurs ou si vous venez m'ouvrir. Indiquez-moi le niveau et la hauteur maximale."),
         ("Mon assurance a une assistance. Pourquoi vous appeler ?", "L'assistance relance la voiture ou la remorque. Si la batterie est usée, il faudra la changer quand même. Moi, je la teste et je la change sur place, au prix annoncé."),
         ("La facture peut-elle être au nom de ma société ?", "Oui. Indiquez-moi la raison sociale et l'adresse de facturation, je vous l'envoie par e-mail."),
         ("Intervenez-vous dans tout le 92 ?", "Oui, dans tout le département, au même forfait, déplacement compris.")],
    apres="Le moteur tourne. Vous partez au travail avec un peu de retard, mais sans remorquage ni rendez-vous au garage. La facture est dans vos e-mails, l'ancienne batterie est partie avec moi."),
"seine-saint-denis-93": dict(
    name="Seine-Saint-Denis", code="93", area={"@type": "AdministrativeArea", "name": "Seine-Saint-Denis"},
    title="Batterie à domicile Seine-Saint-Denis (93) | Paris Batterie",
    desc="Batterie à plat dans le 93 ? Je change votre batterie à domicile dès 7 h : Montreuil, Saint-Denis, Bobigny, Aulnay… Prix annoncé avant, paiement après.",
    h1="Changement de batterie à domicile en Seine-Saint-Denis",
    sub="Devant chez vous, au parking de la résidence ou au box, dès 7 h. Mon entreprise est domiciliée aux Pavillons-sous-Bois.",
    why_t="Des câbles, ça dépanne. Ça ne répare pas",
    why=["Le premier réflexe quand la voiture ne démarre pas, c'est de sortir les câbles ou un booster. La voiture repart, et on pense que c'est réglé.",
         "Si la batterie était juste vidée par des phares oubliés, c'est le cas. Mais si elle est usée, elle ne tiendra pas la nuit suivante, surtout quand il fait froid. Et on se retrouve bloqué le lendemain matin, au moment de partir travailler.",
         "Je mesure la batterie avant de changer quoi que ce soit. Si elle est bonne, je vous le dis, et on cherche la vraie cause : démarreur ou alternateur."],
    cases=[("Vous travaillez avec la voiture", "Chauffeur VTC, artisan, livreur : une journée immobilisée, c'est une journée de travail perdue. J'interviens dès 7 h, et la facture peut être au nom de votre entreprise."),
           ("Parking de résidence ou box", "Si le box ou le parking est accessible et que vous m'ouvrez, je change la batterie sur place."),
           ("Devant chez vous", "Vous restez chez vous. Je sonne quand j'ai fini, ou je vous appelle pour le paiement.")],
    villes=["Aubervilliers", "Aulnay-sous-Bois", "Bagnolet", "Bobigny", "Bondy", "Clichy-sous-Bois", "Drancy", "Dugny", "Épinay-sur-Seine", "Gagny",
            "Gournay-sur-Marne", "La Courneuve", "Le Blanc-Mesnil", "Le Bourget", "Le Raincy", "Les Lilas", "Les Pavillons-sous-Bois", "Livry-Gargan",
            "Montfermeil", "Montreuil", "Neuilly-Plaisance", "Neuilly-sur-Marne", "Noisy-le-Grand", "Noisy-le-Sec", "Pantin", "Pierrefitte-sur-Seine",
            "Romainville", "Rosny-sous-Bois", "Saint-Denis", "Saint-Ouen-sur-Seine", "Sevran", "Stains", "Tremblay-en-France", "Villemomble",
            "Villepinte", "Villetaneuse"],
    villes_t="Les villes où j'interviens dans le 93",
    wait=["Une batterie à plat ne se recharge pas toute seule. Demain matin, la voiture ne démarrera pas davantage.",
          "Des câbles la relancent pour la journée. Si elle est usée, elle vous lâche à nouveau le lendemain.",
          "Si vous travaillez avec la voiture, chaque jour d'immobilisation est un jour de travail perdu.",
          "La dépanneuse emmène la voiture au garage. Il faut ensuite y retourner et attendre."],
    faq=[("Pouvez-vous venir tôt le matin ?", "Oui, à partir de 7 h, selon mes disponibilités. Appelez dès que vous voyez que la voiture ne démarre pas : je vous donne l'heure d'arrivée au téléphone."),
         ("Je suis chauffeur VTC ou artisan. La facture peut-elle être au nom de mon entreprise ?", "Oui. Donnez-moi la raison sociale et l'adresse de facturation, je vous l'envoie par e-mail."),
         ("Intervenez-vous dans tout le 93 ?", "Oui, dans tout le département, au même forfait, déplacement compris."),
         ("Ma voiture est dans un box fermé. Pouvez-vous intervenir ?", "Oui, si vous m'ouvrez le box et qu'il y a assez de place pour ouvrir le capot.")],
    apres="Le moteur tourne. Vous démarrez votre journée avec une demi-heure de retard au lieu d'une journée perdue. La facture est dans vos e-mails, l'ancienne batterie est partie avec moi, et vous avez 2 ans de garantie."),
"val-de-marne-94": dict(
    name="Val-de-Marne", code="94", area={"@type": "AdministrativeArea", "name": "Val-de-Marne"},
    title="Batterie à domicile Val-de-Marne (94) | Paris Batterie",
    desc="Batterie à plat dans le 94 ? Je change votre batterie à domicile ou au parking : Créteil, Vitry, Vincennes, Saint-Maur… Prix annoncé avant, paiement après.",
    h1="Changement de batterie à domicile dans le Val-de-Marne",
    sub="Chez vous, au travail ou au parking de la résidence. Je change la batterie sur place, de Vincennes à Villeneuve-Saint-Georges.",
    why_t="Changer sa batterie soi-même, c'est rarement aussi simple qu'on le croit",
    why=["Acheter une batterie en magasin et la poser soi-même paraît économique. Sur une voiture récente, il faut d'abord trouver la bonne : standard, EFB ou AGM, la bonne capacité, les bornes du bon côté.",
         "Sur certains modèles, la batterie est sous un siège ou dans le coffre. Sur beaucoup de Start &amp; Stop, il faut ensuite la déclarer au calculateur avec un outil de diagnostic, sinon elle s'use trop vite.",
         "Et il reste l'ancienne batterie, une quinzaine de kilos d'acide et de plomb à rapporter. Je m'occupe de tout ça, au prix annoncé avant de venir."],
    cases=[("Parking de résidence", "Donnez-moi le code ou descendez m'ouvrir. Je travaille sur la place, sans déplacer la voiture."),
           ("Au travail", "Dans une zone d'activité ou devant l'entreprise, je viens si l'accès est possible. Vous descendez au début et à la fin."),
           ("Une voiture qui roule peu", "Une voiture qui reste garée plusieurs jours vide sa batterie petit à petit. Je teste et je vous dis si elle peut encore servir.")],
    villes=["Alfortville", "Arcueil", "Boissy-Saint-Léger", "Bonneuil-sur-Marne", "Bry-sur-Marne", "Cachan", "Champigny-sur-Marne", "Charenton-le-Pont",
            "Chennevières-sur-Marne", "Chevilly-Larue", "Choisy-le-Roi", "Créteil", "Fontenay-sous-Bois", "Fresnes", "Gentilly", "Ivry-sur-Seine",
            "Joinville-le-Pont", "Le Kremlin-Bicêtre", "Le Perreux-sur-Marne", "L'Haÿ-les-Roses", "Maisons-Alfort", "Nogent-sur-Marne", "Orly", "Rungis",
            "Saint-Mandé", "Saint-Maur-des-Fossés", "Sucy-en-Brie", "Thiais", "Villejuif", "Villeneuve-Saint-Georges", "Villiers-sur-Marne",
            "Vincennes", "Vitry-sur-Seine"],
    villes_t="Les villes où j'interviens dans le 94",
    wait=WAIT_DEFAULT,
    faq=[("Combien de temps dure l'intervention ?", "Environ 30 minutes une fois sur place, test compris. Un peu plus si la batterie est sous un siège ou dans le coffre."),
         ("Intervenez-vous dans tout le 94 ?", "Oui, dans tout le département, au même forfait, déplacement compris."),
         ("Ma voiture est dans un box fermé. Pouvez-vous intervenir ?", "Oui, si vous m'ouvrez le box et qu'il y a assez de place pour ouvrir le capot."),
         ("Que faites-vous de l'ancienne batterie ?", "Je la reprends et je la dépose dans la filière de recyclage agréée. Vous n'avez rien à faire.")],
    apres="Le moteur tourne. Pas de batterie de 15 kilos à porter, pas de déchetterie, pas de tutoriel à suivre. La facture est dans vos e-mails et vous avez 2 ans de garantie."),
}

def dept_page(slug):
    d = DEPT_CONTENT[slug]
    path = f"/{slug}/"
    crumbs = [("Accueil", "/"), (f"{d['name']} ({d['code']})", path)]
    why = "".join(f"<p>{x}</p>" for x in d["why"])
    cases = "".join(f"<article><h3>{t}</h3><p>{x}</p></article>" for t, x in d["cases"])
    villes = "".join(f"<li>{v}</li>" for v in d["villes"])
    main = "\n".join([
        hero(crumbs, f"{d['name']} ({d['code']}), depuis 2017", d["h1"], d["sub"], "Forfait posé, déplacement compris",
             '<span data-price="std">169</span> €<small>à partir de</small>',
             "Batterie neuve, pose, test, reprise de l'ancienne batterie. Prix exact annoncé avec votre plaque.", slug),
        f"""<section class="block" aria-labelledby="h-why">
  <div class="wrap two">
    <div class="prose"><h2 id="h-why">{d['why_t']}</h2>{why}</div>
    <div class="cases" style="grid-template-columns:1fr">{cases}</div>
  </div>
</section>""",
        steps_block("alt"),
        prices_block(),
        vs_block(d["wait"], CALL_DEFAULT, "alt"),
        qui_block(),
        apres_block(d["apres"]),
        f"""<section class="block alt" aria-labelledby="h-villes">
  <div class="wrap">
    <div class="sec-head"><h2 id="h-villes">{d['villes_t']}</h2><p class="lead">Même forfait partout, déplacement compris. Votre ville n'est pas dans la liste ? Appelez-moi, j'interviens dans tout le département.</p></div>
    <ul class="villes">{villes}</ul>
  </div>
</section>""",
        faq_html(d["faq"], f"Questions fréquentes, {d['name']}").replace('class="block alt"', 'class="block"'),
        links_block(path, "alt"),
        cta_band(f"Batterie à plat en {d['name']} ? Appelez maintenant.",
                 "Je vous donne le prix et l'heure d'arrivée au téléphone. Vous payez quand la voiture démarre.", slug),
    ])
    ld = [crumbs_ld(crumbs), service_ld(path, f"Changement de batterie à domicile, {d['name']} ({d['code']})", d["area"]), faq_ld(d["faq"])]
    return dict(path=path, title=d["title"], desc=d["desc"], main=main, ld=ld, zone=f"{d['name']} ({d['code']})")

# ------------------------------------------------------------------ page Start & Stop
SS_FAQ = [
    ("Comment savoir si ma voiture a une batterie EFB ou AGM ?", "C'est écrit sur l'étiquette de la batterie actuelle. Sinon, envoyez-moi votre plaque d'immatriculation : je vérifie quelle technologie demande votre voiture."),
    ("Puis-je mettre une batterie standard sur une voiture Start & Stop ?", "Non. Une batterie standard n'est pas faite pour les arrêts et redémarrages répétés. Elle s'use en quelques mois et le Start &amp; Stop se désactive."),
    ("Peut-on remplacer une EFB par une AGM ?", "Oui, en général c'est possible, l'AGM est plus performante. L'inverse, une EFB à la place d'une AGM, est déconseillé."),
    ("La déclaration de la batterie est-elle obligatoire sur toutes les voitures ?", "Non, seulement sur les modèles qui gèrent la charge par calculateur, comme beaucoup de BMW, Mercedes, Audi ou Volkswagen. Je vérifie avec votre plaque, et c'est compris dans le prix quand c'est nécessaire."),
    ("Mon Start & Stop ne s'active plus. C'est forcément la batterie ?", "Souvent, mais pas toujours. Le système se coupe aussi quand le moteur est froid, quand la climatisation tourne fort ou quand une porte est mal fermée. Je teste la batterie avant de la changer."),
]

def ss_page():
    path = "/batterie-start-stop/"
    crumbs = [("Accueil", "/"), ("Batterie Start &amp; Stop", path)]
    main = "\n".join([
        hero(crumbs, "Paris et petite couronne, depuis 2017", "Batterie Start &amp; Stop&nbsp;: je la change chez vous",
             "EFB ou AGM, la bonne technologie pour votre voiture, déclarée au calculateur quand le modèle l'exige. Sur place, en 30 minutes environ.",
             "Batterie Start &amp; Stop posée et déclarée", '<span data-price="efb">229</span> €<small>EFB</small>',
             'AGM&nbsp;: <span data-price="agm">299</span> € jusqu\'à 70 Ah, <span data-price="agm80">349</span> € en 80 Ah et plus. Déplacement, pose, déclaration et reprise de l\'ancienne batterie compris.', "start-stop"),
        f"""<section class="block" aria-labelledby="h-signes">
  <div class="wrap two">
    <div class="prose">
      <h2 id="h-signes">Les signes d'une batterie Start &amp; Stop fatiguée</h2>
      <p>Sur une voiture Start &amp; Stop, la batterie prévient souvent avant de lâcher. Le premier signe, c'est le système qui ne coupe plus le moteur aux feux rouges : la voiture protège sa batterie.</p>
      <p>Ensuite viennent un démarrage plus lent le matin, un message « batterie faible » ou « Start &amp; Stop indisponible » au tableau de bord. Puis un matin, plus rien.</p>
      <p>Si vous voyez ces signes, mieux vaut appeler avant d'être bloqué. Je teste la batterie : si elle est encore bonne, je vous le dis.</p>
    </div>
    <div class="cases" style="grid-template-columns:1fr">
      <article><h3>Le Start &amp; Stop ne coupe plus</h3><p>C'est souvent le premier signe. La voiture désactive le système pour garder assez d'énergie au démarrage.</p></article>
      <article><h3>Démarrage lent le matin</h3><p>Le démarreur tourne moins vite, surtout par temps froid. La batterie arrive en bout de course.</p></article>
      <article><h3>Message au tableau de bord</h3><p>« Batterie faible », « Start &amp; Stop indisponible » : la voiture mesure elle-même la charge.</p></article>
    </div>
  </div>
</section>""",
        f"""<section class="block alt" aria-labelledby="h-tech">
  <div class="wrap two">
    <div class="prose">
      <h2 id="h-tech">EFB ou AGM&nbsp;: la bonne batterie, pas la moins chère</h2>
      <p>Une voiture Start &amp; Stop redémarre des dizaines de fois par trajet. Une batterie standard n'est pas faite pour ça : elle s'use en quelques mois.</p>
      <h3>EFB, batterie renforcée</h3>
      <p>Elle équipe la plupart des Start &amp; Stop d'entrée et de milieu de gamme. Forfait posé&nbsp;: <span data-price="efb">229</span> €.</p>
      <h3>AGM, haute performance</h3>
      <p>Pour les voitures qui récupèrent l'énergie au freinage, beaucoup de modèles premium et d'hybrides. Forfait posé&nbsp;: <span data-price="agm">299</span> € jusqu'à 70 Ah, <span data-price="agm80">349</span> € en 80 Ah et plus (Golf TDI, Classe A récente, berlines et SUV allemands).</p>
      <p>Avec votre plaque d'immatriculation, je sais laquelle demande votre voiture. Je ne pose jamais une technologie inférieure à celle d'origine.</p>
    </div>
    <figure class="ss-fig" style="margin:0">
      <div class="ss-row"><b>Batterie posée seule</b><span>Charge calée sur l'ancienne batterie</span></div>
      <div class="ss-row"><b>Batterie posée et déclarée</b><span>Charge adaptée, Start &amp; Stop actif</span></div>
      <div class="ss-row"><b>Batterie standard</b><span>Usée en quelques mois sur une Start &amp; Stop</span></div>
      <figcaption>Ce que change la déclaration, sur les modèles qui la demandent.</figcaption>
    </figure>
  </div>
</section>""",
        f"""<section class="block" aria-labelledby="h-decl">
  <div class="wrap prose">
    <h2 id="h-decl">La déclaration, l'étape que l'on oublie</h2>
    <p>Sur beaucoup de voitures récentes, un calculateur gère la charge de la batterie. Il tient compte de son âge et de son usure. Quand on pose une batterie neuve sans le lui dire, il continue de la charger comme l'ancienne, usée.</p>
    <p>Résultat : la batterie neuve est mal chargée, elle vieillit plus vite, et le Start &amp; Stop peut rester désactivé. Le problème ne se voit pas le jour de la pose. Il apparaît des mois plus tard.</p>
    <p>Je déclare la batterie avec un outil de diagnostic, sur place, quand le modèle l'exige. C'est compris dans le forfait.</p>
  </div>
</section>""",
        steps_block("alt"),
        vs_block(["Le Start &amp; Stop reste désactivé et la batterie continue de s'user.",
                  "Le jour où elle lâche, c'est souvent un matin froid, au moment de partir.",
                  "Une batterie standard posée à la place s'use en quelques mois : vous payez deux fois.",
                  "Une batterie neuve non déclarée vieillit trop vite, sans que rien ne le montre."],
                 ["Je vérifie avec votre plaque la technologie exacte : EFB ou AGM.",
                  "Je pose et je déclare la batterie sur place, en 30 minutes environ.",
                  "Le Start &amp; Stop refonctionne comme à la sortie de l'usine.",
                  "Garantie 2 ans pièces et main-d'œuvre, facture avec la référence."], ""),
        qui_block("alt"),
        apres_block("Vous repartez. Au premier feu rouge, le moteur se coupe tout seul, comme quand la voiture était neuve. Il redémarre dès que vous relâchez le frein. Plus de message au tableau de bord. La facture, avec la marque et la référence de la batterie, est dans vos e-mails."),
        faq_html(SS_FAQ, "Questions sur les batteries Start &amp; Stop").replace('class="block alt"', 'class="block"'),
        links_block(path, "alt", "Où je change les batteries Start &amp; Stop"),
        cta_band("Start &amp; Stop en panne ? Envoyez-moi votre plaque.",
                 "Je vous dis quelle batterie il faut et le prix exact. Vous payez quand la voiture démarre.", "start-stop"),
    ])
    ld = [crumbs_ld(crumbs), service_ld(path, "Remplacement de batterie Start & Stop EFB ou AGM à domicile",
                                         [{"@type": "City", "name": "Paris"}] + [{"@type": "AdministrativeArea", "name": n} for _, n, _ in DEPTS[1:]]),
          faq_ld(SS_FAQ)]
    return dict(path=path, title="Batterie Start & Stop à domicile, EFB, AGM | Paris Batterie",
                desc="Batterie Start & Stop à changer ? EFB ou AGM posée chez vous et déclarée à la voiture, à Paris et en petite couronne. 229 € à 349 €, paiement après.",
                main=main, ld=ld, zone="")

# ------------------------------------------------------------------ pages légales
def legal_page(path, title, h1, desc, body, crumb):
    crumbs = [("Accueil", "/"), (crumb, path)]
    main = f"""<section class="block legal-page">
  <div class="wrap prose">
    {crumbs_html(crumbs)}
    <h1>{h1}</h1>
    <p class="maj">Dernière mise à jour : 7 décembre 2026</p>
    {body}
  </div>
</section>"""
    return dict(path=path, title=title, desc=desc, main=main, ld=[crumbs_ld(crumbs)], zone="")

EDITEUR = ("Abdelkarim Chaati, entrepreneur individuel (EI), GGOAT<br>SIRET 510 542 533 00029<br>52 allée du Luxembourg, 93320 Les Pavillons-sous-Bois<br>"
           f'Téléphone : {TEL_D}<br>E-mail : <a href="mailto:{EMAIL}">{EMAIL}</a><br>TVA non applicable, art. 293 B du CGI')

MENTIONS = f"""
<h2>Éditeur du site</h2>
<p>{EDITEUR}</p>
<p>Nom commercial : Paris Batterie.</p>
<h2>Hébergeur</h2>
<p>LWS (Ligne Web Services)<br>10 rue Penthièvre, 75008 Paris<br>Téléphone : 01 77 62 30 03</p>
<h2>Activité</h2>
<p>Fourniture et remplacement de batteries 12 volts de véhicules automobiles, et redémarrage de véhicules dont la batterie est déchargée, sur le lieu où se trouve le véhicule, à Paris et en petite couronne. Les conditions de vente sont détaillées dans les <a href="/cgv/">conditions générales de vente</a>.</p>
<h2>Réclamations</h2>
<p>En cas de problème, écrivez à <a href="mailto:{EMAIL}">{EMAIL}</a> ou appelez le {TEL_D}. Je vous réponds sous 7 jours.</p>
<h2>Propriété intellectuelle</h2>
<p>Les textes, la mise en page et le logo de ce site appartiennent à l'éditeur. Toute reproduction sans autorisation est interdite.</p>
<h2>Données personnelles</h2>
<p>La façon dont vos données sont utilisées, et le cookie Google Ads déposé seulement avec votre accord, sont expliqués dans la page <a href="/confidentialite/">confidentialité</a>.</p>
"""

CGV = f"""
<p>Ces conditions s'appliquent à toutes les interventions de remplacement de batterie et de redémarrage réalisées sous le nom commercial Paris Batterie, pour les particuliers comme pour les professionnels.</p>

<h2>1. Le prestataire</h2>
<p>{EDITEUR}</p>

<h2>2. Le service</h2>
<p>Paris Batterie fournit et pose des batteries 12 volts neuves de véhicules automobiles, là où se trouve le véhicule : domicile, lieu de travail, parking accessible, à Paris et dans les Hauts-de-Seine, la Seine-Saint-Denis et le Val-de-Marne. Les interventions en grande couronne se font sur demande.</p>
<p>L'intervention comprend : le test de la batterie, du démarreur et de l'alternateur, la fourniture d'une batterie neuve adaptée au véhicule (Varta, Bosch ou autre marque selon le modèle), la pose avec maintien de mémoire, la déclaration de la batterie au calculateur lorsque le véhicule l'exige, la reprise et le recyclage de l'ancienne batterie, et la facture envoyée par e-mail.</p>
<p>Paris Batterie propose aussi le redémarrage sur place d'un véhicule dont la batterie est déchargée (au booster), avec un test de la batterie. Si le test montre que la batterie doit être remplacée, le client en est informé et aucun remplacement n'est fait sans son accord.</p>
<p>Le remplacement de la batterie de traction haute tension des véhicules hybrides ou électriques n'est pas proposé.</p>

<h2>3. Commande</h2>
<p>La demande se fait par téléphone, par WhatsApp ou par le formulaire du site. À partir de l'immatriculation du véhicule, le prestataire indique la batterie nécessaire, le prix ferme et une heure d'arrivée estimée. La commande est formée quand le client confirme son accord sur ce prix, par oral ou par écrit. Le prestataire confirme ensuite la commande par SMS ou WhatsApp.</p>
<p>L'heure d'arrivée est donnée de bonne foi. Elle peut varier selon la circulation. Le client est prévenu en cas de retard.</p>

<h2>4. Prix</h2>
<p>Les prix sont indiqués en euros, toutes taxes comprises. TVA non applicable, article 293 B du Code général des impôts.</p>
<table>
  <tr><th>Batterie standard</th><td>169 €</td></tr>
  <tr><th>Batterie standard grande capacité</th><td>199 €</td></tr>
  <tr><th>Batterie Start &amp; Stop EFB</th><td>229 €</td></tr>
  <tr><th>Batterie Start &amp; Stop AGM, jusqu'à 70 Ah</th><td>299 €</td></tr>
  <tr><th>Batterie Start &amp; Stop AGM, 80 Ah et plus</th><td>349 €</td></tr>
  <tr><th>Déplacement avec diagnostic, sans remplacement</th><td>49 €</td></tr>
  <tr><th>Redémarrage sur place, avec test de la batterie</th><td>à partir de 49 €</td></tr>
</table>
<p>Le prix exact du redémarrage est annoncé au client avant le départ du technicien et ne change plus ensuite.</p>
<p>Ces forfaits comprennent la batterie, le déplacement, la pose, la déclaration au calculateur si nécessaire et la reprise de l'ancienne batterie. Il n'y a pas de supplément le soir, le week-end ou en urgence.</p>
<p>Si le test montre que la batterie est en bon état, elle n'est pas remplacée. Seul le déplacement avec diagnostic est facturé (49 €).</p>
<p>Si le client est absent au rendez-vous convenu, si le véhicule n'est pas accessible, ou si le client annule après le départ du technicien, le déplacement est facturé 49 €.</p>

<h2>5. Paiement</h2>
<p>Le paiement a lieu après l'intervention, une fois le véhicule redémarré. Aucun acompte n'est demandé. Le client paie par carte bancaire sur place ou par lien de paiement envoyé par SMS. Les professionnels peuvent aussi payer par virement.</p>
<p>Pour les professionnels, le paiement est dû à réception de la facture. Tout retard entraîne des pénalités au taux de trois fois le taux d'intérêt légal, et une indemnité forfaitaire de 40 € pour frais de recouvrement (articles L441-10 et D441-5 du Code de commerce).</p>

<h2>6. Accès au véhicule</h2>
<p>Le client s'assure que le véhicule est accessible : code ou ouverture du parking, hauteur suffisante, place pour ouvrir le capot. Il est présent au début et à la fin de l'intervention, ou remet la clé au technicien et paie par lien.</p>
<p>Certains véhicules peuvent demander, après le changement de batterie, de réinitialiser les vitres électriques ou de saisir un code autoradio. Le client fournit ce code s'il en existe un.</p>

<h2>7. Droit de rétractation</h2>
<p>Lorsque le client demande une intervention en urgence sur le lieu où se trouve son véhicule, il ne bénéficie pas du droit de rétractation, dans la limite des pièces et travaux strictement nécessaires pour répondre à l'urgence (article L221-28, 8° du Code de la consommation).</p>
<p>Pour une intervention planifiée à l'avance, le client dispose en principe d'un délai de rétractation de 14 jours. S'il demande que l'intervention ait lieu avant la fin de ce délai, il le confirme expressément au moment de la commande et reconnaît qu'il perd son droit de rétractation une fois l'intervention entièrement réalisée (articles L221-25 et L221-28, 1° du Code de la consommation).</p>

<h2>8. Garanties</h2>
<p><b>Garantie Paris Batterie : 2 ans pièces et main-d'œuvre.</b> Pendant 2 ans à compter de la pose, si la batterie présente un défaut, le prestataire se déplace, la teste et la remplace sans frais si le défaut est confirmé.</p>
<p>Cette garantie ne couvre pas une batterie vidée par un usage anormal ou une cause extérieure : phares ou accessoires laissés allumés, véhicule immobilisé plusieurs semaines sans recharge, défaut de l'alternateur ou du circuit de charge, accident ou intervention d'un tiers.</p>
<p>Cette garantie s'ajoute aux garanties légales, qui s'appliquent dans tous les cas : la garantie légale de conformité (articles L217-3 et suivants du Code de la consommation) et la garantie des vices cachés (articles 1641 et suivants du Code civil). Le consommateur dispose de deux ans à compter de la livraison du bien pour agir au titre de la garantie légale de conformité.</p>

<h2>9. Ancienne batterie</h2>
<p>L'ancienne batterie est reprise par le prestataire et confiée à la filière de recyclage agréée. Elle n'est pas restituée.</p>

<h2>10. Responsabilité</h2>
<p>Le prestataire est responsable de la bonne exécution de son intervention. Il n'est pas responsable des pannes antérieures à l'intervention ou sans lien avec la batterie. Si le test révèle une autre panne (démarreur, alternateur), le client en est informé et aucun travail supplémentaire n'est fait sans son accord.</p>

<h2>11. Données personnelles</h2>
<p>Les données du client sont utilisées pour réaliser l'intervention et la facturer. Leur traitement est décrit dans la page <a href="/confidentialite/">confidentialité</a>.</p>

<h2>12. Réclamations</h2>
<p>Toute réclamation peut être adressée à <a href="mailto:{EMAIL}">{EMAIL}</a> ou au {TEL_D}. Une réponse est apportée sous 7 jours.</p>

<h2>13. Droit applicable</h2>
<p>Ces conditions sont soumises au droit français. En cas de litige avec un professionnel, et à défaut d'accord amiable, le tribunal compétent est celui du siège du prestataire. Le consommateur peut saisir le tribunal de son domicile ou du lieu de l'intervention.</p>
"""

CONFID = f"""
<p>Cette page explique quelles informations sont recueillies quand vous contactez Paris Batterie, pourquoi, et combien de temps elles sont gardées.</p>

<h2>Responsable du traitement</h2>
<p>{EDITEUR}</p>

<h2>Les informations recueillies</h2>
<ul>
  <li><b>Formulaire de rappel</b> : prénom, numéro de téléphone, plaque d'immatriculation, code postal, urgence de la demande, forfait estimé.</li>
  <li><b>Téléphone et WhatsApp</b> : votre numéro et ce que vous m'écrivez (plaque, adresse d'intervention).</li>
  <li><b>Intervention et facture</b> : nom, adresse d'intervention, e-mail, véhicule, batterie posée, montant payé.</li>
</ul>

<h2>Pourquoi</h2>
<table>
  <tr><th>Utilisation</th><th>Base légale</th><th>Durée de conservation</th></tr>
  <tr><td>Vous rappeler et vous donner un prix</td><td>Votre demande (mesures précontractuelles)</td><td>12 mois sans intervention</td></tr>
  <tr><td>Réaliser l'intervention et gérer la garantie</td><td>Le contrat</td><td>3 ans après la fin de la garantie</td></tr>
  <tr><td>Établir et conserver les factures</td><td>Obligation légale</td><td>10 ans</td></tr>
</table>
<p>Vos informations ne sont ni vendues ni utilisées pour vous envoyer de la publicité.</p>

<h2>Qui y a accès</h2>
<ul>
  <li>Paris Batterie, pour traiter votre demande.</li>
  <li>Formspree, Inc. (États-Unis), qui transmet les demandes du formulaire par e-mail.</li>
  <li>LWS, hébergeur du site, en France.</li>
  <li>WhatsApp (Meta), si vous choisissez de nous écrire par ce moyen.</li>
  <li>Le prestataire de paiement par carte ou par lien, pour le paiement.</li>
  <li>Google Ireland Limited (Google Ads), pour mesurer si les annonces amènent des contacts : voir la partie cookies ci-dessous.</li>
  <li>Microsoft Ireland Operations Limited (Microsoft Clarity), pour comprendre comment le site est utilisé, seulement si vous acceptez les cookies : voir ci-dessous.</li>
</ul>

<h2 id="cookies">Cookies et mesure des annonces</h2>
<p>Je fais de la publicité sur Google. Pour savoir si une annonce m'a amené un appel, un message WhatsApp ou une demande de rappel, le site utilise la balise Google Ads.</p>
<ul>
  <li><b>Si vous acceptez</b> dans le bandeau : Google dépose un cookie publicitaire qui relie votre clic sur l'annonce à votre prise de contact. Il est gardé 13 mois au plus.</li>
  <li><b>Si vous refusez</b> : aucun cookie n'est déposé. Google reçoit seulement un signal anonyme, sans cookie ni identifiant, indiquant qu'une page a été vue ou qu'un contact a eu lieu.</li>
</ul>
<p>Base légale : votre consentement. Votre choix est gardé dans votre navigateur. Vous pouvez le changer à tout moment avec le lien « Gérer les cookies » en bas de chaque page. Google traite ces données selon ses propres règles : <a href="https://policies.google.com/technologies/ads?hl=fr" rel="noopener">policies.google.com/technologies/ads</a>.</p>
<p><b>Microsoft Clarity</b>, seulement si vous acceptez dans le bandeau : cet outil enregistre de façon anonyme votre parcours sur le site (pages vues, défilement, clics) pour que je voie ce qui bloque ou ce qui manque. Les champs du formulaire sont masqués : ce que vous y tapez n'est pas enregistré. Ses cookies sont gardés 13 mois au plus. Si vous refusez, Clarity n'est pas chargé. Microsoft traite ces données selon ses propres règles : <a href="https://privacy.microsoft.com/fr-fr/privacystatement" rel="noopener">privacy.microsoft.com</a>.</p>
<p>Les polices de caractères sont hébergées sur le site lui-même. Aucun autre outil de mesure d'audience n'est utilisé.</p>

<h2>Vos droits</h2>
<p>Vous pouvez demander à consulter, corriger ou supprimer vos informations, vous opposer à leur utilisation ou en limiter l'usage. Écrivez à <a href="mailto:{EMAIL}">{EMAIL}</a>. Une réponse vous est apportée dans un délai d'un mois.</p>
<p>Si vous estimez que vos droits ne sont pas respectés, vous pouvez adresser une réclamation à la CNIL : <a href="https://www.cnil.fr" rel="noopener">www.cnil.fr</a>.</p>
"""

# ------------------------------------------------------------------ accueil
def home_page():
    main = open(os.path.join(ROOT, "src", "html", "accueil.html")).read()
    faqs = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", main, re.S)
    clean = lambda s: re.sub(r"\s+", " ", re.sub("<[^>]+>", "", H.unescape(s.replace("&nbsp;", " ")))).strip()
    faq = [(clean(q), clean(a)) for q, a in faqs]
    ld = [
        {"@type": "AutoRepair", "@id": BIZ_ID, "name": "Paris Batterie", "url": SITE + "/",
         "image": SITE + "/assets/images/og-image.jpg", "telephone": TEL_I, "email": EMAIL, "priceRange": "49 € – 349 €",
         "foundingDate": "2017",
         "address": {"@type": "PostalAddress", "streetAddress": "52 allée du Luxembourg", "postalCode": "93320",
                     "addressLocality": "Les Pavillons-sous-Bois", "addressRegion": "Île-de-France", "addressCountry": "FR"},
         "hasMap": "https://maps.app.goo.gl/mFaKsCkPHjoSyPVQ8",
         "areaServed": [{"@type": "City", "name": "Paris"}] + [{"@type": "AdministrativeArea", "name": n} for _, n, _ in DEPTS[1:]],
         "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                                        "opens": "07:00", "closes": "21:00"}]},
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Paris Batterie", "inLanguage": "fr-FR", "publisher": {"@id": BIZ_ID}},
        {"@type": "Service", "@id": SITE + "/#service", "name": "Changement de batterie de voiture à domicile",
         "serviceType": "Remplacement de batterie automobile à domicile", "provider": {"@id": BIZ_ID},
         "areaServed": "Paris, Hauts-de-Seine, Seine-Saint-Denis, Val-de-Marne",
         "offers": [
             {"@type": "Offer", "name": "Batterie standard, citadine ou compacte", "price": "169", "priceCurrency": "EUR"},
             {"@type": "Offer", "name": "Batterie standard grande capacité", "price": "199", "priceCurrency": "EUR"},
             {"@type": "Offer", "name": "Batterie Start & Stop EFB", "price": "229", "priceCurrency": "EUR"},
             {"@type": "Offer", "name": "Batterie Start & Stop AGM, jusqu'à 70 Ah", "price": "299", "priceCurrency": "EUR"},
             {"@type": "Offer", "name": "Batterie Start & Stop AGM, 80 Ah et plus", "price": "349", "priceCurrency": "EUR"},
             {"@type": "Offer", "name": "Déplacement avec diagnostic, batterie non remplacée", "price": "49", "priceCurrency": "EUR"},
             {"@type": "Offer", "name": "Redémarrage sur place au booster, avec test de la batterie",
              "priceSpecification": {"@type": "PriceSpecification", "minPrice": "49", "priceCurrency": "EUR"}}]},
        faq_ld(faq),
    ]
    script = f'<script src="/assets/js/home.js?v={V}"></script>\n'
    return dict(path="/", title="Changement de batterie à domicile à Paris | Paris Batterie",
                og_title="Batterie à plat ? Je la change chez vous, en 30 minutes",
                desc="Batterie à plat ? Je change votre batterie chez vous, au travail ou au parking, à Paris et en petite couronne. Prix ferme annoncé avant, paiement après. 7 j/7.",
                main=main, ld=ld, zone="", scripts=script)

def notfound_page():
    main = f"""<section class="block legal-page">
  <div class="wrap prose">
    <h1>Cette page n'existe pas</h1>
    <p>L'adresse a peut-être changé. Si votre voiture ne démarre pas, le plus rapide reste de m'appeler au <a class="js-call" href="tel:{TEL_I}" data-src="404"><span class="js-phone-display">{TEL_D}</span></a>.</p>
    <ul>
      <li><a href="/">Accueil et tarifs</a></li>
      <li><a href="/batterie-start-stop/">Batterie Start &amp; Stop</a></li>
      {''.join(f'<li><a href="/{s}/">Batterie à domicile {n} ({c})</a></li>' for s, n, c in DEPTS)}
    </ul>
  </div>
</section>"""
    return dict(path="/404.html", title="Page introuvable | Paris Batterie", desc="Cette page n'existe pas.", main=main, ld=[], zone="", noindex=True)

# ------------------------------------------------------------------ génération
def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), OUT)
    os.makedirs(os.path.join(OUT, "assets", "css"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets", "js"), exist_ok=True)
    css = "".join(open(os.path.join(ROOT, "src", "css", f)).read() + "\n" for f in ("fonts.css", "base.css", "pages.css"))
    open(os.path.join(OUT, "assets", "css", "site.css"), "w").write(css)
    for f in ("site.js", "home.js"):
        shutil.copy(os.path.join(ROOT, "src", "js", f), os.path.join(OUT, "assets", "js", f))

    pages = [home_page(), ss_page()] + [dept_page(s) for s, _, _ in DEPTS] + [
        legal_page("/mentions-legales/", "Mentions légales | Paris Batterie", "Mentions légales",
                   "Mentions légales du site Paris Batterie : éditeur, hébergeur, réclamations, données personnelles.", MENTIONS, "Mentions légales"),
        legal_page("/cgv/", "Conditions générales de vente | Paris Batterie", "Conditions générales de vente",
                   "Conditions générales de vente de Paris Batterie : prix, paiement après intervention, garantie 2 ans pièces et main-d'œuvre.", CGV, "Conditions générales de vente"),
        legal_page("/confidentialite/", "Confidentialité et données personnelles | Paris Batterie", "Confidentialité",
                   "Comment Paris Batterie utilise vos données : rappel, intervention, facture, cookie Google Ads avec votre accord.", CONFID, "Confidentialité"),
        notfound_page(),
    ]
    for p in pages:
        write(p["path"], page(p))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages:
        if p.get("noindex"):
            continue
        sm.append(f"  <url><loc>{SITE}{p['path']}</loc><lastmod>{TODAY}</lastmod></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    print("pages :", [p["path"] for p in pages])

if __name__ == "__main__":
    main()
