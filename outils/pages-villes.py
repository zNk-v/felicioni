# -*- coding: utf-8 -*-
"""Génère une page par commune desservie : /renovation-<ville>/index.html

Usage (depuis la racine du site) :  python3 outils/pages-villes.py
L'en-tête, le pied de page et les scripts sont recopiés depuis blog/index.html,
qui se trouve à la même profondeur de dossier. Après une modification du menu
ou du pied de page du site, relancer le script.

Règles de contenu : aucun chantier inventé, aucun prix attribué à l'entreprise,
aucune promesse de délai. Les mots-clés viennent des suggestions de recherche
Google relevées le 29/11/2026 (rénovation, salle de bain, carreleur,
isolation des combles, ravalement de façade, terrasse bois).
"""
import html, json, os, re

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://entreprise-felicioni.com"
DATE = "2026-11-29"
TEL = "06 87 81 45 85"

# --------------------------------------------------------------------------
# Photos réelles des chantiers d'Enzo (largeur 960 px, ratio en hauteur)
# --------------------------------------------------------------------------
PHOTOS = {
    "sdb": ("sdb", 960, 2083, "Salle de bain rénovée avec baignoire, double vasque et frise mosaïque"),
    "sdb-marbre": ("sdb-marbre", 960, 1450, "Salle de bain rénovée en marbre gris avec douche à l’italienne"),
    "cuisine": ("cuisine", 960, 1280, "Cuisine rénovée par Entreprise Felicioni"),
    "carrelage": ("carrelage", 960, 1280, "Carrelage grand format posé par Entreprise Felicioni"),
    "facade": ("facade", 960, 1280, "Façade de maison rénovée par Entreprise Felicioni"),
    "villa": ("villa-interieur", 960, 1280, "Intérieur de villa entièrement rénové par Entreprise Felicioni"),
    "verriere": ("renovation-interieure-placo-verriere-toulouse", 960, 720, "Pièce en rénovation à Toulouse : cloisons placo bandées et verrière d’atelier posée"),
    "travertin": ("terrasse-travertin-maison-bannieres", 960, 1280, "Terrasse en travertin posée le long d’une maison"),
    "exterieurs": ("exterieurs", 960, 1280, "Aménagement extérieur réalisé par Entreprise Felicioni"),
}

# --------------------------------------------------------------------------
# Les six métiers. {v} = nom de la commune. Le texte de base est commun,
# chaque ville ajoute sa propre phrase (clé "accents").
# --------------------------------------------------------------------------
METIERS = [
    ("complete", "Rénovation complète de maison à {v}", [
     "De la dépose au second œuvre, on reprend toute la maison : cloisons, plâtrerie, sols, salle de bain, cuisine. "
     "Vous avez un seul interlocuteur, qui coordonne les corps de métier du devis à la réception.",
     "Quand tout est à reprendre, on s’occupe de l’ensemble : démolition, cloisons en plaque de plâtre, électricité et plomberie avec nos partenaires, puis les finitions. "
     "Un seul devis, un seul planning, un seul interlocuteur.",
     "Une rénovation complète se prépare pièce par pièce. On établit l’ordre des travaux avec vous, on coordonne chaque corps de métier "
     "et on vous rend une maison terminée, sans artisan à relancer."]),
    ("sdb", "Rénovation de salle de bain à {v}", [
     "Douche à l’italienne, remplacement de baignoire, plomberie, carrelage et faïence : on refait la pièce entièrement. "
     "Le devis détaille chaque poste, de la dépose à la pose des accessoires.",
     "On transforme une salle de bain du sol au plafond : dépose, reprise des arrivées d’eau, étanchéité sous carrelage, faïence et meubles. "
     "La douche de plain-pied remplace souvent la baignoire.",
     "Une salle de bain refaite tient vingt ans si l’étanchéité est soignée. On la traite sous chaque carrelage avant de poser la faïence, "
     "puis on installe la vasque, la robinetterie et les rangements."]),
    ("cuisine", "Rénovation de cuisine à {v}", [
     "Dépose de l’ancienne cuisine, reprise des réseaux, revêtements de sol et de mur, pose des meubles. "
     "On repense l’implantation avec vous avant d’ouvrir les murs.",
     "On démonte l’ancienne cuisine, on déplace les arrivées si l’implantation change, puis on reprend sols et murs avant de poser les meubles. "
     "Vous retrouvez une pièce prête à servir.",
     "Ouvrir la cuisine sur le séjour, changer l’îlot de place, refaire la crédence : on adapte les réseaux et les revêtements à votre plan, "
     "et on pose les meubles que vous avez choisis."]),
    ("carrelage", "Carreleur à {v} : sols et faïence", [
     "Sols et murs, grands formats ou mosaïque, intérieur comme extérieur. "
     "La préparation du support compte autant que la pose : c’est elle qui évite les carreaux qui sonnent creux.",
     "Pose de carrelage au sol, faïence murale, grands formats rectifiés, pierre naturelle en extérieur. "
     "On contrôle la planéité du support avant de poser, pour des joints réguliers.",
     "Un carrelage réussi se voit aux joints et aux coupes. On calepine la pièce avant de commencer, "
     "pour que les découpes tombent aux bons endroits, en intérieur comme sur une terrasse."]),
    ("isolation", "Isolation et ravalement de façade à {v}", [
     "Isolation des murs et des combles, enduit, nettoyage et ravalement de façade. "
     "Une maison mieux isolée chauffe moins l’hiver et garde la fraîcheur l’été.",
     "Nettoyage de crépi, traitement contre les mousses, hydrofuge, reprise d’enduit : on remet la façade en état. "
     "À l’intérieur, on isole murs et combles pour gagner en confort.",
     "Une façade encrassée ne demande pas toujours un ravalement complet. On diagnostique l’enduit avant de proposer un nettoyage ou une reprise, "
     "et on traite l’isolation quand elle manque."]),
    ("exterieurs", "Terrasses et extérieurs à {v}", [
     "Terrasse en bois ou en carrelage, contour de piscine, dallage, mur de clôture. "
     "On prolonge la maison dehors avec les mêmes exigences de finition qu’à l’intérieur.",
     "Terrasse sur lambourdes, plage de piscine, dalle béton, enduit de mur de clôture : on aménage le jardin "
     "comme une pièce de plus.",
     "Bois exotique, pin traité, travertin ou carrelage : on choisit le revêtement de la terrasse selon l’exposition et l’usage, "
     "puis on prépare un support qui ne bougera pas."]),
]

