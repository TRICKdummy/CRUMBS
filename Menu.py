import pygame
import sys
import subprocess

# --- Initialisation ---
pygame.init()
L_FENETRE, H_FENETRE = 1280, 720 
ecran = pygame.display.set_mode((L_FENETRE, H_FENETRE))
pygame.display.set_caption("CRUMBS - Flash Menu")

# --- Configuration Ratios (Photopea) ---
L_ORIGINALE, H_ORIGINALE = 1280, 720
ratio_x = L_FENETRE / L_ORIGINALE
ratio_y = H_FENETRE / H_ORIGINALE

# --- Hitbox JOUER et SCORES ---

hitbox_jouer = pygame.Rect(182 * ratio_x, 471 * ratio_y, (474 - 182) * ratio_x, (560 - 471) * ratio_y)
hitbox_scores = pygame.Rect(767 * ratio_x, 466.55 * ratio_y, (1132 - 767) * ratio_x, (558 - 466) * ratio_y)

# --- Chargement des Ressources ---
# Image de fond normale
img_menu = pygame.image.load("Présentation1.png").convert()
img_menu = pygame.transform.scale(img_menu, (L_FENETRE, H_FENETRE))

# Image JOUER.png étirée à la taille de l'écran
img_jouer_fond = pygame.image.load("JOUER.png").convert()
img_jouer_fond = pygame.transform.scale(img_jouer_fond, (L_FENETRE, H_FENETRE))

# Image SCORES.png étirée à la taille de l'écran
img_scores_fond = pygame.image.load("SCORES.png").convert()
img_scores_fond = pygame.transform.scale(img_scores_fond, (L_FENETRE, H_FENETRE))

while True:
    maintenant = pygame.time.get_ticks()
    position_souris = pygame.mouse.get_pos()
    
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        
        if ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 1: # Clic gauche
                # Lancement du jeu
                if hitbox_jouer.collidepoint(ev.pos):
                    subprocess.Popen([sys.executable, "jeu.py"])
                    pygame.quit(); sys.exit()
                    
                # Lancement du tableau des scores
                if hitbox_scores.collidepoint(ev.pos):
                    subprocess.Popen([sys.executable, "Score_fin.py"])
                    pygame.quit(); sys.exit()

    # --- LOGIQUE D'AFFICHAGE ---
    fond_a_afficher = img_menu

    # Si on survole JOUER
    if hitbox_jouer.collidepoint(position_souris):
        if (maintenant // 150) % 2 == 0:
            fond_a_afficher = img_jouer_fond
            
    # Si on survole SCORES
    elif hitbox_scores.collidepoint(position_souris):
        if (maintenant // 150) % 2 == 0:
            fond_a_afficher = img_scores_fond

    # Affichage final
    ecran.blit(fond_a_afficher, (0, 0))
    pygame.display.flip()