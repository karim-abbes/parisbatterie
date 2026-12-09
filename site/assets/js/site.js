/* =====================================================================
   PARIS BATTERIE — script commun à toutes les pages
   CONFIG : seul endroit à modifier pour le téléphone, WhatsApp,
   le formulaire, la fiche Google et les prix.
   ===================================================================== */
var CONFIG = {
  phoneIntl:    "+33781991338",
  phoneDisplay: "07 81 99 13 38",
  whatsapp:     "33781991338",
  email:        "contact@parisbatterie.fr",
  formspree:    "https://formspree.io/f/myewqqvl",
  gbpUrl:       "https://maps.app.goo.gl/mFaKsCkPHjoSyPVQ8",
  callbackDelay:"15 minutes",
  prices: { std:169, big:199, efb:229, agm:299, agm80:349, diag:49, restart:49 },
  /* Google Ads : identifiant du compte et libellé de chaque action de conversion
     (Outils > Conversions > l'action > Configuration de la balise). Vide = non envoyée. */
  ads: {
    id: "AW-18109183112",
    labels: { call_click: "knJ6CMCYhccdEIjpkLtD", whatsapp_click: "Z9SUCMOYhccdEIjpkLtD", generate_lead: "YnFHCMaYhccdEIjpkLtD" }
  },
  /* Microsoft Clarity : identifiant du projet (clarity.microsoft.com > Paramètres > Vue d'ensemble).
     Chargé seulement si le visiteur a cliqué « Accepter » dans le bandeau. Vide = jamais chargé. */
  clarity: "zpqgh7yhqb"
};

(function(){
  "use strict";
  var $$ = function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};

  /* Envoi toujours fait, même sans consentement : en mode avancé, Google ne reçoit
     alors qu'un signal sans cookie. Ne jamais remettre de condition de consentement ici. */
  function track(name, params){
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({event:name}, params||{}));
    if (typeof window.gtag !== "function") return;
    window.gtag("event", name, params||{});
    var label = CONFIG.ads.labels[name];
    if (label) window.gtag("event", "conversion", { send_to: CONFIG.ads.id + "/" + label });
  }

  /* ---------- bandeau de consentement (Consent Mode v2) ---------- */
  function getConsent(){ try { return localStorage.getItem("pb_consent"); } catch(e){ return null; } }
  /* Clarity : enregistrement des visites, uniquement après « Accepter ». */
  function loadClarity(){
    if (!CONFIG.clarity || window.clarity) return;
    window.clarity = function(){ (window.clarity.q = window.clarity.q || []).push(arguments); };
    var s = document.createElement("script");
    s.async = true; s.src = "https://www.clarity.ms/tag/" + CONFIG.clarity;
    document.head.appendChild(s);
  }
  function setConsent(v){
    try { localStorage.setItem("pb_consent", v); } catch(e){}
    if (typeof window.gtag === "function") window.gtag("consent", "update", {
      ad_storage:v, ad_user_data:v, ad_personalization:v, analytics_storage:v });
    if (v === "granted") loadClarity();
    else if (typeof window.clarity === "function") window.clarity("consent", false);
  }
  function showBanner(){
    if (document.getElementById("cookie")) return;
    var b = document.createElement("div");
    b.id = "cookie"; b.className = "cookie"; b.setAttribute("role", "dialog");
    b.setAttribute("aria-label", "Cookies");
    b.innerHTML = '<p>Ce site utilise des cookies. <a href="/confidentialite/#cookies">En savoir plus</a></p>' +
      '<div class="cookie-btns"><button type="button" class="btn btn-cookie" data-c="denied">Continuer sans accepter</button>' +
      '<button type="button" class="btn btn-cookie" data-c="granted">Accepter</button></div>';
    b.addEventListener("click", function(e){
      var v = e.target.getAttribute && e.target.getAttribute("data-c");
      if (!v) return;
      setConsent(v); b.parentNode.removeChild(b);
    });
    document.body.appendChild(b);
  }
  if (!getConsent()) showBanner();
  else if (getConsent() === "granted") loadClarity();
  $$(".js-cookies").forEach(function(a){
    a.addEventListener("click", function(e){ e.preventDefault(); showBanner(); });
  });

  $$(".js-phone-display").forEach(function(n){ n.textContent = CONFIG.phoneDisplay; });
  $$(".js-call").forEach(function(a){
    a.href = "tel:" + CONFIG.phoneIntl;
    a.addEventListener("click", function(){ track("call_click", {source:a.dataset.src, page:location.pathname}); });
  });
  $$("[data-price]").forEach(function(n){ var k=n.dataset.price; if (CONFIG.prices[k]!=null) n.textContent = CONFIG.prices[k]; });
  $$(".js-delay").forEach(function(n){ n.textContent = CONFIG.callbackDelay; });
  $$(".js-gbp").forEach(function(a){ a.href = CONFIG.gbpUrl; });

  var waState = { forfait:"", zone: document.body.getAttribute("data-zone") || "" };
  function waLink(){
    var t = "Bonjour, ma batterie est à changer." +
            (waState.forfait ? " Forfait estimé : " + waState.forfait + "." : "") +
            (waState.zone ? " Je suis à : " + waState.zone + "." : "") +
            " Ma plaque : … Mon code postal : …";
    return "https://wa.me/" + CONFIG.whatsapp + "?text=" + encodeURIComponent(t);
  }
  function refreshWa(){ $$(".js-wa").forEach(function(a){ a.href = waLink(); a.target="_blank"; a.rel="noopener"; }); }
  refreshWa();
  document.addEventListener("click", function(e){
    var a = e.target.closest && e.target.closest(".js-wa");
    if (a) track("whatsapp_click", {source:a.dataset.src||"estimateur", page:location.pathname});
  });

  /* menus : fermer en cliquant ailleurs, avec Échap ou après un clic sur un lien */
  function closeMenus(except){ $$("header.site details[open]").forEach(function(d){ if (d !== except) d.removeAttribute("open"); }); }
  document.addEventListener("click", function(e){
    var d = e.target.closest && e.target.closest("header.site details");
    closeMenus(d);
    if (e.target.closest && e.target.closest("header.site details a")) closeMenus(null);
  });
  document.addEventListener("keydown", function(e){ if (e.key === "Escape") closeMenus(null); });

  window.PB = { track: track, refreshWa: refreshWa, waState: waState };
})();