# --------------------------------------------------------------------------
# Données propres à chaque commune
# --------------------------------------------------------------------------
VILLES = [
 {
  "slug": "colomiers", "ordre": "sdb isolation complete cuisine carrelage exterieurs", "nom": "Colomiers", "cp": "31770", "minutes": 10, "photo": "sdb",
  "titre": "Rénovation à Colomiers (31770) : salle de bain, cuisine, carrelage",
  "desc": "Entreprise de rénovation à Colomiers : maison, salle de bain, cuisine, carrelage, isolation des combles. À 10 min, devis gratuit au 06 87 81 45 85.",
  "lead": "Colomiers est notre voisine directe : depuis notre dépôt de Tournefeuille, on y est en dix minutes. On y rénove des maisons, des appartements et des salles de bain, avec la même équipe du premier rendez-vous à la réception du chantier.",
  "bati": [
    "Colomiers s’est construite en grande partie à partir des années 1960, quand elle est devenue ville nouvelle. Beaucoup de logements datent de cette époque ou des deux décennies suivantes : pavillons de lotissement, petites résidences, appartements en immeuble.",
    "Sur ce bâti, les demandes reviennent souvent : salle de bain d’origine à refaire, carrelage des années 80 à remplacer, combles peu ou pas isolés. Une rénovation bien menée change le confort de la maison sans toucher à sa structure.",
  ],
  "accents": {"sdb": "À Colomiers, la plupart des demandes portent sur des salles de bain d’origine, avec baignoire à remplacer par une douche de plain-pied.",
              "isolation": "Les recherches sur l’isolation des combles à Colomiers montrent que c’est souvent le premier poste à traiter dans une maison des années 70."},
  "voisins": ["tournefeuille", "pibrac", "blagnac", "toulouse"],
  "faq": [
    ("Intervenez-vous dans tous les quartiers de Colomiers ?", "Oui. Notre dépôt est à Tournefeuille, à une dizaine de minutes : on se déplace dans toute la commune pour le rendez-vous de devis comme pour le chantier."),
    ("Peut-on remplacer une baignoire par une douche à l’italienne en appartement ?", "Souvent, oui. Tout dépend de la pente possible pour l’évacuation. On le vérifie sur place avant de chiffrer. En copropriété, prévenez aussi le syndic avant le début des travaux."),
    ("Le devis est-il payant ?", "Non. On se déplace, on mesure et vous recevez un devis détaillé ligne par ligne, gratuit et sans engagement."),
  ],
 },
 {
  "slug": "plaisance-du-touch", "ordre": "sdb carrelage exterieurs cuisine complete isolation", "nom": "Plaisance-du-Touch", "cp": "31830", "minutes": 12, "photo": "travertin",
  "titre": "Rénovation à Plaisance-du-Touch : salle de bain, carrelage, terrasse",
  "desc": "Rénovation de maison à Plaisance-du-Touch : salle de bain, cuisine, carrelage, terrasses. Basés à Tournefeuille. Devis gratuit au 06 87 81 45 85.",
  "lead": "Plaisance-du-Touch est à une douzaine de minutes de notre dépôt de Tournefeuille. On y intervient pour des rénovations intérieures, des salles de bain et beaucoup d’aménagements extérieurs.",
  "bati": [
    "La commune s’est surtout étendue en maisons individuelles avec jardin, le long du Touch et autour du centre. Une bonne partie de ces maisons ont aujourd’hui entre vingt et quarante ans.",
    "C’est l’âge où l’on refait la salle de bain, où l’on change le carrelage du séjour et où l’on pense enfin à la terrasse. Les recherches les plus fréquentes à Plaisance-du-Touch portent d’ailleurs sur la salle de bain et le carrelage.",
  ],
  "accents": {"carrelage": "À Plaisance-du-Touch, on pose autant de carrelage en intérieur que sur des terrasses et des plages de piscine.",
              "exterieurs": "Les maisons de Plaisance-du-Touch ont souvent un jardin assez grand pour une terrasse ou un contour de piscine."},
  "voisins": ["tournefeuille", "la-salvetat-saint-gilles", "fonsorbes", "cugnaux"],
  "faq": [
    ("Faut-il déclarer une terrasse à Plaisance-du-Touch ?", "Une terrasse de plain-pied n’a en général pas besoin d’autorisation. Une terrasse surélevée, ou couverte, peut demander une déclaration préalable. Le service urbanisme de la mairie de Plaisance-du-Touch confirme ce qui s’applique à votre parcelle."),
    ("Refaites-vous le carrelage d’une maison habitée ?", "Oui. On organise le chantier pièce par pièce pour que vous puissiez continuer à vivre chez vous, et on protège ce qui n’est pas concerné par les travaux."),
    ("Le devis est-il payant ?", "Non. Le rendez-vous et le devis détaillé sont gratuits et sans engagement."),
  ],
 },
 {
  "slug": "cugnaux", "ordre": "isolation sdb complete carrelage cuisine exterieurs", "nom": "Cugnaux", "cp": "31270", "minutes": 10, "photo": "facade",
  "titre": "Rénovation à Cugnaux (31270) : salle de bain, façade, isolation",
  "desc": "Rénovation à Cugnaux : salle de bain, cuisine, carrelage, ravalement de façade, isolation des combles. Devis gratuit au 06 87 81 45 85.",
  "lead": "Cugnaux touche Tournefeuille par le sud-est : on y est en dix minutes. On y rénove des salles de bain, des intérieurs complets et des façades.",
  "bati": [
    "Ancien village devenu une ville de la métropole, Cugnaux mélange un centre ancien et de nombreux lotissements construits à partir des années 1970.",
    "Dans les deux cas, les façades vieillissent : crépi encrassé, mousses côté nord, fissures fines. Les recherches de ravalement de façade et d’isolation des combles reviennent souvent à Cugnaux, et ce sont deux chantiers qu’on mène régulièrement.",
  ],
  "accents": {"isolation": "À Cugnaux, on intervient souvent sur des façades en crépi qu’un simple nettoyage et un hydrofuge suffisent à remettre en état.",
              "sdb": "Les recherches de rénovation de salle de bain à Cugnaux arrivent juste derrière la façade : c’est l’autre gros poste des maisons des années 70 et 80."},
  "voisins": ["tournefeuille", "villeneuve-tolosane", "frouzins", "toulouse"],
  "faq": [
    ("Un ravalement de façade à Cugnaux demande-t-il une autorisation ?", "Cela dépend de la commune et du secteur. Certaines communes imposent une déclaration préalable pour tout ravalement. Le service urbanisme de la mairie de Cugnaux vous dit ce qui s’applique à votre adresse."),
    ("Nettoyage ou ravalement : comment savoir ce qu’il faut ?", "Si l’enduit est sain et simplement sale, un nettoyage suivi d’un hydrofuge suffit. S’il est fissuré ou s’il se décolle, il faut le reprendre. On fait le diagnostic sur place, avant le devis."),
    ("Le devis est-il payant ?", "Non. On se déplace gratuitement à Cugnaux et vous recevez un devis détaillé sans engagement."),
  ],
 },
 {
  "slug": "blagnac", "ordre": "sdb complete cuisine carrelage isolation exterieurs", "nom": "Blagnac", "cp": "31700", "minutes": 20, "photo": "sdb-marbre",
  "titre": "Rénovation à Blagnac (31700) : appartement, salle de bain, cuisine",
  "desc": "Rénovation d’appartement et de maison à Blagnac : salle de bain, cuisine, carrelage, isolation. Devis gratuit au 06 87 81 45 85.",
  "lead": "Blagnac est à une vingtaine de minutes de notre dépôt de Tournefeuille. On y rénove des appartements, des maisons et surtout des salles de bain.",
  "bati": [
    "Blagnac réunit un centre ancien en bord de Garonne, des quartiers pavillonnaires et des résidences récentes comme celles du quartier Andromède.",
    "En appartement, les chantiers se concentrent sur la salle de bain, la cuisine et les sols. En maison, on retrouve les mêmes demandes qu’ailleurs dans l’ouest toulousain : rénovation complète, isolation, carrelage.",
  ],
  "accents": {"sdb": "À Blagnac, une bonne partie de nos demandes concernent des salles de bain d’appartement, où l’accès et l’évacuation des gravats se préparent avant le premier jour.",
              "complete": "En appartement à Blagnac, on prévient le syndic et on respecte les horaires du règlement de copropriété."},
  "voisins": ["colomiers", "toulouse", "pibrac", "tournefeuille"],
  "faq": [
    ("Rénovez-vous des appartements en copropriété à Blagnac ?", "Oui. On prévoit la protection des parties communes et l’évacuation des gravats, et on respecte les horaires fixés par le règlement de copropriété. Pensez à prévenir le syndic avant le début du chantier."),
    ("Peut-on poser une douche à l’italienne dans un appartement ?", "Souvent, oui, mais il faut vérifier la pente possible pour l’évacuation. On le contrôle sur place avant de vous proposer une solution."),
    ("Le devis est-il payant ?", "Non. Le déplacement à Blagnac pour le devis est gratuit et sans engagement."),
  ],
 },
 {
  "slug": "toulouse", "ordre": "complete sdb isolation cuisine carrelage exterieurs", "nom": "Toulouse", "cp": "31000", "minutes": 10, "photo": "verriere",
  "nom_long": "Toulouse ouest", "legende": "Rénovation intérieure à Toulouse : cloisons en plaque de plâtre et verrière d’atelier.",
  "titre": "Rénovation à Toulouse ouest : appartement, maison, salle de bain",
  "desc": "Rénovation d’appartement et de maison à Toulouse ouest : Lardenne, Saint-Simon, Saint-Cyprien. Salle de bain, cuisine, façade. Devis au 06 87 81 45 85.",
  "lead": "Depuis Tournefeuille, les quartiers ouest de Toulouse sont à quelques minutes : Saint-Martin-du-Touch, Lardenne, Saint-Simon, puis Purpan et Saint-Cyprien. On y rénove des appartements, des maisons toulousaines et des salles de bain.",
  "bati": [
    "Toulouse ouest mélange deux types de logement. Côté Saint-Cyprien et Purpan, beaucoup d’appartements anciens, souvent en copropriété. Côté Lardenne et Saint-Martin-du-Touch, des maisons, dont des toulousaines en brique et des pavillons plus récents.",
    "Les recherches à Toulouse portent beaucoup sur la rénovation d’appartement et la rénovation intérieure. C’est le cas du chantier en photo : cloisons reprises en plaque de plâtre et verrière d’atelier posée pour ouvrir la pièce.",
  ],
  "accents": {"complete": "À Toulouse, nos chantiers de rénovation intérieure vont de la reprise des cloisons à la pose d’une verrière, comme sur la photo de cette page.",
              "isolation": "À Toulouse, le ravalement et le nettoyage de façade sont parmi les travaux les plus recherchés, en maison comme en copropriété."},
  "voisins": ["tournefeuille", "colomiers", "blagnac", "cugnaux"],
  "blog": True,
  "faq": [
    ("Dans quels quartiers de Toulouse intervenez-vous ?", "Surtout dans l’ouest de la ville, le plus proche de notre dépôt de Tournefeuille : Saint-Martin-du-Touch, Lardenne, Saint-Simon, Purpan, Saint-Cyprien. Pour un chantier complet, on se déplace dans le reste de Toulouse."),
    ("Comment se passe une rénovation d’appartement en copropriété ?", "On prévient le syndic, on protège les parties communes et on respecte les horaires du règlement. L’évacuation des gravats se prévoit avant le premier jour de chantier."),
    ("Le devis est-il payant ?", "Non. On se déplace, on mesure et vous recevez un devis détaillé, gratuit et sans engagement."),
  ],
 },
 {
  "slug": "pibrac", "ordre": "complete exterieurs sdb cuisine carrelage isolation", "nom": "Pibrac", "cp": "31820", "minutes": 15, "photo": "villa",
  "titre": "Rénovation à Pibrac (31820) : maison, salle de bain, terrasse",
  "desc": "Rénovation à Pibrac : maison complète, salle de bain, cuisine, carrelage, terrasses. À 15 min de Tournefeuille. Devis gratuit au 06 87 81 45 85.",
  "lead": "Pibrac est à un quart d’heure de notre dépôt de Tournefeuille, en passant par Colomiers. On y intervient surtout sur des maisons : rénovation complète, salle de bain, extérieurs.",
  "bati": [
    "Commune résidentielle connue pour la basilique Sainte-Germaine et la forêt de Bouconne toute proche, Pibrac compte surtout des maisons individuelles avec terrain.",
    "Ce sont des chantiers où l’intérieur et l’extérieur se répondent : une rénovation de séjour qui s’ouvre sur une nouvelle terrasse, une salle de bain refaite au moment d’agrandir.",
  ],
  "accents": {"exterieurs": "À Pibrac, les terrains permettent souvent une terrasse généreuse : on adapte le choix du bois ou du carrelage à l’exposition.",
              "complete": "Les maisons de Pibrac se prêtent bien à une rénovation complète, menée par étapes si vous restez dans les lieux."},
  "voisins": ["colomiers", "leguevin", "la-salvetat-saint-gilles", "blagnac"],
  "faq": [
    ("Intervenez-vous à Pibrac pour une rénovation complète ?", "Oui. On coordonne tous les corps de métier et vous avez un seul interlocuteur, du devis à la réception."),
    ("Peut-on rester dans la maison pendant les travaux ?", "Souvent, oui. On organise le chantier par zones pour garder une partie de la maison habitable. On en parle dès le rendez-vous de devis."),
    ("Le devis est-il payant ?", "Non. Le déplacement à Pibrac et le devis détaillé sont gratuits et sans engagement."),
  ],
 },
 {
  "slug": "leguevin", "ordre": "carrelage exterieurs complete sdb cuisine isolation", "nom": "Léguevin", "cp": "31490", "minutes": 18, "photo": "exterieurs",
  "titre": "Rénovation à Léguevin (31490) : maison, carrelage, terrasse",
  "desc": "Rénovation de maison à Léguevin : salle de bain, cuisine, carreleur, isolation, terrasses et piscines. Devis gratuit au 06 87 81 45 85.",
  "lead": "Léguevin est à moins de vingt minutes de notre dépôt de Tournefeuille, par la route d’Auch. On y rénove des maisons de l’intérieur jusqu’au jardin.",
  "bati": [
    "Aux portes du Gers, entre la forêt de Bouconne et la campagne, Léguevin compte surtout des maisons avec terrain, anciennes ou plus récentes.",
    "Les demandes y portent beaucoup sur le carrelage, intérieur comme extérieur, et sur l’aménagement autour de la maison : terrasse, plage de piscine, mur de clôture.",
  ],
  "accents": {"carrelage": "À Léguevin, la recherche « carreleur » revient souvent : on pose aussi bien un carrelage de séjour qu’une terrasse en pierre naturelle.",
              "exterieurs": "Les terrains de Léguevin laissent de la place pour une plage de piscine ou une grande terrasse."},
  "voisins": ["pibrac", "la-salvetat-saint-gilles", "plaisance-du-touch", "colomiers"],
  "faq": [
    ("Posez-vous du carrelage extérieur à Léguevin ?", "Oui : terrasses, plages de piscine, pierre naturelle comme le travertin. Le support et les pentes sont préparés avant la pose pour que l’eau s’évacue."),
    ("Intervenez-vous au-delà de Léguevin, vers le Gers ?", "Oui, pour les chantiers complets. On a déjà travaillé à Pujaudran, de l’autre côté de la limite du Gers."),
    ("Le devis est-il payant ?", "Non. Le rendez-vous à Léguevin et le devis détaillé sont gratuits."),
  ],
 },
 {
  "slug": "fonsorbes", "ordre": "sdb carrelage exterieurs complete cuisine isolation", "nom": "Fonsorbes", "cp": "31470", "minutes": 15, "photo": "carrelage",
  "titre": "Rénovation à Fonsorbes (31470) : salle de bain, carrelage, terrasse",
  "desc": "Rénovation à Fonsorbes : salle de bain, cuisine, carrelage, isolation, terrasses. À 15 min de Tournefeuille. Devis gratuit au 06 87 81 45 85.",
  "lead": "Fonsorbes est à un quart d’heure de notre dépôt de Tournefeuille, par Plaisance-du-Touch. On y refait des salles de bain, des sols et des extérieurs.",
  "bati": [
    "Fonsorbes a beaucoup grandi depuis les années 1990, en lotissements de maisons individuelles. Une grande partie du parc a donc entre quinze et trente ans.",
    "À cet âge, les finitions d’origine arrivent en fin de course : salle de bain à moderniser, carrelage à remplacer, jardin à aménager. Les recherches de rénovation de salle de bain et de carrelage dominent à Fonsorbes.",
  ],
  "accents": {"sdb": "À Fonsorbes, beaucoup de salles de bain d’origine ont une baignoire qu’on remplace par une douche de plain-pied.",
              "carrelage": "Le carrelage revient souvent dans les recherches à Fonsorbes : sols de séjour, faïence de salle de bain et terrasses."},
  "voisins": ["plaisance-du-touch", "frouzins", "cugnaux", "tournefeuille"],
  "faq": [
    ("Combien coûte une rénovation de salle de bain à Fonsorbes ?", "Le prix dépend de la surface, de la plomberie à reprendre et des matériaux choisis. On vient mesurer sur place et vous recevez un devis détaillé poste par poste, gratuit."),
    ("Remplacez-vous un carrelage sans tout casser ?", "Parfois, on peut poser sur l’ancien carrelage s’il est sain et bien collé. Sinon, on dépose. On le vérifie sur place avant de vous proposer la solution."),
    ("Le devis est-il payant ?", "Non. Le rendez-vous et le devis sont gratuits et sans engagement."),
  ],
 },
 {
  "slug": "frouzins", "ordre": "cuisine sdb carrelage isolation complete exterieurs", "nom": "Frouzins", "cp": "31270", "minutes": 13, "photo": "cuisine",
  "titre": "Rénovation à Frouzins (31270) : cuisine, salle de bain, carrelage",
  "desc": "Rénovation de maison à Frouzins : cuisine, salle de bain, carrelage, façade, terrasses. Basés à Tournefeuille. Devis gratuit au 06 87 81 45 85.",
  "lead": "Frouzins est à un petit quart d’heure de notre dépôt de Tournefeuille, en passant par Cugnaux. On y rénove des cuisines, des salles de bain et des maisons entières.",
  "bati": [
    "Commune résidentielle au sud de Cugnaux, Frouzins compte surtout des maisons individuelles, du village ancien aux lotissements plus récents.",
    "On y mène les chantiers classiques d’une maison qui a vécu : cuisine à repenser, salle de bain à refaire, carrelage à remplacer, façade à rafraîchir.",
  ],
  "accents": {"cuisine": "À Frouzins, la rénovation de cuisine va souvent avec celle du sol du séjour attenant : on traite les deux dans le même chantier.",
              "isolation": "À Frouzins, le nettoyage de façade suffit souvent à redonner un coup de neuf à un crépi sain."},
  "voisins": ["cugnaux", "villeneuve-tolosane", "fonsorbes", "tournefeuille"],
  "faq": [
    ("Faites-vous la cuisine et le carrelage dans le même chantier ?", "Oui. On enchaîne dépose, réseaux, sols et pose des meubles avec la même équipe, ce qui évite les attentes entre deux artisans."),
    ("Intervenez-vous à Frouzins pour de petits travaux ?", "On privilégie les chantiers de rénovation, d’une pièce à la maison entière. Appelez-nous pour en parler, on vous dit tout de suite si on peut intervenir."),
    ("Le devis est-il payant ?", "Non. Le déplacement à Frouzins et le devis détaillé sont gratuits."),
  ],
 },
 {
  "slug": "villeneuve-tolosane", "ordre": "complete carrelage isolation sdb cuisine exterieurs", "nom": "Villeneuve-Tolosane", "cp": "31270", "minutes": 12, "photo": "sdb",
  "titre": "Rénovation à Villeneuve-Tolosane : salle de bain, carrelage, façade",
  "desc": "Rénovation à Villeneuve-Tolosane : salle de bain, cuisine, carreleur, ravalement de façade, terrasses. Devis gratuit au 06 87 81 45 85.",
  "lead": "Villeneuve-Tolosane est à une douzaine de minutes de notre dépôt de Tournefeuille, juste après Cugnaux. On y rénove des maisons, des salles de bain et des façades.",
  "bati": [
    "Voisine de Cugnaux et de Frouzins, Villeneuve-Tolosane est une commune surtout pavillonnaire, avec des maisons de plusieurs époques.",
    "Les recherches d’entreprise de rénovation, de carreleur et de façade y reviennent souvent. Ce sont trois métiers qu’on réunit dans la même équipe, ce qui simplifie les chantiers qui touchent à plusieurs postes.",
  ],
  "accents": {"carrelage": "À Villeneuve-Tolosane, on cherche souvent un carreleur : on intervient pour une pièce comme pour toute la maison.",
              "isolation": "À Villeneuve-Tolosane, on traite les façades du nettoyage simple jusqu’au ravalement complet."},
  "voisins": ["cugnaux", "frouzins", "toulouse", "tournefeuille"],
  "faq": [
    ("Êtes-vous une entreprise générale ou un artisan spécialisé ?", "Les deux. On réalise nous-mêmes la plupart des travaux et on coordonne les autres corps de métier. Vous gardez un seul interlocuteur pour tout le chantier."),
    ("Faut-il une autorisation pour ravaler une façade à Villeneuve-Tolosane ?", "Cela dépend du secteur. Le service urbanisme de la mairie de Villeneuve-Tolosane vous dit si une déclaration préalable est nécessaire pour votre adresse."),
    ("Le devis est-il payant ?", "Non. Le rendez-vous et le devis détaillé sont gratuits et sans engagement."),
  ],
 },
 {
  "slug": "la-salvetat-saint-gilles", "ordre": "sdb cuisine carrelage exterieurs complete isolation", "nom": "La Salvetat-Saint-Gilles", "cp": "31880", "minutes": 10, "photo": "sdb-marbre",
  "titre": "Rénovation à La Salvetat-Saint-Gilles : salle de bain, cuisine",
  "desc": "Rénovation à La Salvetat-Saint-Gilles : salle de bain, cuisine, carrelage, isolation, terrasses. Devis gratuit au 06 87 81 45 85.",
  "lead": "La Salvetat-Saint-Gilles est à dix minutes de notre dépôt de Tournefeuille. On y rénove des maisons, des salles de bain et des cuisines.",
  "bati": [
    "Entre Plaisance-du-Touch et Léguevin, La Salvetat-Saint-Gilles est une commune résidentielle faite surtout de maisons individuelles en lotissement.",
    "Dans ces maisons, la salle de bain et la cuisine sont les deux pièces qu’on refait le plus souvent, suivies du carrelage et des extérieurs.",
  ],
  "accents": {"sdb": "À La Salvetat-Saint-Gilles, on remplace souvent une baignoire d’origine par une grande douche, avec faïence toute hauteur.",
              "cuisine": "Les cuisines des maisons de La Salvetat-Saint-Gilles s’ouvrent souvent sur le séjour : on reprend alors le sol des deux pièces."},
  "voisins": ["plaisance-du-touch", "leguevin", "pibrac", "tournefeuille"],
  "faq": [
    ("Intervenez-vous rapidement à La Salvetat-Saint-Gilles ?", "Notre dépôt est à dix minutes, à Tournefeuille. On fixe le rendez-vous de devis avec vous dès votre appel."),
    ("Pouvez-vous refaire salle de bain et cuisine en même temps ?", "Oui. On organise les deux chantiers pour que la maison reste utilisable, avec un seul interlocuteur pour tout."),
    ("Le devis est-il payant ?", "Non. Le devis est gratuit et sans engagement."),
  ],
 },
]

