import pygame
import json
import os
import sys
import math
import subprocess # Ajout de subprocess pour lancer d'autres scripts

# --- Initialisation ---
pygame.init()
LARGEUR_ECRAN, HAUTEUR_ECRAN = 1280, 720
ecran = pygame.display.set_mode((LARGEUR_ECRAN, HAUTEUR_ECRAN))
pygame.display.set_caption("Ant Apocalypse - Hall of Fame")
horloge = pygame.time.Clock()

# --- Couleurs ---
NOIR = (0, 0, 0)

# --- Configuration ---
MARGE = 50
NB_COL_PRINCIPALES = 4 
FICHIER_SCORES = "database_scores.json"

# --- Polices ---
try:
    police_liste = pygame.font.Font("TINY5x3-160.otf", 32)
    police_titre = pygame.font.Font("TINY5x3-160.otf", 85)
    police_header = pygame.font.Font("TINY5x3-160.otf", 38)
except:
    police_liste = pygame.font.SysFont("Arial", 22)
    police_titre = pygame.font.SysFont("Arial", 65, bold=True)
    police_header = pygame.font.SysFont("Arial", 28, bold=True)

# --- Chargement des données ---
def charger_scores():
    if not os.path.exists(FICHIER_SCORES): return []
    with open(FICHIER_SCORES, "r") as f:
        try:
            db = json.load(f)
            db.sort(key=lambda x: x["valeur_brute"], reverse=True)
            return db
        except: return []

# Fond blanc
img_fond = pygame.Surface((LARGEUR_ECRAN, HAUTEUR_ECRAN))
img_fond.fill((255, 255, 255)) # 255, 255, 255 est le code RVB pour le blanc

# --- Chargement et préparation des flèches ---
taille_fleche = (40, 40)
try:
    img_fleche_brute = pygame.image.load("FLECHE.png").convert_alpha()
    img_fleche_base = pygame.transform.scale(img_fleche_brute, taille_fleche)
except:
    img_fleche_base = pygame.Surface(taille_fleche)
    img_fleche_base.fill((255, 0, 0))

# Image avec rotation de 180°
img_fleche_180 = pygame.transform.rotate(img_fleche_base, 180)

# --- Définition des Zones des boutons ---
# 1. Bouton Menu : HAUT GAUCHE
rect_btn_menu = pygame.Rect(MARGE + 10, 65, taille_fleche[0], taille_fleche[1])

# 2. Bouton Suivant : BAS DROITE
x_bas_droite = LARGEUR_ECRAN - MARGE - taille_fleche[0] - 15
y_bas = HAUTEUR_ECRAN - MARGE - taille_fleche[1] - 15
rect_btn_next = pygame.Rect(x_bas_droite, y_bas, taille_fleche[0], taille_fleche[1])

# 3. Bouton Précédent : BAS GAUCHE
rect_btn_prev = pygame.Rect(MARGE + 10, y_bas, taille_fleche[0], taille_fleche[1])

# --- Variables d'état et Pagination ---
scores = charger_scores()
page_actuelle = 0

# Mise en page
largeur_utile = LARGEUR_ECRAN - (2 * MARGE)
largeur_col_principale = largeur_utile // NB_COL_PRINCIPALES
y_depart = 200
hauteur_ligne = 36 
lignes_par_colonne = (HAUTEUR_ECRAN - y_depart - MARGE - 50) // hauteur_ligne + 1
scores_par_page = lignes_par_colonne * NB_COL_PRINCIPALES

# Calcul automatique du nombre de pages
total_pages = max(1, math.ceil(len(scores) / scores_par_page))

# --- Boucle principale ---
while True:
    pos_souris = pygame.mouse.get_pos()
    
    # Détection des survols
    survol_menu = rect_btn_menu.collidepoint(pos_souris)
    survol_next = rect_btn_next.collidepoint(pos_souris) if page_actuelle < total_pages - 1 else False
    survol_prev = rect_btn_prev.collidepoint(pos_souris) if page_actuelle > 0 else False

    for ev in pygame.event.get():
        if ev.type == pygame.QUIT: 
            pygame.quit(); sys.exit()
        
        if ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 1:
                # --- MODIFICATION ICI ---
                if survol_menu:
                    subprocess.Popen([sys.executable, "Menu.py"]) # Lance le menu
                    pygame.quit(); sys.exit() # Ferme la fenêtre des scores
                if survol_next:
                    page_actuelle += 1
                if survol_prev:
                    page_actuelle -= 1

    ecran.blit(img_fond, (0, 0))

    # Titre 
    titre_surf = police_titre.render("MEILLEURS SCORES", True, NOIR)
    ecran.blit(titre_surf, (LARGEUR_ECRAN // 2 - titre_surf.get_width() // 2, 55))

    # --- DESSIN DES FLÈCHES ---
    # 1. Flèche Menu (Haut Gauche)
    temp_menu = img_fleche_base.copy() 
    if survol_menu: temp_menu.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_MULT)
    ecran.blit(temp_menu, rect_btn_menu)

    # 2. Flèche Suivant (Bas Droite)
    if page_actuelle < total_pages - 1:
        temp_next = img_fleche_180.copy()  
        if survol_next: temp_next.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_MULT)
        ecran.blit(temp_next, rect_btn_next)

    # 3. Flèche Précédent (Bas Gauche)
    if page_actuelle > 0:
        temp_prev = img_fleche_base.copy()  
        if survol_prev: temp_prev.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_MULT)
        ecran.blit(temp_prev, rect_btn_prev)

    # Affichage des scores
    indice_depart = page_actuelle * scores_par_page
    for c in range(NB_COL_PRINCIPALES):
        x_base = MARGE + (c * largeur_col_principale)
        
        if c > 0:
            pygame.draw.line(ecran, NOIR, (x_base - 10, y_depart - 40), (x_base - 10, HAUTEUR_ECRAN - 80), 1)

        ecran.blit(police_header.render("#", True, NOIR), (x_base, y_depart - 40))
        ecran.blit(police_header.render("TIME", True, NOIR), (x_base + 50, y_depart - 40))
        ecran.blit(police_header.render("NAME", True, NOIR), (x_base + 145, y_depart - 40))

        for l in range(lignes_par_colonne):
            idx_abs = indice_depart + (c * lignes_par_colonne + l)
            if idx_abs < len(scores):
                s = scores[idx_abs]
                y_pos = y_depart + (l * hauteur_ligne)
                
                ecran.blit(police_liste.render(f"{idx_abs+1:02d}", True, NOIR), (x_base, y_pos))
                ecran.blit(police_liste.render(s['temps'], True, NOIR), (x_base + 50, y_pos))
                ecran.blit(police_liste.render(s['nom'][:8], True, NOIR), (x_base + 145, y_pos))

    pygame.display.flip()
    horloge.tick(60)