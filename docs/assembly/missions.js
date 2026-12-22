/* Missions of the workshop page (atelier.html) and of the promo video (tools/promo_video).
   The robot is already assembled: each mission explores one feature.
   meta:  fx = simulator shown on the board;  cam = parts the camera frames (empty: whole robot);  level 1-3;  adult
   T.<lang>: texts, same order as meta;  code = key in CODE.   ui: page texts.   Languages shown = keys of ui. */
(() => {
const raw = String.raw;

const meta = [
  {fx: 'tour', level: 1},
  {fx: 'i2c', level: 1, adult: true},
  {fx: 'pix', level: 1},
  {fx: 'bump', level: 1},
  {fx: 'buzz', level: 2},
  {fx: 'eyes', level: 2},
  {fx: 'dist', level: 2},
  {fx: 'light', level: 2},
  {fx: 'tilt', level: 2},
  {fx: 'servo', level: 2},
  {fx: 'motor', level: 3, adult: true},
  {fx: 'auto', level: 3, adult: true},
];

/* ---------- programs (MicroPython for the micro:bit V2), built from shared blocks ---------- */
const HEAD = raw`i2c.init(sda=pin1, scl=pin2)

def reste_allume():                  # la puce de charge garde le 5 V
    try:
        i2c.write(0x71, b'\x04')
        i2c.write(0x75, b'\x00', repeat=True)
        r = i2c.read(0x75, 1)[0]
        i2c.write(0x75, bytes([0, r | 2]))
        i2c.write(0x71, b'\x00')
    except OSError:
        pass                         # pas de batterie : on continue

reste_allume()
`;

const EXPANDER = raw`# Puce U7 (adresse 0x20) : boutons, pare-chocs, buzzer, moteurs
i2c.write(0x20, b'\x02\x00\x00')     # tout à 0 AVANT d'activer
i2c.write(0x20, b'\x06\x5f\xff')     # sorties : buzzer et moteurs
`;

const PWM = hz => raw`# Puce U6 (adresse 0x40) : 16 sorties réglables
i2c.write(0x40, b'\x00\x10')         # pause
i2c.write(0x40, b'\xfe${hz === 50 ? raw`\x79` : raw`\x1e`}')         # ${hz} fois par seconde
i2c.write(0x40, b'\x00\x20')         # marche
sleep(1)

def canal(n, v):                     # v : 0 à 4095
    if v == 0:
        v = 4096                     # 4096 = toujours éteint
    i2c.write(0x40, bytes([6 + 4 * n, 0, 0, v & 255, v >> 8]))
`;

const WHEELS = raw`CANAUX = {'FL': (3, 2), 'FR': (1, 0), 'RR': (6, 7), 'RL': (4, 5)}
INVERSE = []                         # une roue à l'envers ? ex. ['FL']

def roue(nom, vitesse):              # -100 à 100
    if nom in INVERSE:
        vitesse = -vitesse
    ia, ib = CANAUX[nom]
    force = abs(vitesse) * 4095 // 100
    canal(ia, force if vitesse > 0 else 0)
    canal(ib, force if vitesse < 0 else 0)

def rouler(gauche, droite):
    roue('FL', gauche)
    roue('RL', gauche)
    roue('FR', droite)
    roue('RR', droite)

rouler(0, 0)
i2c.write(0x20, b'\x02\x80\x00')     # moteurs sous tension
`;

const BUMPED = raw`def choc():                          # un pare-chocs est touché ?
    i2c.write(0x20, b'\x00', repeat=True)
    a, b = i2c.read(0x20, 2)
    return (a & 0x0a) != 0x0a or (b & 0xc0) != 0xc0
`;

const DISTANCE = raw`def distance():                      # en cm, 200 = rien devant
    i2c.write(0x29, b'\x00\x01')     # lance une mesure
    sleep(50)
    i2c.write(0x29, b'\x1e', repeat=True)
    a, b = i2c.read(0x29, 2)
    cm = (a * 256 + b) // 10
    return cm if 2 < cm < 200 else 200
`;

const CODE = {
i2c: raw`from microbit import *

${HEAD}
PUCES = [0x20, 0x40, 0x48, 0x71]     # U7, U6, U5, U10

while True:
    trouvees = i2c.scan()
    manque = [p for p in PUCES if p not in trouvees]
    if manque:
        for p in manque:
            display.scroll(hex(p)[2:])           # 20, 40, 48 ou 71
    else:
        display.show(Image.HEART)
    sleep(500)
`,
pix: raw`from microbit import *
import neopixel

${HEAD}
MAX = 40                             # luminosité : ne dépasse pas 60 !
np = neopixel.NeoPixel(pin0, 40)     # 4 roues x 10 lumières

# 1) une couleur par roue
COULEURS = [(MAX, 0, 0),             # avant gauche : rouge
            (0, MAX, 0),             # avant droite : vert
            (0, 0, MAX),             # arrière droite : bleu
            (MAX, MAX, 0)]           # arrière gauche : jaune
for roue in range(4):
    for i in range(10):
        np[roue * 10 + i] = COULEURS[roue]
    np.show()
    sleep(700)
sleep(2000)

# 2) arc-en-ciel
def arc(p):
    p = p % 255
    if p < 85:
        return (MAX * (85 - p) // 85, MAX * p // 85, 0)
    if p < 170:
        p = p - 85
        return (0, MAX * (85 - p) // 85, MAX * p // 85)
    p = p - 170
    return (MAX * p // 85, 0, MAX * (85 - p) // 85)

decalage = 0
while True:
    for i in range(40):
        np[i] = arc(i * 6 + decalage)
    np.show()
    decalage = decalage + 5
    sleep(30)
`,
bump: raw`from microbit import *

${HEAD}
def appuyes():                       # la puce U7 lit tous les boutons
    i2c.write(0x20, b'\x00', repeat=True)
    a, b = i2c.read(0x20, 2)         # 0 = appuyé, 1 = relâché
    return {'FL': not b & 0x40, 'FR': not b & 0x80,
            'RL': not a & 0x02, 'RR': not a & 0x08,
            'USER1': not a & 0x10, 'USER2': not b & 0x10}

# un point par coin sur l'écran (regarde le robot de face)
COINS = {'FL': (4, 4), 'FR': (0, 4), 'RL': (4, 0), 'RR': (0, 0),
         'USER1': (1, 2), 'USER2': (3, 2)}

while True:
    b = appuyes()
    for nom in COINS:
        x, y = COINS[nom]
        display.set_pixel(x, y, 9 if b[nom] else 0)
    sleep(20)
`,
buzz: raw`from microbit import *

${HEAD}
${EXPANDER}
MESSAGE = 'NEO'
MORSE = {'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
         'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
         'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
         'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
         'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
         'Y': '-.--', 'Z': '--..'}
POINT = 120                          # durée d'un point, en ms

def bip(duree):
    i2c.write(0x20, b'\x02\x20')     # buzzer allumé
    sleep(duree)
    i2c.write(0x20, b'\x02\x00')     # buzzer éteint
    sleep(POINT)

while True:
    display.show(Image.ASLEEP)
    if button_a.was_pressed():
        for lettre in MESSAGE:
            display.show(lettre)
            for signe in MORSE[lettre]:
                bip(POINT if signe == '.' else 3 * POINT)
            sleep(2 * POINT)
    sleep(50)
`,
eyes: raw`from microbit import *
import math
import random

${HEAD}
i2c.init(freq=400000, sda=pin1, scl=pin2)        # plus vite pour les écrans

DEMARRAGE = (b'\xae\xd5\x80\xa8\x3f\xd3\x00\x40\x8d\x14\x20\x01'
             b'\xa1\xc8\xda\x12\x81\xcf\xd9\xf1\xdb\x40\xa4\xa6\xaf')

def choisir(oeil):                   # 0 = gauche, 1 = droit
    i2c.write(0x71, bytes([1 << oeil]))          # aiguillage U10

def rond(d, rayon, cy):              # une colonne d'un disque
    if abs(d) >= rayon:
        return 0
    h = int(math.sqrt(rayon * rayon - d * d))
    return ((1 << (2 * h)) - 1) << (cy - h)

def dessine(dx, dy):                 # dx, dy : où regarde l'oeil
    for oeil in (0, 1):
        choisir(oeil)
        i2c.write(0x3c, b'\x00\x21\x00\x7f\x22\x00\x07')
        for x in range(0, 128, 4):
            bloc = b'\x40'
            for c in range(x, x + 4):
                blanc = rond(c - 64, 30, 32)
                noir = rond(c - 64 - dx, 12, 32 + dy)
                bloc += (blanc & ~noir).to_bytes(8, 'little')
            i2c.write(0x3c, bloc)

for oeil in (0, 1):
    choisir(oeil)
    i2c.write(0x3c, b'\x00' + DEMARRAGE)

while True:
    dessine(random.randint(-14, 14), random.randint(-10, 10))
    sleep(random.randint(400, 1500))
`,
dist: raw`from microbit import *

${HEAD}
${DISTANCE}
while True:
    cm = distance()
    barres = max(0, 5 - cm // 10)    # plus c'est près, plus ça monte
    for y in range(5):
        for x in range(5):
            display.set_pixel(x, y, 9 if 4 - y < barres else 0)
    if button_a.was_pressed():       # A : affiche les cm
        display.scroll(cm)
`,
light: raw`from microbit import *

${HEAD}
def mesure(voie):                    # puce U5 : tension en volts (0 à 2,5)
    cmd = 0x8c | (voie >> 1) << 4 | (voie & 1) << 6
    i2c.write(0x48, bytes([cmd]))
    sleep(2)                         # la référence 2,5 V se stabilise
    i2c.write(0x48, bytes([cmd]), repeat=True)
    return i2c.read(0x48, 1)[0] * 2.5 / 255

while True:
    lumiere = mesure(5)              # capteur de lumière
    if lumiere < 0.5:                # seuil : à toi de le régler
        display.show(Image.ASLEEP)   # il fait nuit
    else:
        display.show(Image.HAPPY)    # il fait jour
    if button_a.was_pressed():       # A : tension de la batterie
        display.scroll(round(mesure(6) * 2, 1))
    sleep(200)
`,
tilt: raw`from microbit import *

${HEAD}
def case(mg):                        # -1000..1000 devient 0..4
    return max(0, min(4, 2 + round(mg / 250)))

while True:
    if accelerometer.is_gesture('face down'):
        display.show(Image.SURPRISED)            # au secours, je suis retourné !
    else:
        x = accelerometer.get_x()    # en millièmes de g
        y = accelerometer.get_y()
        display.clear()
        display.set_pixel(case(x), case(y), 9)   # le point roule vers le bas
    sleep(50)
`,
servo: raw`from microbit import *

${HEAD}
${PWM(50)}
def bras(n, angle):                  # n : 14 ou 15, angle : 0 à 180
    us = 600 + angle * 10            # durée du signal, en microsecondes
    canal(n, us * 4096 // 20000)

while True:
    if button_a.is_pressed():        # A : salut !
        for k in range(3):
            bras(14, 150)
            bras(15, 30)
            sleep(300)
            bras(14, 90)
            bras(15, 90)
            sleep(300)
    else:
        bras(14, 90)                 # au repos
        bras(15, 90)
    sleep(50)
`,
motor: raw`from microbit import *

${HEAD}
VITESSE = 40                         # en %

${EXPANDER}
${PWM(200)}
${WHEELS}
${BUMPED}
display.show(Image.HAPPY)
while True:
    if button_a.was_pressed():       # A : teste les roues une par une
        for nom in ['FL', 'FR', 'RR', 'RL']:
            display.scroll(nom)
            roue(nom, VITESSE)
            sleep(1000)
            roue(nom, 0)
    if button_b.was_pressed():       # B : avance jusqu'au premier choc
        rouler(VITESSE, VITESSE)
        while not choc():
            sleep(10)
        rouler(0, 0)
        display.show(Image.SURPRISED)
    sleep(20)
`,
auto: raw`from microbit import *
import neopixel
import random

${HEAD}
VITESSE = 40                         # en %
STOP = 25                            # demi-tour à 25 cm

${EXPANDER}
${PWM(200)}
${WHEELS}
${BUMPED}
${DISTANCE}
np = neopixel.NeoPixel(pin0, 40)

def lumieres(r, v, b):
    np.fill((r, v, b))
    np.show()

marche = False
lumieres(0, 0, 20)
while True:
    if button_a.was_pressed():       # A : départ ou arrêt
        marche = not marche
    if not marche:
        rouler(0, 0)
        lumieres(0, 0, 20)           # bleu : en attente
        sleep(50)
    elif distance() < STOP or choc():
        lumieres(40, 0, 0)           # rouge : obstacle !
        rouler(-VITESSE, -VITESSE)
        sleep(500)
        sens = random.choice([1, -1])
        rouler(VITESSE * sens, -VITESSE * sens)
        sleep(random.randint(300, 700))
    else:
        lumieres(0, 40, 0)           # vert : la voie est libre
        rouler(VITESSE, VITESSE)
`,
};

const SEND = 'Envoie le programme à la micro:bit (les 4 gestes sont en bas de la page).';

const fr = [
  {t: 'Fais connaissance', s: 'Le tour du robot', kw: 'Le tour du robot',
    say: 'Salut, je suis NEO ! Mon cerveau, c’est ta micro:bit. Touche les numéros sur mon dessin et découvre tous mes pouvoirs.',
    how: ['Touche chaque numéro sur la carte et lis ce que fait cette partie.', 'Retrouve la même pièce sur ton vrai robot.',
      'Retourne-le doucement : cherche les 20 lumières cachées dessous.'],
    care: ['Pose toujours le robot sur une table bien dégagée, sans vis ni outil en métal dessous.'],
    todo: ['Cherche les 5 vis de la micro:bit : elles font passer tout le courant et tous les signaux !'],
    fact: 'La micro:bit n’utilise que 3 broches pour me piloter : P0 pour les lumières, P1 et P2 pour tout le reste.'},
  {t: 'Réveille NEO', s: 'Ton premier programme', kw: 'Réveille-le', code: 'i2c',
    say: 'Mes puces ont chacune une adresse, comme des maisons dans une rue. Ton premier programme fait l’appel : qui est là ?',
    how: [SEND, 'Mets la batterie, + sur +, puis appuie brièvement sur POWER.',
      'Un cœur s’affiche ? Toutes mes puces répondent. Un nombre ? C’est l’adresse de celle qui manque.',
      'Pour m’éteindre : deux appuis rapides sur POWER.'],
    care: ['La première mise en marche se fait avec un adulte. Si ça chauffe ou sent le brûlé, retire la batterie.',
      'Une seule alimentation à la fois : l’USB ou la batterie, jamais les deux.'],
    todo: ['Affiche combien de puces ont répondu avec len(trouvees).', 'Remplace le cœur par une autre image.'],
    fact: 'Sans la fonction reste_allume(), je m’endormirais tout seul après une demi-minute : ma puce de charge croit qu’elle ne sert à rien.'},
  {t: 'Allume 40 lumières', s: 'NeoPixels', kw: '40 lumières', code: 'pix',
    say: 'Dix lumières par roue, cinq dessus et cinq dessous. Et un seul fil pour les commander toutes !',
    how: ['Essaie les couleurs sur le dessin.', SEND,
      'Vérifie : avant gauche rouge, avant droite vert, arrière droite bleu, arrière gauche jaune.', 'Puis admire l’arc-en-ciel.'],
    care: ['Garde MAX à 60 ou moins : 40 LED en blanc à fond demanderaient environ 2,4 A.'],
    todo: ['Invente les couleurs de ton équipe.', 'Fais tourner une seule lumière autour d’une roue, comme un radar.'],
    fact: 'Chaque lumière garde sa couleur et passe la suite du message à sa voisine, comme un jeu de téléphone.'},
  {t: 'Le sens du toucher', s: 'Boutons et pare-chocs', kw: 'Il sent les chocs', code: 'bump',
    say: 'J’ai un interrupteur à chaque coin. Si je touche un mur, je le sens !',
    how: ['Touche les pare-chocs sur le dessin et regarde l’écran de la micro:bit.', SEND,
      'Regarde le robot de face et appuie sur chaque coin : un point s’allume au même endroit.', 'Essaie aussi les boutons USER1 et USER2.'],
    care: ['Un point reste allumé ? Le levier du pare-chocs est peut-être coincé.'],
    todo: ['Compte les chocs et affiche le score.', 'Invente un jeu de rapidité : un coin au hasard à toucher le plus vite possible.'],
    fact: 'Un bouton appuyé se lit 0, et relâché 1. C’est à l’envers de ce qu’on croit, mais c’est très courant en électronique.'},
  {t: 'Parle en morse', s: 'Le buzzer', kw: 'Il parle en morse', code: 'buzz',
    say: 'Je ne sais faire qu’un seul son : bip. Mais avec des bips courts et longs, on peut tout dire !',
    how: ['Écris un mot sous le dessin et écoute-le.', SEND, 'Appuie sur le bouton A de la micro:bit : NEO épelle son nom.',
      'Change MESSAGE (en majuscules, sans accents ni espaces).'],
    care: ['Un bip trop long fatigue tout le monde : pense à tes voisins.'],
    todo: ['Envoie un mot secret à une autre équipe, qui doit le décoder.', 'Fais clignoter les lumières en même temps que les bips.'],
    fact: 'En morse, un trait dure trois fois plus longtemps qu’un point. SOS, c’est ··· −−− ···'},
  {t: 'Donne-lui un regard', s: 'Les yeux OLED', kw: 'Des yeux animés', code: 'eyes',
    say: 'Mes deux yeux sont de petits écrans de 128 × 64 points. Ils ont la même adresse… alors un aiguillage choisit à qui je parle.',
    how: ['Fais bouger mon regard sur le dessin.', SEND, 'Mes yeux regardent au hasard, toutes les secondes environ.',
      'Change le rayon de la pupille (12) ou de l’œil (30).'],
    care: ['Les écrans sont en verre : ne les attrape jamais pour porter le robot.'],
    todo: ['Fais-moi cligner des yeux.', 'Donne-moi un air fâché en coupant le haut du disque.'],
    fact: 'Chaque écran a 8 192 points. Le programme les calcule colonne par colonne, avec le théorème de Pythagore !'},
  {t: 'Mesure la distance', s: 'Capteur laser', kw: 'Il mesure la distance', code: 'dist',
    say: 'Entre mes yeux, un petit laser invisible mesure le temps que met la lumière pour revenir. C’est comme ça que je vois les murs.',
    how: ['Approche la main sur le dessin.', SEND, 'Avance ta main : plus elle est près, plus les barres montent.', 'Appuie sur A pour lire la distance en centimètres.'],
    care: ['Enlève le petit film de protection du capteur, sinon il ne voit rien.'],
    todo: ['Compare avec une règle à 10, 20 et 50 cm : de combien je me trompe ?', 'Fais un radar de recul qui bipe de plus en plus vite.'],
    fact: 'La lumière parcourt 30 cm en un milliardième de seconde. Le capteur doit être très, très rapide.'},
  {t: 'Jour, nuit, batterie', s: 'Lumière et tension', kw: 'Jour ou nuit ?', code: 'light',
    say: 'Je sais s’il fait jour, et je sais si j’ai faim. Une seule puce mesure les deux !',
    how: ['Change la lumière sur le dessin.', SEND, 'Couvre le capteur avec ta main : je m’endors.', 'Appuie sur A pour lire la tension de la batterie.'],
    care: ['En dessous de 3,3 V environ, arrête-toi et recharge la batterie avec la prise USB-C du robot.'],
    todo: ['Règle le seuil 0.5 pour la lumière de ta salle.', 'Allume les NeoPixels seulement quand il fait nuit.'],
    fact: 'Une batterie 18650 pleine affiche 4,2 V. Sa tension descend doucement pendant que je roule.'},
  {t: 'Garde l’équilibre', s: 'L’accéléromètre de la micro:bit', kw: 'Il sent la pente', code: 'tilt',
    say: 'Pas besoin de pièce en plus : ta micro:bit sent déjà la gravité ! Penche-moi, et un point roule sur l’écran comme une bille.',
    how: ['Penche le robot avec les curseurs du dessin.', SEND, 'Pose le robot à plat : le point doit être au milieu.', 'Penche-le dans les quatre directions, puis retourne-le doucement.'],
    care: ['Tiens le robot à deux mains, par la carte et pas par les roues.'],
    todo: ['Le point part du mauvais côté ? Change le signe de x ou de y.', 'Déclenche une alarme si on soulève le robot.'],
    fact: 'C’est le même genre de capteur qui fait tourner l’écran d’un téléphone.'},
  {t: 'Bouge les bras', s: 'Deux servomoteurs', kw: 'Il bouge les bras', code: 'servo',
    say: 'Un servomoteur ne tourne pas sans arrêt : il va à l’angle que tu lui demandes et il y reste. Parfait pour faire coucou !',
    how: ['Règle l’angle des bras sur le dessin.', SEND, 'Appuie sur A : NEO salue trois fois.', 'Change les angles 150 et 30 pour inventer ton geste.'],
    care: ['Ne force jamais un bras à la main : les petits engrenages en plastique cassent.'],
    todo: ['Fais monter les bras lentement, degré par degré.', 'Invente une danse de 10 secondes.'],
    fact: 'L’angle est codé par la durée d’une impulsion, répétée 50 fois par seconde.'},
  {t: 'Prends la route', s: 'Quatre moteurs', kw: 'Quatre roues motrices', code: 'motor',
    say: 'Pose-moi sur une boîte, roues en l’air. On teste mes moteurs un par un, et après… en route !',
    how: ['Essaie les flèches du dessin : regarde quelles roues reculent pour tourner.', SEND,
      'Roues en l’air, appuie sur A : chaque roue tourne une seconde vers l’avant, dans l’ordre FL, FR, RR, RL.',
      'Une roue à l’envers ? Ajoute son nom dans INVERSE.', 'Par terre, appuie sur B : j’avance jusqu’au premier choc.'],
    care: ['La première fois, fais-le avec un adulte, au sol et loin d’un escalier.', 'Éloigne les cheveux, les manches et les doigts des roues.'],
    todo: ['Fais-moi dessiner un carré.', 'Trouve la vitesse la plus lente à laquelle je roule encore.'],
    fact: 'Pour tourner sur place, les roues de gauche reculent pendant que celles de droite avancent. Comme un char !'},
  {t: 'NEO explorateur', s: 'La mission finale', kw: 'Il explore tout seul', code: 'auto',
    say: 'On réunit tout : lumières, distance, pare-chocs et moteurs. Cette fois, je me débrouille tout seul !',
    how: ['Regarde la démo sur le dessin.', SEND, 'Pose-moi par terre et appuie sur A : vert, j’avance ; rouge, j’évite.', 'Appuie encore sur A pour m’arrêter.'],
    care: ['Construis un terrain fermé avec des cartons : jamais près d’un escalier.', 'Garde un adulte à côté pour le premier essai.'],
    todo: ['Organise un concours : quel robot explore le plus longtemps sans choc ?', 'Ajoute les yeux, qui regardent du côté où je tourne.'],
    fact: 'Les robots aspirateurs ont commencé comme ça : avancer, toucher, tourner, recommencer.'},
];

/* numbers of the tour: position on the board (mm), name, what it does, mission to open */
const tour = {fr: [
  [132.4, 131.4, 'La micro:bit', 'Mon cerveau. Elle exécute ton programme, affiche des images et sent si je penche.', 2],
  [174, 45, 'Les lumières', '40 NeoPixels : 5 dessus et 5 dessous à chaque roue.', 3],
  [174.5, 10, 'Les pare-chocs', 'Un interrupteur à chaque coin pour sentir les chocs.', 4],
  [107.2, 67.9, 'Le buzzer', 'Il fait bip : parfait pour le morse et les alarmes.', 5],
  [118.2, 51.8, 'Les yeux', 'Deux écrans OLED de 128 × 64 points.', 6],
  [132.4, 56.1, 'Le capteur de distance', 'Un laser invisible mesure la distance devant moi.', 7],
  [166.8, 56.3, 'Le capteur de lumière', 'Il sait s’il fait jour ou nuit.', 8],
  [73.8, 87.3, 'Les bras', 'Deux servomoteurs, un de chaque côté.', 10],
  [212.5, 130.4, 'Les moteurs', 'Quatre moteurs, un par roue.', 11],
  [106, 99.5, 'La batterie', 'Une 18650, comme dans un vélo électrique. Elle se recharge par USB-C.', 8],
  [153.1, 149, 'Le bouton POWER', 'Un appui : allumé. Deux appuis rapides : éteint.', 2],
]};

const ui = {fr: {
  title: 'Robot NEO micro:bit',
  sub: 'Découvre tous les pouvoirs du robot en 12 missions. Essaie d’abord sur le dessin, puis programme le vrai robot avec ta micro:bit. Dès 14 ans.',
  honest: 'Le robot est tout neuf : la carte et les programmes n’ont pas encore été testés en vrai. Tu fais partie des premiers testeurs !',
  done: '{n} missions sur {m} réussies', level: 'Difficulté', adult: 'Avec un adulte', neo: 'NEO te dit', how: 'Comment faire', care: 'Attention',
  fact: 'Le savais-tu ?', complete: 'Mission réussie !', undo: 'Pas encore fini', next: 'Mission suivante', prev: 'Précédente',
  bravo: 'Bravo ! Mission réussie', allDone: 'Tu connais tous mes pouvoirs. À toi d’inventer la suite !',
  loading: 'Chargement du robot…', loadErr: 'Impossible de charger la carte : ', mission: 'Mission {i} sur {n}', code: 'Le programme',
  copy: 'Copier', copied: 'Copié !', save: 'Télécharger .py', todo: 'À toi de jouer', try: 'Essaie sur le dessin', sim: 'Simulation',
  board: 'Le robot NEO micro:bit vu de dessus', front: 'AVANT', goto: 'Voir la mission {i}', sound: 'Son',
  i2c: 'Faire l’appel', allHere: 'Tout le monde est là !', perWheel: 'Une couleur par roue', rainbow: 'Arc-en-ciel', red: 'Rouge', green: 'Vert', blue: 'Bleu', off: 'Éteindre',
  bumpHint: 'Touche un pare-chocs ou un bouton USER sur le dessin.', word: 'Ton mot', play: 'Écouter', lookX: 'Gauche / droite', lookY: 'Haut / bas',
  hand: 'Distance de la main', lum: 'Lumière', day: 'Il fait jour', night: 'Il fait nuit', tiltX: 'Penche à gauche / à droite', tiltY: 'Penche en avant / en arrière',
  armL: 'Bras gauche', armR: 'Bras droit', wave: 'Coucou !', fwd: 'Avancer', back: 'Reculer', left: 'Tourner à gauche', right: 'Tourner à droite', stop: 'Stop',
  demo: 'Lancer la démo', free: 'La voie est libre : j’avance', obst: 'Obstacle ! Je recule et je tourne', wait: 'En attente',
  sendT: 'Envoyer un programme en 4 gestes',
  send: [['Retire la batterie', 'Une seule alimentation à la fois.'], ['Branche la micro:bit', 'Câble USB sur la micro:bit, pas sur la prise USB-C du robot.'],
    ['Envoie le programme', 'Ouvre python.microbit.org dans Chrome ou Edge, colle le programme, puis « Send to micro:bit ».'],
    ['Réveille le robot', 'Débranche l’USB, remets la batterie, appuie sur POWER.']],
  info: 'Infos et ateliers',
}};

window.KIDS = {meta, T: {fr}, tour, ui, CODE};
})();