# Tournefeuille n'a pas de page dédiée : c'est la page d'accueil.
NOMS = {v["slug"]: v.get("nom_long", v["nom"]) for v in VILLES}
NOMS["tournefeuille"] = "Tournefeuille"
URLS = {v["slug"]: f"../renovation-{v['slug']}/" for v in VILLES}
URLS["tournefeuille"] = "../"

e = html.escape


def morceaux_blog():
    """Récupère l'en-tête (de <body> à <main>) et la fin (footer, scripts) du blog."""
    s = open(os.path.join(RACINE, "blog/index.html"), encoding="utf-8").read()
    debut = s[s.index("<body>"):s.index('<main id="main">')]
    fin = s[s.index("</main>") + len("</main>"):]
    tete = s[s.index("<head>") + len("<head>"):s.index("<title>")]  # charset, viewport
    liens = s[s.index('<link rel="icon"'):s.index('<script type="application/ld+json">')]
    return tete, liens, debut, fin


def photo_html(cle, alt_ville):
    base, w, h, alt = PHOTOS[cle]
    return (f'<figure class="post__cover city__photo"><picture>'
            f'<source type="image/webp" srcset="../img/{base}-480.webp 480w, ../img/{base}-960.webp 960w" sizes="(min-width:768px) 420px, 100vw">'
            f'<img src="../img/{base}-960.jpg" srcset="../img/{base}-480.jpg 480w, ../img/{base}-960.jpg 960w" sizes="(min-width:768px) 420px, 100vw" '
            f'width="{w}" height="{h}" alt="{e(alt)}" fetchpriority="high" decoding="async"></picture>'
            f'<figcaption>{e(alt_ville)}</figcaption></figure>')


