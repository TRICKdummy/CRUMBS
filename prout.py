import pygame
import sys

pygame.init()
ecran = pygame.display.set_mode((800, 500))
pygame.display.set_caption("Outil de réglage des Hitboxes")

BLANC = (255, 255, 255)
ROUGE = (255, 0, 0)
VERT = (0, 255, 0)

# --- CHARGEMENT DES IMAGES ---
# On utilise la taille exacte de ton jeu
image_cookie = pygame.transform.scale(pygame.image.load("cookie-crumbs.png").convert_alpha(), (160, 160))

img_f = pygame.image.load("fourmis_1.png").convert_alpha()
w, h = img_f.get_size()
image_fourmi = pygame.transform.scale(img_f, (int(w * 2.5), int(h * 2.5)))

# ==========================================
# 🎯 C'EST ICI QUE TU MODIFIES LES VALEURS 🎯
# ==========================================

# Hitbox du Mille-pattes : (x, y, LARGEUR, HAUTEUR)
TAILLE_HITBOX_MILLEPATTES = (0, 0, 100, 120)

# Hitbox de la Fourmi : (x, y, LARGEUR, HAUTEUR)
TAILLE_HITBOX_FOURMI = (0, 0, 60, 40)

# ==========================================

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()

    ecran.fill(BLANC)

    # --- AFFICHAGE MILLE-PATTES ---
    centre_m = (250, 250) # Position sur l'écran
    ecran.blit(image_cookie, image_cookie.get_rect(center=centre_m))
    
    hb_m = pygame.Rect(*TAILLE_HITBOX_MILLEPATTES)
    hb_m.center = centre_m
    pygame.draw.rect(ecran, ROUGE, hb_m, 2) # Rectangle Rouge

    # --- AFFICHAGE FOURMI ---
    centre_f = (550, 250) # Position sur l'écran
    ecran.blit(image_fourmi, image_fourmi.get_rect(center=centre_f))
    
    hb_f = pygame.Rect(*TAILLE_HITBOX_FOURMI)
    hb_f.center = centre_f
    pygame.draw.rect(ecran, VERT, hb_f, 2) # Rectangle Vert

    pygame.display.flip()