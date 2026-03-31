import pygame
import random
import math
import sys
import json
import os
import subprocess # Nécessaire pour lancer l'autre script

# --- Initialisation ---
pygame.init()

# 1. Mode Fenêtré
LARGEUR_ECRAN, HAUTEUR_ECRAN = 1280, 720 
ecran = pygame.display.set_mode((LARGEUR_ECRAN, HAUTEUR_ECRAN))
pygame.display.set_caption("Ant Apocalypse - Scoring System Pro")

# --- Configuration de la Base de Données ---
FICHIER_SCORES = "database_scores.json"
LIMITE_DATA = 500

# --- Polices ---
try:
    police_jeu = pygame.font.Font("TINY5x3-160.otf", 40)
    police_titre_stats = pygame.font.Font("TINY5x3-160.otf", 60)
    police_label = pygame.font.Font("TINY5x3-160.otf", 80)
    police_saisie = pygame.font.Font("TINY5x3-160.otf", 60)
    police_score = pygame.font.Font("TINY5x3-160.otf", 60)
    police_instructions = pygame.font.Font("TINY5x3-160.otf", 35) 
except:
    police_jeu = pygame.font.SysFont("Arial", 30)
    police_titre_stats = pygame.font.SysFont("Arial", 45, bold=True)
    police_label = pygame.font.SysFont("Arial", 60, bold=True)
    police_saisie = pygame.font.SysFont("Arial", 45, bold=True)
    police_score = pygame.font.SysFont("Arial", 50, bold=True)
    police_instructions = pygame.font.SysFont("Arial", 25, bold=True)

# --- Fonctions de Gestion des Scores ---
def charger_base_donnees():
    if not os.path.exists(FICHIER_SCORES):
        return []
    with open(FICHIER_SCORES, "r") as f:
        try: return json.load(f)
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
    scores.append({
        "nom": nom,
        "temps": temps_str,
        "valeur_brute": ms_brutes
    })
    scores.sort(key=lambda x: x["valeur_brute"], reverse=True)
    scores = scores[:LIMITE_DATA]
    with open(FICHIER_SCORES, "w") as f:
        json.dump(scores, f)

