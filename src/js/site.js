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
  prices: { std:169, big:199, efb:229, agm:299, diag:49 }
};

(function(){
  "use strict";
  var $$ = function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};

  function track(name, params){
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({event:name}, params||{}));
    if (typeof window.gtag === "function") window.gtag("event", name, params||{});
  }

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
