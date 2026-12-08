import json
U="https://parisbatterie.fr"
COMMON_H=["Prix Annoncé Avant Mon Départ","Rien à Payer Avant Démarrage","Batterie Testée Avant Échange",
 "Batterie Neuve Garantie 2 Ans","7j/7 de 7h à 21h","Paris et Île-de-France","Pas de Remorquage Ni Garage",
 "Mémoire et Réglages Conservés","Depuis 2017 en Île-de-France","L'Artisan Vous Répond","Prix Fixe Affiché sur le Site"]
D=["Je viens là où est votre voiture, je teste puis je change la batterie. Environ 30 minutes.",
   "Prix ferme annoncé avant de partir, sans supplément soir ni week-end. Payé après le test.",
   "Batterie neuve garantie 2 ans pièces et main-d'œuvre. Réglages gardés pendant l'échange.",
   "Start & Stop : la bonne batterie EFB ou AGM et la déclaration au calculateur, comprises."]
G=[
 dict(name="Batterie à domicile", ex=2.00, ph=1.70, url=U+"/", p=("batterie","domicile"),
  h=["Changement Batterie à Domicile","Batterie Changée Chez Vous","Je Viens Où Est Votre Voiture","Start & Stop EFB et AGM"],
  kw=["changement batterie à domicile","changement batterie voiture à domicile","changement de batterie à domicile",
      "changement de batterie voiture à domicile","remplacement batterie voiture à domicile","remplacement batterie à domicile",
      "changer batterie voiture à domicile","batterie voiture à domicile"],
  phr=["batterie à domicile","changement batterie domicile"]),
 dict(name="Dépannage batterie domicile", ex=2.00, ph=1.70, url=U+"/", p=("depannage","batterie"),
  h=["Dépannage Batterie à Domicile","Batterie à Plat ? Je Viens","Redémarrage ou Changement","Batterie Changée Chez Vous"],
  kw=["dépannage batterie voiture à domicile","dépannage batterie à domicile","dépannage batterie domicile","dépannage batterie voiture domicile"],
  phr=["dépannage batterie à domicile"]),
 dict(name="Dépannage batterie Paris", ex=1.80, ph=1.50, url=U+"/paris-75/", p=("batterie","paris"),
  h=["Dépannage Batterie à Paris","Batterie à Plat à Paris ?","Je Viens Où Est Votre Voiture","Batterie Changée Chez Vous"],
  kw=["dépannage batterie paris","dépannage batterie voiture paris","changement batterie voiture paris","batterie voiture paris","dépannage batterie voiture à domicile paris"],
  phr=["dépannage batterie paris"]),
 dict(name="Dépannage batterie", ex=1.80, ph=1.50, url=U+"/", p=("depannage","batterie"),
  h=["Dépannage Batterie Voiture","Batterie à Plat ? Je Viens","Redémarrage ou Changement","Batterie Changée Chez Vous"],
  kw=["dépannage batterie","dépannage batterie voiture","sos dépannage batterie","batterie à plat dépannage","dépannage voiture batterie","voiture ne démarre plus batterie"],
  phr=["dépannage batterie voiture"]),
 dict(name="Redémarrage", ex=1.10, ph=1.00, url=U+"/#redemarrage", p=("batterie","redemarrage"),
  h=["Batterie à Plat ? Je Viens","Redémarrage au Booster","Pas de Booster ? Je Viens","Redémarrage + Test Batterie"],
  kw=["location booster batterie","location booster batterie paris","louer booster batterie","location chargeur batterie voiture",
      "location chargeur de batterie voiture","redémarrer voiture batterie à plat","batterie à plat que faire"],
  phr=["location booster batterie"]),
 dict(name="Start & Stop", ex=1.50, ph=1.30, url=U+"/batterie-start-stop/", p=("batterie","start-stop"),
  h=["Batterie Start & Stop Posée","Déclaration Batterie Incluse","EFB ou AGM, la Bonne Batterie","Changement Batterie à Domicile"],
  kw=["changement batterie start and stop","remplacement batterie start and stop","changer batterie start and stop","changement batterie start stop"],
  phr=["batterie start and stop changement"]),
 dict(name="Changement batterie", ex=0.80, ph=0.70, url=U+"/", p=("batterie","domicile"),
  h=["Batterie Changée Sans Bouger","Changement Batterie à Domicile","Je Viens Où Est Votre Voiture","Batterie Changée Chez Vous"],
  kw=["changement batterie voiture","changer batterie voiture","remplacement batterie voiture","prix changement batterie voiture",
      "changer une batterie de voiture","changement de batterie voiture","remplacer batterie voiture"],
  phr=[]),
 dict(name="Centres auto", ex=0.50, ph=0.50, url=U+"/", p=("batterie","domicile"),
  h=["Pas Besoin d'Aller au Garage","Je Viens à Vous, 7j/7","Batterie Changée Chez Vous","Changement Batterie à Domicile"],
  kw=["changement batterie norauto","changement batterie norauto prix","prix changement batterie norauto","norauto changement batterie",
      "midas changement batterie","changement batterie speedy","prix changement batterie voiture garage"],
  phr=[]),
]
NEG_PHRASE=["acheter","achat","meilleur","quel booster","choisir","amazon","leclerc","carrefour","lidl","auchan","castorama",
 "leroy merlin","brico","cdiscount","iphone","samsung","galaxy","huawei","ipad","macbook","ordinateur","pc portable","téléphone",
 "montre","airpods","trottinette","vélo","scooter","moto","camping car","voiture électrique","comment","tuto","soi même","youtube",
 "vidéo","emploi","formation","recrutement","salaire","câble de démarrage","cable de demarrage","câbles de démarrage","occasion",
 "reconditionnée","recyclage","marseille","lyon","toulouse","bordeaux","lille","nice","nantes","jump starter"]
NEG_EXACT=["booster batterie","booster batterie voiture","booster de batterie","chargeur batterie voiture","chargeur de batterie voiture","batterie voiture"]
errs=[]
for g in G:
    H=g["h"]+[h for h in COMMON_H if h not in g["h"]]
    H=H[:15]; g["H"]=H
    for h in H:
        if len(h)>30: errs.append(("H",g["name"],h,len(h)))
    if len(set(H))!=len(H): errs.append(("dup",g["name"]))
    for x in g["p"]:
        if len(x)>15: errs.append(("path",x))
for d in D:
    if len(d)>90: errs.append(("D",d,len(d)))
print(errs or "OK", [len(g["H"]) for g in G], [len(d) for d in D])
json.dump(dict(G=G,D=D,NEG_PHRASE=NEG_PHRASE,NEG_EXACT=NEG_EXACT),open("spec.json","w"),ensure_ascii=False,indent=1)
