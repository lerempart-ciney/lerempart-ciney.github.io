/* Les Remparts · traductions de la boutique déco et des pièces (16/12/2026).
   Les noms des objets, leur emplacement et les noms des pièces viennent de l'inventaire, en français.
   Ici : la traduction de chaque texte français, dans les 4 autres langues (en, nl, de, es).
   Nouvel objet dans l'inventaire : ajoutez une ligne « 'texte français': {en:'', nl:'', de:'', es:''} ».
   Texte absent de cette liste : l'appli montre le français (rien ne casse). */
(function(){
const T = {
/* ---------- Pièces ---------- */
'Bibliothèque': {en:'Library', nl:'Bibliotheek', de:'Bibliothek', es:'Biblioteca'},
'Cuisine': {en:'Kitchen', nl:'Keuken', de:'Küche', es:'Cocina'},
'Salle à manger': {en:'Dining room', nl:'Eetkamer', de:'Esszimmer', es:'Comedor'},
'Salle billard': {en:'Billiard room', nl:'Biljartkamer', de:'Billardzimmer', es:'Sala de billar'},
'Salon': {en:'Living room', nl:'Woonkamer', de:'Wohnzimmer', es:'Salón'},
'Salon / salle à manger': {en:'Living / dining room', nl:'Woon- en eetkamer', de:'Wohn- und Esszimmer', es:'Salón y comedor'},
'Salle de bain': {en:'Bathroom', nl:'Badkamer', de:'Badezimmer', es:'Baño'},
'Entrée': {en:'Entrance hall', nl:'Inkomhal', de:'Eingangshalle', es:'Entrada'},

/* ---------- Objets à vendre ---------- */
'Bougeoir Nebu or (grand)': {en:'Nebu candle holder, gold (large)', nl:'Kandelaar Nebu, goud (groot)', de:'Kerzenhalter Nebu, gold (groß)', es:'Candelabro Nebu dorado (grande)'},
'Bougeoir Nebu or (large)': {en:'Nebu candle holder, gold (L)', nl:'Kandelaar Nebu, goud (L)', de:'Kerzenhalter Nebu, gold (L)', es:'Candelabro Nebu dorado (L)'},
'Bougeoirs dorés (set)': {en:'Gold candle holders (set)', nl:'Gouden kandelaars (set)', de:'Goldene Kerzenhalter (Set)', es:'Candelabros dorados (juego)'},
'Cheval à bascule bois': {en:'Wooden rocking horse', nl:'Houten hobbelpaard', de:'Schaukelpferd aus Holz', es:'Caballito balancín de madera'},
'Cheval à bascule bois (grand)': {en:'Wooden rocking horse (large)', nl:'Houten hobbelpaard (groot)', de:'Schaukelpferd aus Holz (groß)', es:'Caballito balancín de madera (grande)'},
'Chien cale-porte bouclé écru': {en:'Dog door stop, ecru bouclé', nl:'Deurstopper hond, ecru bouclé', de:'Türstopper Hund, Bouclé ecru', es:'Tope de puerta perro, bouclé crudo'},
'Couple dans demi-cœur (résine)': {en:'Couple in a half-heart (resin)', nl:'Koppel in een half hart (hars)', de:'Paar im halben Herz (Kunstharz)', es:'Pareja en medio corazón (resina)'},
'Coussin « Maison » noir/blanc': {en:'‘Maison’ cushion, black/white', nl:'Kussen ‘Maison’, zwart/wit', de:'Kissen ‚Maison‘, schwarz/weiß', es:'Cojín “Maison” negro/blanco'},
'Éléphants (3 à la suite, résine)': {en:'Elephants (3 in a row, resin)', nl:'Olifanten (3 op een rij, hars)', de:'Elefanten (3 hintereinander, Kunstharz)', es:'Elefantes (3 en fila, resina)'},
'Fauteuil « Teddy » rond bouclé': {en:'Round ‘Teddy’ bouclé armchair', nl:'Ronde fauteuil ‘Teddy’, bouclé', de:'Runder Sessel ‚Teddy‘, Bouclé', es:'Sillón redondo “Teddy” bouclé'},
'Figurine visages imbriqués': {en:'Interlocking faces figurine', nl:'Beeldje met in elkaar grijpende gezichten', de:'Figur mit ineinander verschlungenen Gesichtern', es:'Figura de rostros entrelazados'},
'Figurines acrobates (alu noir)': {en:'Acrobat figurines (black aluminium)', nl:'Beeldjes acrobaten (zwart aluminium)', de:'Akrobaten-Figuren (schwarzes Aluminium)', es:'Figuras de acróbatas (aluminio negro)'},
'Grande lampe bois flotté + abat-jour': {en:'Large driftwood lamp + shade', nl:'Grote lamp van drijfhout + kap', de:'Große Treibholzlampe + Schirm', es:'Lámpara grande de madera flotante + pantalla'},
'Lampe boule en verre + abat-jour': {en:'Glass globe lamp + shade', nl:'Bollamp van glas + kap', de:'Glaskugellampe + Schirm', es:'Lámpara de bola de cristal + pantalla'},
'Lampe Dany ovale verre': {en:'Dany oval glass lamp', nl:'Ovale glazen lamp Dany', de:'Ovale Glaslampe Dany', es:'Lámpara ovalada de cristal Dany'},
'Lampe Mia terre cuite beige': {en:'Mia lamp, beige terracotta', nl:'Lamp Mia, beige terracotta', de:'Lampe Mia, Terrakotta beige', es:'Lámpara Mia de terracota beige'},
'Lampe or métal / verre gris': {en:'Gold metal / grey glass lamp', nl:'Lamp van goudkleurig metaal / grijs glas', de:'Lampe aus Goldmetall / grauem Glas', es:'Lámpara de metal dorado / cristal gris'},
'Lampe Terracotta blanc': {en:'Terracotta lamp, white', nl:'Lamp Terracotta, wit', de:'Lampe Terracotta, weiß', es:'Lámpara Terracotta blanca'},
'Lampe vague céramique blanc': {en:'White ceramic wave lamp', nl:'Golflamp van witte keramiek', de:'Wellenlampe aus weißer Keramik', es:'Lámpara ondulada de cerámica blanca'},
'Peluche âne + écharpe (grand)': {en:'Donkey soft toy + scarf (large)', nl:'Knuffel ezel + sjaal (groot)', de:'Plüschesel + Schal (groß)', es:'Peluche de burro + bufanda (grande)'},
'Peluche âne + écharpe (petit)': {en:'Donkey soft toy + scarf (small)', nl:'Knuffel ezel + sjaal (klein)', de:'Plüschesel + Schal (klein)', es:'Peluche de burro + bufanda (pequeño)'},
'Personnage appuyé sur un cadre': {en:'Figure leaning on a frame', nl:'Beeldje leunend op een lijst', de:'Figur an einen Rahmen gelehnt', es:'Figura apoyada en un marco'},
'Personnages sur socle (×2, brun)': {en:'Figures on a base (×2, brown)', nl:'Beeldjes op sokkel (×2, bruin)', de:'Figuren auf Sockel (×2, braun)', es:'Figuras sobre peana (×2, marrón)'},
'Photophore rond or sur pied (grand)': {en:'Round gold lantern on a stand (large)', nl:'Ronde gouden windlicht op voet (groot)', de:'Rundes goldenes Windlicht auf Fuß (groß)', es:'Portavelas redondo dorado con pie (grande)'},
'Photophore rond or sur pied (petit)': {en:'Round gold lantern on a stand (small)', nl:'Ronde gouden windlicht op voet (klein)', de:'Rundes goldenes Windlicht auf Fuß (klein)', es:'Portavelas redondo dorado con pie (pequeño)'},
'Photophore verre/acier or (Kyev)': {en:'Glass / gold steel lantern (Kyev)', nl:'Windlicht glas / goudkleurig staal (Kyev)', de:'Windlicht Glas / Goldstahl (Kyev)', es:'Portavelas de cristal / acero dorado (Kyev)'},
'Plateau feuille aluminium noir': {en:'Black aluminium leaf tray', nl:'Dienblad blad, zwart aluminium', de:'Blatt-Tablett, schwarzes Aluminium', es:'Bandeja hoja de aluminio negro'},
'Plateau feuille aluminium or (small)': {en:'Gold aluminium leaf tray (small)', nl:'Dienblad blad, goudkleurig aluminium (klein)', de:'Blatt-Tablett, goldenes Aluminium (klein)', es:'Bandeja hoja de aluminio dorado (pequeña)'},
'Pouf pied-de-poule': {en:'Houndstooth pouffe', nl:'Poef pied-de-poule', de:'Pouf mit Hahnentrittmuster', es:'Puf de pata de gallo'},
'Statue « Justice » (femme de loi)': {en:'‘Justice’ statue (Lady Justice)', nl:'Beeld ‘Justitia’ (vrouwe Justitia)', de:'Statue ‚Justitia‘', es:'Estatua “Justicia” (dama de la justicia)'},
'Tableau « Josh » (déco murale bois)': {en:'‘Josh’ picture (wooden wall decor)', nl:'Schilderij ‘Josh’ (houten wanddecoratie)', de:'Bild ‚Josh‘ (Wanddeko aus Holz)', es:'Cuadro “Josh” (decoración mural de madera)'},
'Tableau bouledogue (journal)': {en:'Bulldog picture (newspaper)', nl:'Schilderij buldog (krantenpapier)', de:'Bild Bulldogge (Zeitungspapier)', es:'Cuadro de bulldog (papel de periódico)'},
'Tête « David » (cachepot argile rouille)': {en:'‘David’ head (rust clay plant pot)', nl:'Hoofd ‘David’ (bloempot, roestkleurige klei)', de:'Kopf ‚David‘ (Übertopf, Ton in Rostfarbe)', es:'Cabeza “David” (macetero de arcilla óxido)'},
'Vase « hirondelles » argile blanc (grand)': {en:'‘Swallows’ vase, white clay (large)', nl:'Vaas ‘zwaluwen’, witte klei (groot)', de:'Vase ‚Schwalben‘, weißer Ton (groß)', es:'Jarrón “golondrinas” de arcilla blanca (grande)'},
'Vase « hirondelles » argile blanc (petit)': {en:'‘Swallows’ vase, white clay (small)', nl:'Vaas ‘zwaluwen’, witte klei (klein)', de:'Vase ‚Schwalben‘, weißer Ton (klein)', es:'Jarrón “golondrinas” de arcilla blanca (pequeño)'},
'Vase ligné verre caramel (moyen)': {en:'Ribbed caramel glass vase (medium)', nl:'Geribde vaas, karamelkleurig glas (middel)', de:'Gerillte Vase, karamellfarbenes Glas (mittel)', es:'Jarrón estriado de cristal caramelo (mediano)'},
'Vase ligné verre caramel (petit)': {en:'Ribbed caramel glass vase (small)', nl:'Geribde vaas, karamelkleurig glas (klein)', de:'Gerillte Vase, karamellfarbenes Glas (klein)', es:'Jarrón estriado de cristal caramelo (pequeño)'},
'Visage papillons blanc (socle)': {en:'White butterfly face (on a base)', nl:'Wit gezicht met vlinders (op sokkel)', de:'Weißes Gesicht mit Schmetterlingen (auf Sockel)', es:'Rostro con mariposas blanco (sobre peana)'},
'Visage papillons or (socle)': {en:'Gold butterfly face (on a base)', nl:'Gouden gezicht met vlinders (op sokkel)', de:'Goldenes Gesicht mit Schmetterlingen (auf Sockel)', es:'Rostro con mariposas dorado (sobre peana)'},

/* ---------- Où trouver l'objet ---------- */
'2e étagère, au centre': {en:'2nd shelf, in the middle', nl:'2e plank, in het midden', de:'2. Regalboden, in der Mitte', es:'2.º estante, en el centro'},
'3e étagère, à gauche': {en:'3rd shelf, on the left', nl:'3e plank, links', de:'3. Regalboden, links', es:'3.er estante, a la izquierda'},
'À droite du canapé': {en:'To the right of the sofa', nl:'Rechts van de bank', de:'Rechts neben dem Sofa', es:'A la derecha del sofá'},
'Bibliothèque, case noire en haut à gauche': {en:'Bookcase, black compartment at the top left', nl:'Boekenkast, zwart vak linksboven', de:'Bücherregal, schwarzes Fach oben links', es:'Librería, casilla negra arriba a la izquierda'},
'Buffet noir contre le mur en pierre': {en:'Black sideboard against the stone wall', nl:'Zwart dressoir tegen de stenen muur', de:'Schwarzes Sideboard an der Steinwand', es:'Aparador negro contra la pared de piedra'},
'Bureau sous la TV, à gauche': {en:'Desk under the TV, on the left', nl:'Bureau onder de tv, links', de:'Schreibtisch unter dem Fernseher, links', es:'Escritorio bajo la televisión, a la izquierda'},
"Cage d'escalier, mur de gauche en sortant de la chambre 2": {en:'Stairwell, left-hand wall as you leave bedroom 2', nl:'Trappenhuis, linkermuur als u slaapkamer 2 verlaat', de:'Treppenhaus, linke Wand, wenn Sie Schlafzimmer 2 verlassen', es:'Escalera, pared de la izquierda al salir del dormitorio 2'},
'Coin salon, à droite du canapé': {en:'Seating area, to the right of the sofa', nl:'Zithoek, rechts van de bank', de:'Sitzecke, rechts neben dem Sofa', es:'Rincón de estar, a la derecha del sofá'},
'Coin salon, à gauche des tables basses': {en:'Seating area, to the left of the coffee tables', nl:'Zithoek, links van de salontafels', de:'Sitzecke, links von den Couchtischen', es:'Rincón de estar, a la izquierda de las mesas bajas'},
'Coin salon, sur le tapis': {en:'Seating area, on the rug', nl:'Zithoek, op het tapijt', de:'Sitzecke, auf dem Teppich', es:'Rincón de estar, sobre la alfombra'},
'Console noire derrière le canapé': {en:'Black console table behind the sofa', nl:'Zwarte sidetable achter de bank', de:'Schwarze Konsole hinter dem Sofa', es:'Consola negra detrás del sofá'},
'Contre le mur, à gauche du bureau': {en:'Against the wall, to the left of the desk', nl:'Tegen de muur, links van het bureau', de:'An der Wand, links vom Schreibtisch', es:'Contra la pared, a la izquierda del escritorio'},
'Étagère au-dessus du lit, en haut à droite': {en:'Shelf above the bed, top right', nl:'Plank boven het bed, rechtsboven', de:'Regal über dem Bett, oben rechts', es:'Estante sobre la cama, arriba a la derecha'},
'Étagère du haut, à droite': {en:'Top shelf, on the right', nl:'Bovenste plank, rechts', de:'Oberster Regalboden, rechts', es:'Estante de arriba, a la derecha'},
'Étagère du haut, à gauche': {en:'Top shelf, on the left', nl:'Bovenste plank, links', de:'Oberster Regalboden, links', es:'Estante de arriba, a la izquierda'},
'Étagère du haut, à gauche (2 pièces)': {en:'Top shelf, on the left (2 pieces)', nl:'Bovenste plank, links (2 stuks)', de:'Oberster Regalboden, links (2 Stück)', es:'Estante de arriba, a la izquierda (2 piezas)'},
'Étagère du milieu': {en:'Middle shelf', nl:'Middelste plank', de:'Mittlerer Regalboden', es:'Estante del medio'},
'Étagère en métal, tablette du haut': {en:'Metal shelving unit, top shelf', nl:'Metalen rek, bovenste plank', de:'Metallregal, oberster Boden', es:'Estantería de metal, balda de arriba'},
'Meuble TV blanc, à gauche': {en:'White TV unit, on the left', nl:'Wit tv-meubel, links', de:'Weißes TV-Möbel, links', es:'Mueble de TV blanco, a la izquierda'},
'Meuble TV, à droite': {en:'TV unit, on the right', nl:'Tv-meubel, rechts', de:'TV-Möbel, rechts', es:'Mueble de TV, a la derecha'},
'Meuble TV, à gauche': {en:'TV unit, on the left', nl:'Tv-meubel, links', de:'TV-Möbel, links', es:'Mueble de TV, a la izquierda'},
'Meuble TV, à gauche (à côté du grand)': {en:'TV unit, on the left (next to the large one)', nl:'Tv-meubel, links (naast de grote)', de:'TV-Möbel, links (neben dem großen)', es:'Mueble de TV, a la izquierda (junto al grande)'},
'Meuble TV, au centre': {en:'TV unit, in the middle', nl:'Tv-meubel, in het midden', de:'TV-Möbel, in der Mitte', es:'Mueble de TV, en el centro'},
'Meuble TV, au milieu': {en:'TV unit, in the middle', nl:'Tv-meubel, in het midden', de:'TV-Möbel, in der Mitte', es:'Mueble de TV, en el centro'},
'Mur à gauche du lit, à côté de la fenêtre': {en:'Wall to the left of the bed, next to the window', nl:'Muur links van het bed, naast het raam', de:'Wand links vom Bett, neben dem Fenster', es:'Pared a la izquierda de la cama, junto a la ventana'},
'Niche murale, 2e tablette': {en:'Wall niche, 2nd shelf', nl:'Muurnis, 2e plank', de:'Wandnische, 2. Boden', es:'Hornacina, 2.ª balda'},
'Niche murale, 3e tablette': {en:'Wall niche, 3rd shelf', nl:'Muurnis, 3e plank', de:'Wandnische, 3. Boden', es:'Hornacina, 3.ª balda'},
'Niche murale, 4e tablette': {en:'Wall niche, 4th shelf', nl:'Muurnis, 4e plank', de:'Wandnische, 4. Boden', es:'Hornacina, 4.ª balda'},
'Niche murale, tablette du haut': {en:'Wall niche, top shelf', nl:'Muurnis, bovenste plank', de:'Wandnische, oberster Boden', es:'Hornacina, balda de arriba'},
'Par terre, au pied de la fenêtre': {en:'On the floor, below the window', nl:'Op de grond, onder het raam', de:'Auf dem Boden, unter dem Fenster', es:'En el suelo, bajo la ventana'},
'Par terre, près de la porte': {en:'On the floor, near the door', nl:'Op de grond, bij de deur', de:'Auf dem Boden, neben der Tür', es:'En el suelo, junto a la puerta'},
'Salle de bain, au-dessus du meuble suspendu': {en:'Bathroom, above the wall-hung cabinet', nl:'Badkamer, boven het hangmeubel', de:'Badezimmer, über dem Hängeschrank', es:'Baño, encima del mueble suspendido'},
'Sur le lit': {en:'On the bed', nl:'Op het bed', de:'Auf dem Bett', es:'Sobre la cama'},
'Sur le rebord de la fenêtre': {en:'On the windowsill', nl:'Op de vensterbank', de:'Auf der Fensterbank', es:'En el alféizar de la ventana'},
'Sur le tapis, à côté des tables basses': {en:'On the rug, next to the coffee tables', nl:'Op het tapijt, naast de salontafels', de:'Auf dem Teppich, neben den Couchtischen', es:'Sobre la alfombra, junto a las mesas bajas'},
'Table à manger, au centre': {en:'Dining table, in the middle', nl:'Eettafel, in het midden', de:'Esstisch, in der Mitte', es:'Mesa de comedor, en el centro'},
'Table à manger, devant les vases': {en:'Dining table, in front of the vases', nl:'Eettafel, voor de vazen', de:'Esstisch, vor den Vasen', es:'Mesa de comedor, delante de los jarrones'},
'Table basse ronde au pied du lit': {en:'Round coffee table at the foot of the bed', nl:'Ronde salontafel aan het voeteneinde van het bed', de:'Runder Couchtisch am Fußende des Bettes', es:'Mesa baja redonda a los pies de la cama'},
"Table d'appoint entre le canapé et le fauteuil": {en:'Side table between the sofa and the armchair', nl:'Bijzettafel tussen de bank en de fauteuil', de:'Beistelltisch zwischen Sofa und Sessel', es:'Mesita auxiliar entre el sofá y el sillón'},
'Table de nuit à gauche du lit': {en:'Bedside table to the left of the bed', nl:'Nachtkastje links van het bed', de:'Nachttisch links vom Bett', es:'Mesita de noche a la izquierda de la cama'},
'Tablette du bas, au-dessus du kicker': {en:'Bottom shelf, above the table football', nl:'Onderste plank, boven het tafelvoetbalspel', de:'Unterster Boden, über dem Tischkicker', es:'Balda de abajo, encima del futbolín'},
'Tablette en bois à droite du miroir rond': {en:'Wooden shelf to the right of the round mirror', nl:'Houten plankje rechts van de ronde spiegel', de:'Holzbord rechts vom runden Spiegel', es:'Balda de madera a la derecha del espejo redondo'},
'Tablette en bois sous le miroir rond, à gauche': {en:'Wooden shelf under the round mirror, on the left', nl:'Houten plankje onder de ronde spiegel, links', de:'Holzbord unter dem runden Spiegel, links', es:'Balda de madera bajo el espejo redondo, a la izquierda'}
};
const CH = {en:'Bedroom', nl:'Slaapkamer', de:'Schlafzimmer', es:'Dormitorio'};
RP.invT = T;
/* Texte de l'inventaire (français) → langue du voyageur. « Chambre 3 » → « Bedroom 3 ». Sinon : le français. */
RP.inv = function(txt, lang){
  const s = String(txt == null ? '' : txt).trim();
  if (!s || !lang || lang === 'fr') return s;
  if (T[s] && T[s][lang]) return T[s][lang];
  const m = /^Chambre (\d+)$/i.exec(s);
  if (m && CH[lang]) return CH[lang] + ' ' + m[1];
  return s;
};
})();
