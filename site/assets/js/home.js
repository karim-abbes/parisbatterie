(function(){
  "use strict";
  var $ = function(s,c){return (c||document).querySelector(s)};
  var $$ = function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var track = PB.track, refreshWa = PB.refreshWa, waState = PB.waState;

  /* ---------- voltmètre : animation d'ouverture, puis curseur au visiteur ---------- */
  var volt = $("#volt"), vEl = $("#volt-v"), needle = $("#volt-needle"), state = $("#volt-state"),
      range = $("#volt-range"), foot = $("#volt-foot");
  var MIN=11.5, MAX=12.9, touched=false, anim=0;
  var ZONES = [
    { max:12.0, cls:"",   label:"Ne démarre pas",
      foot:"Batterie à plat ou en fin de vie. <b>Un technicien vient la changer là où est la voiture.</b>" },
    { max:12.4, cls:"mid", label:"Fragile",
      foot:"Elle démarre encore, mais un matin froid peut suffire à la lâcher. <b>On la teste avant de proposer quoi que ce soit.</b>" },
    { max:99,   cls:"ok",  label:"Démarre",
      foot:"Batterie en bonne santé. Si la voiture ne démarre pas quand même, la cause est ailleurs : <b>on teste aussi le démarreur et l'alternateur sur place.</b>" }
  ];
  function zone(v){ for (var i=0;i<ZONES.length;i++) if (v < ZONES[i].max - 1e-9) return ZONES[i]; return ZONES[2]; }
  function setV(v){
    var txt = v.toFixed(1).replace(".", ",");
    vEl.textContent = txt;
    needle.style.setProperty("--pos", ((v-MIN)/(MAX-MIN)*100).toFixed(1) + "%");
    var z = zone(v);
    volt.classList.toggle("ok", z.cls === "ok");
    volt.classList.toggle("mid", z.cls === "mid");
    state.textContent = z.label;
    range.value = v.toFixed(1);
    range.setAttribute("aria-valuetext", txt + " volts, " + z.label.toLowerCase());
    if (touched) foot.innerHTML = z.foot;
  }
  range.addEventListener("input", function(){
    if (!touched){ touched = true; cancelAnimationFrame(anim); }
    setV(parseFloat(range.value));
  });
  setV(11.8);
  if (reduce){ setV(12.7); }
  else {
    setTimeout(function(){
      if (touched) return;
      var start=null, from=11.8, to=12.7, dur=1600;
      function step(ts){
        if (touched) return;
        if(!start) start=ts;
        var p=Math.min(1,(ts-start)/dur), e=1-Math.pow(1-p,3);
        setV(from+(to-from)*e);
        if(p<1) anim = requestAnimationFrame(step);
      }
      anim = requestAnimationFrame(step);
    }, 1100);
  }

  /* ---------- estimateur : prix ferme ou vérification par la plaque ---------- */
  var result = $("#result"), fGab = $("#fs-gabarit");
  function val(name){ var c=$('input[name="'+name+'"]:checked'); return c?c.value:null; }
  function render(){
    var ss = val("ss"), gab = val("gab");
    fGab.hidden = (ss === "oui" || ss === "nsp");
    var html = "", forfait = "";

    if (ss === "non" && gab){
      var big = gab === "grande";
      var p = big ? CONFIG.prices.big : CONFIG.prices.std;
      forfait = (big ? "Standard grande capacité " : "Standard ") + p + " €";
      html = '<h3>' + (big ? "Batterie standard grande capacité" : "Batterie standard") + '</h3>' +
        '<p class="price">' + p + ' €<small>tout compris</small></p>' +
        '<ul><li>Batterie neuve posée, garantie 2 ans pièces et main-d\'œuvre</li><li>Déplacement et reprise de l\'ancienne batterie</li><li>Payé quand la voiture démarre</li></ul>' +
        '<a class="btn btn-call js-call-dyn" href="tel:'+CONFIG.phoneIntl+'">M\'appeler maintenant</a>' +
        '<a class="btn btn-wa js-wa" href="#">Confirmer avec ma plaque sur WhatsApp</a>';
    } else if (ss === "oui" || ss === "nsp"){
      var head = ss === "oui" ? "Start & Stop&nbsp;: EFB ou AGM selon le modèle" : "On identifie votre batterie avec la plaque";
      forfait = ss === "oui" ? "Start & Stop" : "à identifier";
      html = '<h3>' + head + '</h3>' +
        '<p class="price">' + CONFIG.prices.efb + ' € <small>à</small> ' + CONFIG.prices.agm80 + ' €</p>' +
        '<p>Le type de batterie dépend du modèle exact. Envoyez votre plaque&nbsp;: je vous confirme le forfait ferme en quelques minutes, avant de partir.</p>' +
        '<a class="btn btn-wa js-wa" href="#">Envoyer ma plaque sur WhatsApp</a>' +
        '<a class="btn btn-call js-call-dyn" href="tel:'+CONFIG.phoneIntl+'">Appeler</a>';
    } else {
      result.className = "result empty";
      result.innerHTML = "<p>Répondez aux deux questions pour voir votre forfait.</p>";
      return;
    }
    result.className = "result";
    result.innerHTML = html;
    waState.forfait = forfait;
    $("#f-forfait").value = forfait;
    refreshWa();
    $$(".js-call-dyn", result).forEach(function(a){ a.addEventListener("click", function(){ track("call_click",{source:"estimateur"}); }); });
    track("estimate_shown", {forfait: forfait});
  }
  $$('#estim input').forEach(function(i){ i.addEventListener("change", render); });

  /* ---------- formulaire de rappel (Formspree, AJAX) ---------- */
  var form = $("#rappel"), msg = $("#form-msg");
  function setErr(input, errEl, text){
    input.setAttribute("aria-invalid", text ? "true" : "false");
    errEl.textContent = text || "";
  }
  form.addEventListener("submit", function(e){
    e.preventDefault();
    var tel = $("#f-tel"), cp = $("#f-cp"), ok = true;
    var telDigits = tel.value.replace(/[^\d+]/g,"");
    if (!/^(\+33|0)\d{9}$/.test(telDigits)) { setErr(tel, $("#e-tel"), "Entrez un numéro à 10 chiffres, par exemple 06 12 34 56 78."); ok=false; } else setErr(tel, $("#e-tel"));
    if (!/^(75|92|93|94|77|78|91|95)\d{3}$/.test(cp.value.trim())) { setErr(cp, $("#e-cp"), "Entrez un code postal d'Île-de-France à 5 chiffres."); ok=false; } else setErr(cp, $("#e-cp"));
    if (!ok) { (tel.getAttribute("aria-invalid")==="true"?tel:cp).focus(); return; }
    if (form._gotcha && form._gotcha.value) return;

    var btn = form.querySelector('button[type=submit]');
    btn.disabled = true; btn.textContent = "Envoi…";
    msg.className = "form-msg"; msg.textContent = "";
    fetch(CONFIG.formspree, { method:"POST", body:new FormData(form), headers:{Accept:"application/json"} })
      .then(function(r){
        if (!r.ok) throw new Error();
        form.reset();
        msg.className = "form-msg ok";
        msg.textContent = "Demande envoyée. Je vous rappelle dans les " + CONFIG.callbackDelay + ".";
        btn.textContent = "Demande envoyée";
        track("generate_lead", {source:"formulaire"});
      })
      .catch(function(){
        btn.disabled = false; btn.textContent = "Être rappelé";
        msg.className = "form-msg ko";
        msg.textContent = "L'envoi n'a pas abouti. Appelez-moi directement au " + CONFIG.phoneDisplay + ".";
      });
  });
})();