def page(v, tete, liens, debut, fin):
    nom = v.get("nom_long", v["nom"])
    url = f"{SITE}/renovation-{v['slug']}/"
    metiers_html = []
    par_cle = {c: (t, var) for c, t, var in METIERS}
    rang = VILLES.index(v)
    for j, cle in enumerate(v["ordre"].split()):
        titre, variantes = par_cle[cle]
        texte = variantes[(rang + j) % len(variantes)]
        acc = v["accents"].get(cle, "")
        metiers_html.append(f'      <h3>{e(titre.format(v=v["nom"]))}</h3>\n      <p>{e(texte)}{(" " + e(acc)) if acc else ""}</p>')
    voisins = " · ".join(f'<a href="{URLS[s]}">{e(NOMS[s])}</a>' for s in v["voisins"])
    faq_html = "\n".join(f"      <details>\n        <summary>{e(q)}</summary>\n        <p>{e(a)}</p>\n      </details>" for q, a in v["faq"])
    blog = ""
    if v.get("blog") or v["slug"] in ("plaisance-du-touch", "leguevin", "pibrac", "cugnaux"):
        blog = ('\n    <p>Pour préparer votre projet, nos guides détaillent les prix et les démarches : '
                '<a href="../blog/terrasse-bois-toulouse/">terrasse en bois</a>, '
                '<a href="../blog/terrasse-bois-piscine-toulouse/">terrasse autour d’une piscine</a> et '
                '<a href="../blog/nettoyage-facade-toulouse/">nettoyage de façade</a>.</p>')
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Service", "@id": url + "#service",
             "name": f"Rénovation de maison et d’appartement à {nom}",
             "serviceType": "Rénovation de maison et d’appartement",
             "url": url,
             "provider": {"@id": f"{SITE}/#entreprise"},
             "areaServed": {"@type": "City", "name": v["nom"], "postalCode": v["cp"]},
             "hasOfferCatalog": {"@type": "OfferCatalog", "name": f"Travaux à {nom}",
                                 "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": t.format(v=v["nom"])}} for _, t, _ in METIERS]}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Accueil", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Zone d’intervention", "item": f"{SITE}/#zone"},
                {"@type": "ListItem", "position": 3, "name": nom}]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in v["faq"]]},
        ],
    }
    base_img = PHOTOS[v["photo"]][0]
    return f"""<!doctype html>
<html lang="fr">
<head>{tete}<title>{e(v['titre'])}</title>
<meta name="description" content="{e(v['desc'])}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#16294A">

<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Entreprise Felicioni">
<meta property="og:title" content="{e(v['titre'])}">
<meta property="og:description" content="{e(v['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/{base_img}-960.jpg">
<meta name="twitter:card" content="summary_large_image">

{liens}<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
{debut}<main id="main">
<article class="section wrap post city">

  <p class="crumbs">
    <a href="../">Accueil</a> ›
    <a href="../#zone">Zone d’intervention</a> ›
    <span aria-current="page">{e(nom)}</span>
  </p>

  <div class="city__intro">
    <header class="post__head">
      <p class="overline">{e(v['nom'])} ({v['cp']})</p>
      <h1>Rénovation de maison et d’appartement à {e(nom)}</h1>
      <p class="city__badge"><span class="hero__stars" aria-hidden="true">★★★★★</span> <b>5,0</b> · 19 avis Google · à {v['minutes']} min de notre dépôt</p>
      <p class="city__lead">{e(v['lead'])}</p>
      <div class="postcta__actions">
        <a class="btn btn--primary" href="tel:+33687814585">Appeler le {TEL}</a>
        <a class="btn btn--ghost" href="../#contact">Demander un devis</a>
      </div>
    </header>
    {photo_html(v['photo'], v.get('legende', "Une réalisation d’Entreprise Felicioni."))}
  </div>

  <div class="prose">

    <h2 id="travaux">Nos travaux à {e(nom)}</h2>
{chr(10).join(metiers_html)}

    <h2 id="bati">Les maisons et appartements de {e(nom)}</h2>
    <p>{e(v['bati'][0])}</p>
    <p>{e(v['bati'][1])}</p>

    <h2 id="avis">Ce que disent nos clients</h2>
    <p>Entreprise Felicioni est notée <b>5,0 sur 5</b> par 19 clients sur Google. Un client résume : « Très bon artisan, il nous a refait notre appartement de A à Z. » <a href="../#avis">Lire tous les avis</a>.</p>

    <h2 id="secteur">On intervient aussi autour de {e(nom)}</h2>
    <p>Notre dépôt est au 2 Impasse du Chasselas, à Tournefeuille (31170), à environ {v['minutes']} minutes de {e(nom)}. On se déplace aussi à {voisins}, et dans tout l’ouest toulousain.</p>{blog}

    <h2 id="faq">Questions fréquentes</h2>
    <div class="faq">
{faq_html}
    </div>

  </div>

  <aside class="postcta">
    <h2>Un projet à {e(nom)} ?</h2>
    <p>On se déplace, on mesure, et vous repartez avec un devis détaillé ligne par ligne. Gratuit et sans engagement.</p>
    <div class="postcta__actions">
      <a class="btn btn--primary" href="tel:+33687814585">{TEL}</a>
      <a class="btn btn--ghost" href="../#contact">Demander un devis</a>
    </div>
  </aside>

</article>
</main>{fin}"""


def main():
    tete, liens, debut, fin = morceaux_blog()
    for v in VILLES:
        dossier = os.path.join(RACINE, f"renovation-{v['slug']}")
        os.makedirs(dossier, exist_ok=True)
        with open(os.path.join(dossier, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(v, tete, liens, debut, fin))
    # Sitemap : ajoute / met à jour les pages villes
    sm_path = os.path.join(RACINE, "sitemap.xml")
    sm = open(sm_path, encoding="utf-8").read()
    sm = re.sub(r"\s*<url>\s*<loc>https://entreprise-felicioni\.com/renovation-[^<]+</loc>.*?</url>", "", sm, flags=re.S)
    ajout = "".join(f"\n  <url>\n    <loc>{SITE}/renovation-{v['slug']}/</loc>\n    <lastmod>{DATE}</lastmod>\n  </url>" for v in VILLES)
    sm = sm.replace("</urlset>", ajout.lstrip("\n") + "\n</urlset>")
    open(sm_path, "w", encoding="utf-8").write(sm)
    print(f"{len(VILLES)} pages générées")


if __name__ == "__main__":
    main()