# --- Chargement des Ressources ---
def charger_ressources():
    global images_fourmi, image_cookie, image_fond, img_cadre, rect_cadre
    
    # Fond blanc
    image_fond = pygame.Surface((LARGEUR_ECRAN, HAUTEUR_ECRAN))
    image_fond.fill((255, 255, 255))
    
    img_cadre_brute = pygame.image.load("CADRE.png").convert_alpha()
    hauteur_fixe = HAUTEUR_ECRAN - 40
    ratio = hauteur_fixe / img_cadre_brute.get_height()
    largeur_proportionnelle = int(img_cadre_brute.get_width() * ratio)
    
    img_cadre = pygame.transform.scale(img_cadre_brute, (largeur_proportionnelle, hauteur_fixe))
    rect_cadre = img_cadre.get_rect(center=(LARGEUR_ECRAN // 2, HAUTEUR_ECRAN // 2))
    
    images_fourmi = []
    for i in range(1, 4):
        img = pygame.image.load(f"fourmis_{i}.png").convert_alpha()
        w, h = img.get_size()
        images_fourmi.append(pygame.transform.scale(img, (int(w * 2.5), int(h * 2.5))))
    
    img_c = pygame.image.load("cookie-crumbs.png").convert_alpha()
    image_cookie = pygame.transform.scale(img_c, (80, 80)) # Taille 160x160 pour le visuel

charger_ressources()

# --- Fonctions de Jeu ---
def creer_fourmi(vitesse_base):
    bord = random.choice(["GAUCHE", "DROITE", "HAUT", "BAS"])
    if bord == "GAUCHE": x, y = -100, random.randint(0, HAUTEUR_ECRAN); angle = random.randint(-45, 45)
    elif bord == "DROITE": x, y = LARGEUR_ECRAN + 100, random.randint(0, HAUTEUR_ECRAN); angle = random.randint(135, 225)
    elif bord == "HAUT": x, y = random.randint(0, LARGEUR_ECRAN), -100; angle = random.randint(225, 315)
    else: x, y = random.randint(0, LARGEUR_ECRAN), HAUTEUR_ECRAN + 100; angle = random.randint(45, 135)
    
    return {
        "x": x, "y": y, "angle": angle, "vitesse": vitesse_base + random.uniform(0, 4),
        "indice_img": 0, "compteur_anim": 0
    }

def reinitialiser_jeu():
    global liste_fourmis, jeu_actif, temps_debut, dernier_spawn, nom_joueur, rang_session, ms_finales
    liste_fourmis, jeu_actif, nom_joueur = [], True, ""
    temps_debut = pygame.time.get_ticks()
    dernier_spawn = temps_debut
    rang_session = 0
    ms_finales = 0
    pygame.mouse.set_visible(False)

reinitialiser_jeu()
horloge = pygame.time.Clock()

# --- Boucle principale ---
while True:
    maintenant = pygame.time.get_ticks()
    
    if jeu_actif:
        ms_ecoulees = maintenant - temps_debut
        secondes = ms_ecoulees // 1000
        centiemes = (ms_ecoulees % 1000) // 10
        temps_final_str = f"{secondes:02d}:{centiemes:02d}"
        ms_finales = ms_ecoulees 

    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            
            if not jeu_actif:
                # --- VALIDATION ET REJOUER (Entrée) ---
                if ev.key == pygame.K_RETURN:
                    if nom_joueur.strip() != "":
                        sauvegarder_score_final(nom_joueur, temps_final_str, ms_finales)
                        reinitialiser_jeu()
                
                # --- VALIDATION ET VOIR SCORES (Ctrl / Cmd) ---
                elif ev.key in [pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_LMETA, pygame.K_RMETA]:
                    if nom_joueur.strip() != "":
                        sauvegarder_score_final(nom_joueur, temps_final_str, ms_finales)
                        subprocess.Popen([sys.executable, "Score_fin.py"])
                        pygame.quit(); sys.exit()
                
                # EFFACER
                elif ev.key == pygame.K_BACKSPACE:
                    nom_joueur = nom_joueur[:-1]
                
                # ECRIRE
                else:
                    char = ev.unicode
                    if len(nom_joueur) < 12 and char.isprintable() and char != "":
                        try:
                            if police_saisie.size(char)[0] > 0:
                                nom_joueur += char
                        except: pass

    if jeu_actif:
        if maintenant - dernier_spawn > 100:
            v_actuelle = 8 + ((maintenant - temps_debut) / 2000) 
            liste_fourmis.append(creer_fourmi(v_actuelle))
            dernier_spawn = maintenant

        x_s, y_s = pygame.mouse.get_pos()
        
        # 🎯 LA VRAIE HITBOX DU MILLE-PATTES POUR LES COLLISIONS (100x120) 🎯
        rect_cookie = pygame.Rect(0, 0, 50, 60)
        rect_cookie.center = (x_s, y_s)
        
        for f in liste_fourmis[:]:
            f["angle"] += random.uniform(-2.5, 2.5)
            rad = math.radians(f["angle"])
            f["x"] += f["vitesse"] * math.cos(rad)
            f["y"] -= f["vitesse"] * math.sin(rad)
            f["compteur_anim"] += 1
            if f["compteur_anim"] >= 4:
                f["indice_img"] = (f["indice_img"] + 1) % len(images_fourmi)
                f["compteur_anim"] = 0
            
            # 🎯 LA VRAIE HITBOX DES FOURMIS POUR LES COLLISIONS (60x40) 🎯
            hitbox_fourmi = pygame.Rect(0, 0, 60, 40)
            hitbox_fourmi.center = (f["x"], f["y"])
            
            if hitbox_fourmi.colliderect(rect_cookie):
                jeu_actif = False
                pygame.mouse.set_visible(True)
                rang_session = calculer_rang_immediat(ms_finales)
            
            if f["x"] < -400 or f["x"] > LARGEUR_ECRAN + 400 or f["y"] < -400 or f["y"] > HAUTEUR_ECRAN + 400:
                liste_fourmis.remove(f)

    # --- DESSIN ---
    ecran.blit(image_fond, (0, 0))
    if jeu_actif:
        for f in liste_fourmis:
            img_rot = pygame.transform.rotate(images_fourmi[f["indice_img"]], f["angle"])
            ecran.blit(img_rot, img_rot.get_rect(center=(f["x"], f["y"])))
            
        x_s, y_s = pygame.mouse.get_pos()
        ecran.blit(image_cookie, (x_s - 40, y_s - 40)) 

        score_txt = police_jeu.render(f"TEMPS: {temps_final_str}", True, (0, 0, 0))
        ecran.blit(score_txt, (20, 20))
    else:
       # ecran.blit(img_cadre, rect_cadre)
        
        y_titres = rect_cadre.top + 160
        txt_header_temps = police_titre_stats.render("Temps", True, (0, 0, 0))
        txt_header_score = police_titre_stats.render("Score", True, (0, 0, 0))
        
        x_temps_header = rect_cadre.left + 100
        x_score_header = rect_cadre.right - 100 - txt_header_score.get_width()
        
        ecran.blit(txt_header_temps, (x_temps_header, y_titres))
        ecran.blit(txt_header_score, (x_score_header, y_titres))
        
        y_valeurs = y_titres + 65
        txt_val_temps = police_score.render(temps_final_str, True, (0, 0, 0))
        txt_val_score = police_score.render(f"#{rang_session:02d}", True, (0, 0, 0))
        
        x_val_temps = x_temps_header + (txt_header_temps.get_width() // 2) - (txt_val_temps.get_width() // 2)
        x_val_score = x_score_header + (txt_header_score.get_width() // 2) - (txt_val_score.get_width() // 2)
        
        ecran.blit(txt_val_temps, (x_val_temps, y_valeurs))
        ecran.blit(txt_val_score, (x_val_score, y_valeurs))
        
        y_nom = y_valeurs + 120 
        txt_label = police_label.render("NOM ?", True, (0, 0, 0))
        ecran.blit(txt_label, (rect_cadre.centerx - txt_label.get_width()//2, y_nom))
        curseur = "|" if (maintenant // 500) % 2 == 0 else ""
        txt_nom = police_saisie.render(nom_joueur + curseur, True, (0, 0, 0))
        ecran.blit(txt_nom, (rect_cadre.centerx - txt_nom.get_width()//2, y_nom + 80))
        
        y_instructions = rect_cadre.bottom - 130
        txt_ctrl = police_instructions.render("CTRL = SCORES", True, (0, 0, 0))
        txt_enter = police_instructions.render("ENTREE = VALIDER", True, (0, 0, 0))
        
        ecran.blit(txt_ctrl, (rect_cadre.left + 100, y_instructions))
        ecran.blit(txt_enter, (rect_cadre.right - 100 - txt_enter.get_width(), y_instructions))

    pygame.display.flip()
    horloge.tick(60)