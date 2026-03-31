import pygame
import random
import math
import sys
import json
import os

# --- Initialisation Globale ---
pygame.init()

# Récupération de la résolution native pour un plein écran propre sur Mac
info = pygame.display.Info()
LARGEUR_ECRAN, HAUTEUR_ECRAN = info.current_w, info.current_h

# Initialisation en PLEIN ÉCRAN avec SCALED pour les écrans Retina
ecran = pygame.display.set_mode((LARGEUR_ECRAN, HAUTEUR_ECRAN), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("CRUMBS - Le Jeu Complet")
horloge = pygame.time.Clock()

# Couleurs
NOIR = (0, 0, 0)
BLANC = (255, 255, 255)

# --- Configuration Base de Données ---
FICHIER_SCORES = "database_scores.json"
LIMITE_DATA = 500

def charger_base_donnees():
    if not os.path.exists(FICHIER_SCORES): return []
    try:
        with open(FICHIER_SCORES, "r") as f:
            db = json.load(f)
            db.sort(key=lambda x: x["valeur_brute"], reverse=True)
            return db
    except: return []

def calculer_rang_immediat(ms_actuelles):
    scores = charger_base_donnees()
    rang = 1
    for s in scores:
        if ms_actuelles < s["valeur_brute"]:
            rang += 1
    return rang

def sauvegarder_score_final(nom, temps_str, ms_brutes):
    scores = charger_base_donnees()
    scores.append({"nom": nom, "temps": temps_str, "valeur_brute": ms_brutes})
    scores.sort(key=lambda x: x["valeur_brute"], reverse=True)
    scores = scores[:LIMITE_DATA]
    with open(FICHIER_SCORES, "w") as f:
        json.dump(scores, f)

# --- Polices ---
try:
    police_jeu = pygame.font.Font("TINY5x3-160.otf", 40)
    police_titre_stats = pygame.font.Font("TINY5x3-160.otf", 60)
    police_label = pygame.font.Font("TINY5x3-160.otf", 80)
    police_saisie = pygame.font.Font("TINY5x3-160.otf", 60)
    police_score = pygame.font.Font("TINY5x3-160.otf", 60)
    police_instructions = pygame.font.Font("TINY5x3-160.otf", 35) 
    police_liste = pygame.font.Font("TINY5x3-160.otf", 32)
    police_titre = pygame.font.Font("TINY5x3-160.otf", 85)
    police_header = pygame.font.Font("TINY5x3-160.otf", 38)
except:
    police_jeu = pygame.font.SysFont("Arial", 30)
    police_titre_stats = pygame.font.SysFont("Arial", 45, bold=True)
    police_label = pygame.font.SysFont("Arial", 60, bold=True)
    police_saisie = pygame.font.SysFont("Arial", 45, bold=True)
    police_score = pygame.font.SysFont("Arial", 50, bold=True)
    police_instructions = pygame.font.SysFont("Arial", 25, bold=True)
    police_liste = pygame.font.SysFont("Arial", 22)
    police_titre = pygame.font.SysFont("Arial", 65, bold=True)
    police_header = pygame.font.SysFont("Arial", 28, bold=True)

# --- Ressources ---
ratio_x = LARGEUR_ECRAN / 1280
ratio_y = HAUTEUR_ECRAN / 720

hitbox_jouer = pygame.Rect(182 * ratio_x, 471 * ratio_y, (474 - 182) * ratio_x, (560 - 471) * ratio_y)
hitbox_scores_menu = pygame.Rect(767 * ratio_x, 466.55 * ratio_y, (1132 - 767) * ratio_x, (558 - 466) * ratio_y)

try:
    img_menu = pygame.transform.scale(pygame.image.load("Présentation1.png").convert(), (LARGEUR_ECRAN, HAUTEUR_ECRAN))
    img_jouer_fond = pygame.transform.scale(pygame.image.load("JOUER.png").convert(), (LARGEUR_ECRAN, HAUTEUR_ECRAN))
    img_scores_fond = pygame.transform.scale(pygame.image.load("SCORES.png").convert(), (LARGEUR_ECRAN, HAUTEUR_ECRAN))
except:
    img_menu = img_jouer_fond = img_scores_fond = pygame.Surface((LARGEUR_ECRAN, HAUTEUR_ECRAN))
    img_menu.fill((200, 200, 200))

try:
    img_cadre_brute = pygame.image.load("CADRE.png").convert_alpha()
    hauteur_fixe = HAUTEUR_ECRAN - 40
    ratio_cadre = hauteur_fixe / img_cadre_brute.get_height()
    largeur_p = int(img_cadre_brute.get_width() * ratio_cadre)
    rect_cadre = pygame.Rect(0, 0, largeur_p, hauteur_fixe)
    rect_cadre.center = (LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 2)
except:
    rect_cadre = pygame.Rect(0, 0, int(800 * ratio_x), int(600 * ratio_y))
    rect_cadre.center = (LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 2)

images_fourmi = []
for i in range(1, 4):
    try:
        img = pygame.image.load(f"fourmis_{i}.png").convert_alpha()
        w, h = img.get_size()
        images_fourmi.append(pygame.transform.scale(img, (int(w * 2.5 * ratio_x), int(h * 2.5 * ratio_y))))
    except:
        images_fourmi.append(pygame.Surface((25, 9)))

try:
    img_c = pygame.image.load("cookie-crumbs.png").convert_alpha()
    image_cookie = pygame.transform.scale(img_c, (int(80 * ratio_x), int(80 * ratio_y)))
except:
    image_cookie = pygame.Surface((80, 80))

# --- Navigation Scores ---
MARGE = 50
NB_COL_PRINCIPALES = 4 
taille_fleche = (int(40 * ratio_x), int(40 * ratio_y))
try:
    img_fleche_base = pygame.transform.scale(pygame.image.load("FLECHE.png").convert_alpha(), taille_fleche)
except:
    img_fleche_base = pygame.Surface(taille_fleche)
    img_fleche_base.fill((255, 0, 0))
img_fleche_180 = pygame.transform.rotate(img_fleche_base, 180)

rect_btn_menu_retour = pygame.Rect(MARGE + 10, 65, taille_fleche[0], taille_fleche[1])
x_bas_droite = LARGEUR_ECRAN - MARGE - taille_fleche[0] - 15
y_bas = HAUTEUR_ECRAN - MARGE - taille_fleche[1] - 15
rect_btn_next = pygame.Rect(x_bas_droite, y_bas, taille_fleche[0], taille_fleche[1])
rect_btn_prev = pygame.Rect(MARGE + 10, y_bas, taille_fleche[0], taille_fleche[1])

y_depart_scores = 200
hauteur_ligne_scores = 36 
lignes_par_colonne = (HAUTEUR_ECRAN - y_depart_scores - MARGE - 50) // hauteur_ligne_scores + 1
scores_par_page = lignes_par_colonne * NB_COL_PRINCIPALES

# --- États et Variables ---
etat_actuel = "MENU"
liste_fourmis = []
jeu_actif = False
temps_debut = 0
dernier_spawn = 0
nom_joueur = ""
rang_session = 0
ms_finales = 0
temps_final_str = "00:00"
page_actuelle = 0
total_pages = 1

def reinitialiser_jeu():
    global liste_fourmis, jeu_actif, temps_debut, dernier_spawn, nom_joueur, rang_session, ms_finales
    liste_fourmis, jeu_actif, nom_joueur = [], True, ""
    temps_debut = pygame.time.get_ticks()
    dernier_spawn = temps_debut
    rang_session = 0
    ms_finales = 0
    pygame.mouse.set_visible(False)

def creer_fourmi(vitesse_base):
    bord = random.choice(["GAUCHE", "DROITE", "HAUT", "BAS"])
    if bord == "GAUCHE": x, y = -100, random.randint(0, HAUTEUR_ECRAN); angle = random.randint(-45, 45)
    elif bord == "DROITE": x, y = LARGEUR_ECRAN + 100, random.randint(0, HAUTEUR_ECRAN); angle = random.randint(135, 225)
    elif bord == "HAUT": x, y = random.randint(0, LARGEUR_ECRAN), -100; angle = random.randint(225, 315)
    else: x, y = random.randint(0, LARGEUR_ECRAN), HAUTEUR_ECRAN + 100; angle = random.randint(45, 135)
    return {"x": x, "y": y, "angle": angle, "vitesse": vitesse_base + random.uniform(0, 4), "indice_img": 0, "compteur_anim": 0}

# --- Boucle Principale ---
while True:
    maintenant = pygame.time.get_ticks()
    pos_souris = pygame.mouse.get_pos()
    
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit(); sys.exit()
            
        # Gestion globale de la touche ECHAP
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()

        if etat_actuel == "MENU":
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if hitbox_jouer.collidepoint(ev.pos):
                    etat_actuel = "JEU"
                    reinitialiser_jeu()
                elif hitbox_scores_menu.collidepoint(ev.pos):
                    etat_actuel = "SCORES"
                    liste_scores = charger_base_donnees()
                    total_pages = max(1, math.ceil(len(liste_scores) / scores_par_page))
                    page_actuelle = 0

        elif etat_actuel == "JEU":
            if ev.type == pygame.KEYDOWN and not jeu_actif:
                # Validation pour rejouer (Entrée)
                if ev.key == pygame.K_RETURN:
                    if nom_joueur.strip() != "":
                        sauvegarder_score_final(nom_joueur, temps_final_str, ms_finales)
                        reinitialiser_jeu()
                # Validation pour voir les scores (Contrôle / Cmd)
                elif ev.key in [pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_LMETA, pygame.K_RMETA]:
                    if nom_joueur.strip() != "":
                        sauvegarder_score_final(nom_joueur, temps_final_str, ms_finales)
                        etat_actuel = "SCORES"
                        liste_scores = charger_base_donnees()
                        total_pages = max(1, math.ceil(len(liste_scores) / scores_par_page))
                        page_actuelle = 0
                        pygame.mouse.set_visible(True)
                elif ev.key == pygame.K_BACKSPACE:
                    nom_joueur = nom_joueur[:-1]
                else:
                    char = ev.unicode
                    if len(nom_joueur) < 12 and char.isprintable() and char != "":
                        nom_joueur += char

        elif etat_actuel == "SCORES":
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if rect_btn_menu_retour.collidepoint(pos_souris):
                    etat_actuel = "MENU"
                if page_actuelle < total_pages - 1 and rect_btn_next.collidepoint(pos_souris):
                    page_actuelle += 1
                if page_actuelle > 0 and rect_btn_prev.collidepoint(pos_souris):
                    page_actuelle -= 1

    # --- Affichage ---
    if etat_actuel == "MENU":
        fond_a_afficher = img_menu
        if hitbox_jouer.collidepoint(pos_souris) and (maintenant // 150) % 2 == 0:
            fond_a_afficher = img_jouer_fond
        elif hitbox_scores_menu.collidepoint(pos_souris) and (maintenant // 150) % 2 == 0:
            fond_a_afficher = img_scores_fond
        ecran.blit(fond_a_afficher, (0, 0))

    elif etat_actuel == "JEU":
        ecran.fill(BLANC)
        if jeu_actif:
            ms_ecoulees = maintenant - temps_debut
            temps_final_str = f"{ms_ecoulees // 1000:02d}:{(ms_ecoulees % 1000) // 10:02d}"
            ms_finales = ms_ecoulees 

            if maintenant - dernier_spawn > 100:
                v_actuelle = 8 + (ms_ecoulees / 2000) 
                liste_fourmis.append(creer_fourmi(v_actuelle))
                dernier_spawn = maintenant

            x_s, y_s = pos_souris
            rect_cookie = image_cookie.get_rect(center=(x_s, y_s))
            
            for f in liste_fourmis[:]:
                f["angle"] += random.uniform(-2.5, 2.5)
                rad = math.radians(f["angle"])
                f["x"] += f["vitesse"] * math.cos(rad)
                f["y"] -= f["vitesse"] * math.sin(rad)
                f["compteur_anim"] = (f["compteur_anim"] + 1) % 4
                if f["compteur_anim"] == 0:
                    f["indice_img"] = (f["indice_img"] + 1) % len(images_fourmi)
                
                h_f = pygame.Rect(0, 0, 40 * ratio_x, 30 * ratio_y)
                h_f.center = (f["x"], f["y"])
                
                if h_f.colliderect(rect_cookie.inflate(-20 * ratio_x, -20 * ratio_y)):
                    jeu_actif = False
                    pygame.mouse.set_visible(True)
                    rang_session = calculer_rang_immediat(ms_finales)
                
                if not ecran.get_rect().inflate(200, 200).collidepoint(f["x"], f["y"]):
                    liste_fourmis.remove(f)

                img_rot = pygame.transform.rotate(images_fourmi[f["indice_img"]], f["angle"])
                ecran.blit(img_rot, img_rot.get_rect(center=(f["x"], f["y"])))
            
            ecran.blit(image_cookie, rect_cookie)
            ecran.blit(police_jeu.render(f"TEMPS: {temps_final_str}", True, NOIR), (20, 20))
            
        else:
            # Game Over - CADRE

            y_titres = rect_cadre.top + int(160 * ratio_y)
            txt_t = police_titre_stats.render("Temps", True, NOIR)
            txt_s = police_titre_stats.render("Score", True, NOIR)
            ecran.blit(txt_t, (rect_cadre.left + 100, y_titres))
            ecran.blit(txt_s, (rect_cadre.right - 100 - txt_s.get_width(), y_titres))
            
            y_val = y_titres + int(65 * ratio_y)
            ecran.blit(police_score.render(temps_final_str, True, NOIR), (rect_cadre.left + 100, y_val))
            ecran.blit(police_score.render(f"#{rang_session:02d}", True, NOIR), (rect_cadre.right - 100 - 80, y_val))
            
            y_nom = y_val + int(120 * ratio_y)
            txt_l = police_label.render("NOM ?", True, NOIR)
            ecran.blit(txt_l, (rect_cadre.centerx - txt_l.get_width()//2, y_nom))
            curseur = "|" if (maintenant // 500) % 2 == 0 else ""
            txt_n = police_saisie.render(nom_joueur + curseur, True, NOIR)
            ecran.blit(txt_n, (rect_cadre.centerx - txt_n.get_width()//2, y_nom + int(80 * ratio_y)))

            # Instructions de fin de jeu
            y_inst = rect_cadre.bottom - int(130 * ratio_y)
            txt_ctrl = police_instructions.render("CTRL = SCORES", True, NOIR)
            txt_enter = police_instructions.render("ENTREE = VALIDER", True, NOIR)
            ecran.blit(txt_ctrl, (rect_cadre.left + 100, y_inst))
            ecran.blit(txt_enter, (rect_cadre.right - 100 - txt_enter.get_width(), y_inst))

    elif etat_actuel == "SCORES":
        ecran.fill(BLANC)
        titre = police_titre.render("MEILLEURS SCORES", True, NOIR)
        ecran.blit(titre, (LARGEUR_ECRAN // 2 - titre.get_width() // 2, 55))
        
        ecran.blit(img_fleche_base, rect_btn_menu_retour)
        if page_actuelle < total_pages - 1: ecran.blit(img_fleche_180, rect_btn_next)
        if page_actuelle > 0: ecran.blit(img_fleche_base, rect_btn_prev)

        indice_depart = page_actuelle * scores_par_page
        for c in range(NB_COL_PRINCIPALES):
            x_base = MARGE + (c * (LARGEUR_ECRAN - 2 * MARGE) // NB_COL_PRINCIPALES)
            ecran.blit(police_header.render("TIME", True, NOIR), (x_base + 50, y_depart_scores - 40))
            for l in range(lignes_par_colonne):
                idx = indice_depart + (c * lignes_par_colonne + l)
                if idx < len(liste_scores):
                    s = liste_scores[idx]
                    y_p = y_depart_scores + (l * hauteur_ligne_scores)
                    ecran.blit(police_liste.render(f"{idx+1:02d}  {s['temps']}  {s['nom'][:8]}", True, NOIR), (x_base, y_p))

    pygame.display.flip()
    horloge.tick(60)