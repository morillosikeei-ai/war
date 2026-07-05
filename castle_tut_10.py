# import libraries
import pygame
import math
import random
import os
from PIL import Image
from enemy import Enemy
import button

# initialise pygame
pygame.init()

pygame.mixer.init()

# game window
SCREEN_WIDTH = 1366
SCREEN_HEIGHT = 768
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

# Define game states
MENU = 0
PLAYING = 1
PAUSED = 2
GAME_OVER = 3
game_state = MENU

# Load menu assets

# Animated GIF support for menu background
def load_gif_frames(path, size):
    frames = []
    try:
        gif = Image.open(path)
        for frame in range(gif.n_frames):
            gif.seek(frame)
            frame_img = gif.convert('RGBA')
            mode = frame_img.mode
            size_img = frame_img.size
            data = frame_img.tobytes()
            py_image = pygame.image.fromstring(data, size_img, mode)
            py_image = pygame.transform.scale(py_image, size)
            frames.append(py_image)
    except Exception as e:
        print('GIF load error:', e)
    return frames

menu_bg_frames = load_gif_frames('img/kini.gif', (SCREEN_WIDTH, SCREEN_HEIGHT))
menu_bg_frame_idx = 0
menu_bg_frame_time = pygame.time.get_ticks()
menu_bg_frame_delay = 100  # ms per frame

def get_menu_bg():
    global menu_bg_frame_idx, menu_bg_frame_time
    if menu_bg_frames:
        now = pygame.time.get_ticks()
        if now - menu_bg_frame_time > menu_bg_frame_delay:
            menu_bg_frame_time = now
            menu_bg_frame_idx = (menu_bg_frame_idx + 1) % len(menu_bg_frames)
        return menu_bg_frames[menu_bg_frame_idx]
    else:
        # fallback: gradient background
        bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            color_value = int(50 + (y / SCREEN_HEIGHT) * 50)
            pygame.draw.line(bg, (color_value, 0, color_value), (0, y), (SCREEN_WIDTH, y))
        return bg

# Define colours (MOVED UP - needed before font functions)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GOLD = (255, 215, 0)
PURPLE = (128, 0, 128)
DARK_GREY = (50, 50, 50)
LIGHT_GREY = (150, 150, 150)

# define font
font = pygame.font.SysFont('Futura', 30)
font_60 = pygame.font.SysFont('Futura', 60)
font_40 = pygame.font.SysFont('Futura', 40)
font_30 = pygame.font.SysFont('Futura', 30)
font_20 = pygame.font.SysFont('Futura', 20)

# Fancy button generator: returns (normal_surface, hover_surface)
def create_fancy_button_images(text, width=250, height=60, base_color=(40,40,80),
                               accent_color=(100,100,200), text_color=WHITE, radius=12,
                               font_obj=font_40):
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    surf_hover = pygame.Surface((width, height), pygame.SRCALPHA)

    # Draw drop shadow
    shadow = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0,0,0,100), (4,6,width-8,height-8), border_radius=radius)
    surf.blit(shadow, (0,0))

    # Normal background (rounded)
    pygame.draw.rect(surf, base_color, (0,0,width,height), border_radius=radius)
    # Accent inner
    pygame.draw.rect(surf, accent_color, (4,4,width-8,height-8), border_radius=max(0,radius-3))
    # Text
    txt = font_obj.render(text, True, text_color)
    txt_rect = txt.get_rect(center=(width//2, height//2))
    surf.blit(txt, txt_rect)

    # Hover state: brighter
    pygame.draw.rect(surf_hover, tuple(min(255, c+30) for c in base_color), (0,0,width,height), border_radius=radius)
    pygame.draw.rect(surf_hover, tuple(min(255, c+30) for c in accent_color), (4,4,width-8,height-8), border_radius=max(0,radius-3))
    txt_h = font_obj.render(text, True, text_color)
    surf_hover.blit(txt_h, txt_rect)

    # Slight glow for hover
    glow = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(glow, (255,255,255,24), (0,0,width,height), border_radius=radius)
    surf_hover.blit(glow, (0,0))

    return surf, surf_hover

# Small icon-backed button (returns normal, hover)
def mk_icon_button(icon_surf, size=50, bg_color=(0,0,0,0), hover_color=LIGHT_GREY):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(surf, bg_color, (0,0,size,size), border_radius=size//6)
    # center icon
    ik = pygame.transform.scale(icon_surf, (int(size*0.7), int(size*0.7)))
    ir = ik.get_rect(center=(size//2, size//2))
    surf.blit(ik, ir)

    surf_h = surf.copy()
    pygame.draw.rect(surf_h, hover_color, (0,0,size,size), width=3, border_radius=size//6)
    return surf, surf_h

# Create buttons for the main menu (fancy images with hover)
start_button_img, start_button_hover = create_fancy_button_images("START GAME", width=340, height=72,
                                                               base_color=(20,40,120), accent_color=(90,140,255),
                                                               text_color=WHITE, radius=18, font_obj=font_40)
instructions_button_img, instructions_button_hover = create_fancy_button_images("INSTRUCTIONS", width=340, height=72,
                                                                               base_color=(20,40,120), accent_color=(90,140,255),
                                                                               text_color=WHITE, radius=18, font_obj=font_40)
quit_button_img, quit_button_hover = create_fancy_button_images("Quit", width=340, height=72,
                                                               base_color=(20,40,120), accent_color=(90,140,255),
                                                               text_color=WHITE, radius=18, font_obj=font_40)

# Game title
def draw_title():
    title_text = font_60.render("CARTOON WARS 2.0", True, GOLD)
    title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
    
    # Draw title with shadow
    shadow_text = font_60.render("CARTOON WARS 2.0", True, BLACK)
    shadow_rect = shadow_text.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153))
    screen.blit(shadow_text, shadow_rect)
    screen.blit(title_text, title_rect)
    
    # Subtitle
    subtitle_text = font_40.render("POWER", True, BLACK)
    subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, 210))
    screen.blit(subtitle_text, subtitle_rect)

# Instructions screen
def draw_instructions():
    instructions = [
        "HOW TO PLAY:",
        "",
        "Defend your castle from waves of enemies!",
        "Build towers and spawn allies to help you.",
        "",
        "CONTROLS:",
        "- Left Click: Shoot fireball",
        "- ESC: Pause game",
        "- Use buttons to build towers and spawn allies",
        "",
        "TIPS:",
        "- Upgrade your castle armor for more health",
        "- Repair your castle when damaged",
        "- Different allies have different strengths",
        "- Defeat bosses for big rewards!"
    ]
    
    # Container dimensions
    container_width = 900
    container_height = 450
    container_x = (SCREEN_WIDTH - container_width) // 2
    container_y = 80
    
    # Draw container background
    pygame.draw.rect(screen, (30, 30, 50), (container_x, container_y, container_width, container_height), border_radius=15)
    # Draw container border
    pygame.draw.rect(screen, GOLD, (container_x, container_y, container_width, container_height), 3, border_radius=15)
    
    y_offset = container_y + 30
    for line in instructions:
        if line == "HOW TO PLAY:" or line == "CONTROLS:" or line == "TIPS:":
            text = font_40.render(line, True, GOLD)
        else:
            text = font_30.render(line, True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        screen.blit(text, text_rect)
        y_offset += 28
    
    # Back button
    back_button = button.Button(SCREEN_WIDTH // 2 - 125, SCREEN_HEIGHT - 150, 
                              create_menu_button("BACK", 250, 60), 1.0)
    back_button.draw(screen)
    return back_button

# Main menu function
def draw_main_menu():
    screen.blit(get_menu_bg(), (0, 0))
    draw_title()
    
    # Create menu buttons (position centers based on image sizes)
    x_center = SCREEN_WIDTH // 2
    y_start = 300
    spacing = 88

    sb_x = x_center - start_button_img.get_width() // 2
    ib_x = x_center - instructions_button_img.get_width() // 2
    qb_x = x_center - quit_button_img.get_width() // 2

    start_button = button.Button(sb_x, y_start, start_button_img, 1.0)
    instructions_button = button.Button(ib_x, y_start + spacing, instructions_button_img, 1.0)
    quit_button = button.Button(qb_x, y_start + spacing * 2, quit_button_img, 1.0)

    # Choose hover or normal visuals based on mouse position
    mouse_pos = pygame.mouse.get_pos()
    # start
    if pygame.Rect(start_button.rect).collidepoint(mouse_pos):
        start_button.image = start_button_hover
        start_button.rect = start_button.image.get_rect()
        start_button.rect.topleft = (sb_x, y_start)
    else:
        start_button.image = start_button_img
        start_button.rect = start_button.image.get_rect()
        start_button.rect.topleft = (sb_x, y_start)
    # instructions
    if pygame.Rect(instructions_button.rect).collidepoint(mouse_pos):
        instructions_button.image = instructions_button_hover
        instructions_button.rect = instructions_button.image.get_rect()
        instructions_button.rect.topleft = (ib_x, y_start + spacing)
    else:
        instructions_button.image = instructions_button_img
        instructions_button.rect = instructions_button.image.get_rect()
        instructions_button.rect.topleft = (ib_x, y_start + spacing)
    # quit
    if pygame.Rect(quit_button.rect).collidepoint(mouse_pos):
        quit_button.image = quit_button_hover
        quit_button.rect = quit_button.image.get_rect()
        quit_button.rect.topleft = (qb_x, y_start + spacing * 2)
    else:
        quit_button.image = quit_button_img
        quit_button.rect = quit_button.image.get_rect()
        quit_button.rect.topleft = (qb_x, y_start + spacing * 2)

    # Draw menu buttons so they are visible every frame
    start_button.draw(screen)
    instructions_button.draw(screen)
    quit_button.draw(screen)

    return start_button, instructions_button, quit_button

# Initialize game variables (moved from original position)
level = 1
high_score = 0
level_difficulty = 0
target_difficulty = 1000
DIFFICULTY_MULTIPLIER = 1.1
game_over = False
game_paused = False
next_level = False
ENEMY_TIMER = 1000
last_enemy = pygame.time.get_ticks()
enemies_alive = 0
max_towers = 4
TOWER_COST = 5000
boss_spawned = False
boss_15_spawned = False
boss_20_spawned = False

# MOVED TOWER POSITIONS TO CENTER AREA
tower_positions = [
    [SCREEN_WIDTH - 350, SCREEN_HEIGHT // 2 - 100],
    [SCREEN_WIDTH - 300, SCREEN_HEIGHT // 2 - 50],
    [SCREEN_WIDTH - 250, SCREEN_HEIGHT // 2],
    [SCREEN_WIDTH - 200, SCREEN_HEIGHT // 2 + 50],
]

# Enhanced Ally system variables
ALLY_COSTS = [100, 300, 500, 800]  # Balanced costs
ALLY_DAMAGE = [15, 25, 35, 50]  # Damage per attack
ALLY_ATTACK_RANGE = [80, 90, 100, 110]  # Attack range for each ally type
ALLY_ATTACK_SPEED = [1000, 900, 800, 700]  # Attack cooldown in ms

# MOVED ALLY SPAWN POSITIONS TO CENTER AREA
ally_spawn_positions = [
    [SCREEN_WIDTH - 400, SCREEN_HEIGHT // 2 - 100],
    [SCREEN_WIDTH - 380, SCREEN_HEIGHT // 2 - 50],
    [SCREEN_WIDTH - 360, SCREEN_HEIGHT // 2],
    [SCREEN_WIDTH - 340, SCREEN_HEIGHT // 2 + 50],
]

# NEW: Particle system for visual effects
particles = []
MAX_PARTICLES = 100  # Limit maximum particles

# NEW: Game balance improvements
INITIAL_MONEY = 1000  # Start with some money
MONEY_PER_KILL = 10   # Money earned per enemy kill
MONEY_PER_LEVEL = 500 # Bonus money per completed level

# load high score
if os.path.exists('score.txt'):
    with open('score.txt', 'r') as file:
        try:
            high_score = int(file.read().strip())
        except:
            high_score = 0

# INCREASED CASTLE SIZE - scale from 0.2 to 0.3
castle_img_100 = pygame.image.load('img/castle/castle_100.png').convert_alpha()
castle_img_50 = pygame.image.load('img/castle/castle_50.png').convert_alpha()
castle_img_25 = pygame.image.load('img/castle/castle_25.png').convert_alpha()

# tower
tower_img_100 = pygame.image.load('img/tower/tower_100.png').convert_alpha()
tower_img_50 = pygame.image.load('img/tower/tower_50.png').convert_alpha()
tower_img_25 = pygame.image.load('img/tower/tower_25.png').convert_alpha()

# bullet image
bullet_img = pygame.image.load('img/fballl.png').convert_alpha()
b_w = bullet_img.get_width()
b_h = bullet_img.get_height()
bullet_img = pygame.transform.scale(bullet_img, (int(b_w * 0.075), int(b_h * 0.075)))

# load enemies
enemy_animations = []
enemy_types = ['knight', 'goblin', 'purple_goblin', 'red_goblin']
enemy_health = [75, 100, 125, 150]
enemy_speeds = [0.6, 0.6, 0.6, 0.6]  # NEW: Different speeds for enemies
enemy_damage = [5, 5, 5, 5]    # NEW: Different damage for enemies

# NEW: Boss enemy properties
boss_health = 500
boss_speed = 0.7
boss_damage = 50
boss_attack_range = 30
boss_attack_speed = 2000  # ms between attacks

# NEW: Level 15 Boss properties
boss_15_health = 500  # Stronger boss for level 15
boss_15_speed = 0.6
boss_15_damage = 75
boss_15_attack_range = 30
boss_15_attack_speed = 1800

# NEW: Level 20 Boss properties (boss3)
boss3_health = 800  # Strongest boss
boss3_speed = 1.0
boss3_damage = 100
boss3_attack_range = 30
boss3_attack_speed = 1500

# Enhanced ally system - INCREASED ALLY SIZE
ally_animations = []
ally_types = ['knight', 'goblin', 'purple_goblin', 'red_goblin']
ally_health = [100, 120, 150, 200]  # Balanced health
ally_speeds = [1, 1.3, 1.1, 0.8]    # Different speeds
ally_names = ['Knight', 'Goblin', 'Purple Goblin', 'Red Goblin']

animation_types = ['walk', 'attack', 'death']
for enemy in enemy_types:
    animation_list = []
    for animation in animation_types:
        temp_list = []
        num_of_frames = 20
        for i in range(num_of_frames):
            img = pygame.image.load(f'img/enemies/{enemy}/{animation}/{i}.png').convert_alpha()
            e_w = img.get_width()
            e_h = img.get_height()
            # INCREASED ENEMY SIZE from 0.2 to 0.25
            img = pygame.transform.scale(img, (int(e_w * 0.4), int(e_h * 0.4)))
            temp_list.append(img)
        animation_list.append(temp_list)
    enemy_animations.append(animation_list)

# NEW: Load boss animations with correct frame counts
boss_animations = []
animation_types = ['walk', 'attack', 'death']
frame_counts = [8, 5, 5]  # 8 walk frames, 5 attack frames, 5 death frames

for i, animation in enumerate(animation_types):
    temp_list = []
    num_of_frames = frame_counts[i]
    for frame_num in range(num_of_frames):
        try:
            img = pygame.image.load(f'img/enemies/boss/{animation}/{frame_num}.png').convert_alpha()
            e_w = img.get_width()
            e_h = img.get_height()
            img = pygame.transform.scale(img, (int(e_w * 2), int(e_h * 2)))  # Boss is larger
            temp_list.append(img)
        except:
            # If frame doesn't exist, use the last available frame
            if temp_list:
                temp_list.append(temp_list[-1])
            else:
                # Create a placeholder if no frames are available
                placeholder = pygame.Surface((50, 50))
                placeholder.fill(PURPLE)
                temp_list.append(placeholder)
    boss_animations.append(temp_list)

# NEW: Load boss2 animations for level 15
boss2_animations = []
animation_types = ['walk', 'attack', 'death']
frame_counts = [8, 5, 5]  # Adjust if boss2 has different frame counts

for i, animation in enumerate(animation_types):
    temp_list = []
    num_of_frames = frame_counts[i]
    for frame_num in range(num_of_frames):
        try:
            # Use boss2 folder instead of boss
            img = pygame.image.load(f'img/enemies/boss2/{animation}/{frame_num}.png').convert_alpha()
            e_w = img.get_width()
            e_h = img.get_height()
            img = pygame.transform.scale(img, (int(e_w * 2), int(e_h * 2)))  # Boss is larger
            temp_list.append(img)
        except:
            # If frame doesn't exist, use the last available frame
            if temp_list:
                temp_list.append(temp_list[-1])
            else:
                # Create a placeholder if no frames are available
                placeholder = pygame.Surface((50, 50))
                placeholder.fill(RED)  # Different color for boss2
                temp_list.append(placeholder)
    boss2_animations.append(temp_list)

# NEW: Load boss3 animations for level 20
boss3_animations = []
animation_types = ['walk', 'attack', 'death']
frame_counts = [8, 5, 5]  # Adjust if boss3 has different frame counts

for i, animation in enumerate(animation_types):
    temp_list = []
    num_of_frames = frame_counts[i]
    for frame_num in range(num_of_frames):
        try:
            # Use boss3 folder instead of boss
            img = pygame.image.load(f'img/enemies/boss3/{animation}/{frame_num}.png').convert_alpha()
            e_w = img.get_width()
            e_h = img.get_height()
            img = pygame.transform.scale(img, (int(e_w * 2.2), int(e_h * 2.2)))  # Boss3 is even larger
            temp_list.append(img)
        except:
            # If frame doesn't exist, use the last available frame
            if temp_list:
                temp_list.append(temp_list[-1])
            else:
                # Create a placeholder if no frames are available
                placeholder = pygame.Surface((60, 60))
                placeholder.fill((255, 165, 0))  # Orange color for boss3
                temp_list.append(placeholder)
    boss3_animations.append(temp_list)

# Create ally animations (mirrored enemy animations) - INCREASED ALLY SIZE
for enemy in enemy_types:
    animation_list = []
    for animation in animation_types:
        temp_list = []
        num_of_frames = 20
        for i in range(num_of_frames):
            img = pygame.image.load(f'img/enemies/{enemy}/{animation}/{i}.png').convert_alpha()
            e_w = img.get_width()
            e_h = img.get_height()
            # INCREASED ALLY SIZE from 0.2 to 0.25
            img = pygame.transform.scale(img, (int(e_w * 0.4), int(e_h * 0.4)))
            img = pygame.transform.flip(img, True, False)
            temp_list.append(img)
        animation_list.append(temp_list)
    ally_animations.append(animation_list)

# button images
repair_img = pygame.image.load('img/repair.png').convert_alpha()
armour_img = pygame.image.load('img/armour.png').convert_alpha()

# Create pause button
def create_pause_button():
    button_surface = pygame.Surface((50, 50))
    button_surface.fill(DARK_GREY)
    pygame.draw.rect(button_surface, LIGHT_GREY, (2, 2, 46, 46))

    bar_width = 8
    bar_height = 20
    left_bar_x = 15
    right_bar_x = 27
    bar_y = 15

    pygame.draw.rect(button_surface, BLACK, (left_bar_x, bar_y, bar_width, bar_height))
    pygame.draw.rect(button_surface, BLACK, (right_bar_x, bar_y, bar_width, bar_height))

    return button_surface

pause_button_img = create_pause_button()

# Create sound/mute button image
def create_sound_button(muted=False):
    button_surface = pygame.Surface((50, 50), pygame.SRCALPHA)
    button_surface.fill(DARK_GREY)
    pygame.draw.rect(button_surface, LIGHT_GREY, (2, 2, 46, 46))

    # Draw a simple speaker icon
    # Speaker triangle
    speaker = [(12, 25), (22, 15), (22, 35)]
    pygame.draw.polygon(button_surface, BLACK, speaker)

    # Sound waves (or a cross when muted)
    if muted:
        pygame.draw.line(button_surface, RED, (30, 18), (40, 32), 3)
        pygame.draw.line(button_surface, RED, (40, 18), (30, 32), 3)
    else:
        pygame.draw.arc(button_surface, BLACK, (24, 12, 22, 26), 3.5, 5.0, 2)
        pygame.draw.arc(button_surface, BLACK, (28, 8, 26, 32), 3.5, 5.0, 2)

    return button_surface

# Enhanced ally button with more info
def create_ally_button(ally_type_index, cost):
    button_surface = pygame.Surface((80, 100))  # Larger for more info
    button_surface.fill(DARK_GREY)
    pygame.draw.rect(button_surface, LIGHT_GREY, (2, 2, 76, 96))
    
    # Use the first frame of walk animation as button icon
    ally_img = ally_animations[ally_type_index][0][0]
    ally_img = pygame.transform.scale(ally_img, (40, 40))
    button_surface.blit(ally_img, (20, 10))
    
    # Add cost text (larger for visibility)
    cost_text = pygame.font.SysFont('Futura', 20, bold=True).render(f"${cost}", True, GOLD)
    button_surface.blit(cost_text, (5, 52))
    
    # Add health indicator (larger for visibility)
    health_text = pygame.font.SysFont('Futura', 14, bold=True).render(f"HP:{ally_health[ally_type_index]}", True, RED)
    button_surface.blit(health_text, (2, 74))
    
    # Add damage indicator (larger for visibility)
    damage_text = pygame.font.SysFont('Futura', 14, bold=True).render(f"DMG:{ALLY_DAMAGE[ally_type_index]}", True, WHITE)
    button_surface.blit(damage_text, (35, 74))
    
    return button_surface

ally_button_images = []
for i, cost in enumerate(ALLY_COSTS):
    ally_button_images.append(create_ally_button(i, cost))
# Create hover variants for ally buttons
ally_button_hover_images = []
for img in ally_button_images:
    h = img.copy()
    pygame.draw.rect(h, LIGHT_GREY, (1,1,h.get_width()-2,h.get_height()-2), width=3, border_radius=8)
    ally_button_hover_images.append(h)

def create_menu_button(text, width=200, height=50):
    button_surface = pygame.Surface((width, height))
    button_surface.fill(DARK_GREY)
    pygame.draw.rect(button_surface, LIGHT_GREY, (2, 2, width - 4, height - 4))
    button_text = font_40.render(text, True, BLACK)
    text_rect = button_text.get_rect(center=(width // 2, height // 2))
    button_surface.blit(button_text, text_rect)
    return button_surface

play_button_img, play_button_hover = create_fancy_button_images("RESUME", width=220, height=56,
                                                             base_color=GOLD, accent_color=LIGHT_GREY,
                                                             text_color=BLACK, radius=10, font_obj=font_40)
restart_button_img, restart_button_hover = create_fancy_button_images("RESTART", width=220, height=56,
                                                                     base_color=GOLD, accent_color=LIGHT_GREY,
                                                                     text_color=BLACK, radius=10, font_obj=font_40)
exit_button_img, exit_button_hover = create_fancy_button_images("Exit", width=220, height=56,
                                                             base_color=GOLD, accent_color=LIGHT_GREY,
                                                             text_color=BLACK, radius=10, font_obj=font_40)

# NEW: Game Over screen buttons
retry_button_img, retry_button_hover = create_fancy_button_images("RETRY", width=220, height=56,
                                                                base_color=GREEN, accent_color=(100,255,100),
                                                                text_color=BLACK, radius=10, font_obj=font_40)
menu_button_img, menu_button_hover = create_fancy_button_images("MAIN MENU", width=220, height=56,
                                                              base_color=BLUE, accent_color=(100,100,255),
                                                              text_color=WHITE, radius=10, font_obj=font_40)
quit_game_button_img, quit_game_button_hover = create_fancy_button_images("QUIT GAME", width=220, height=56,
                                                                        base_color=RED, accent_color=(255,100,100),
                                                                        text_color=WHITE, radius=10, font_obj=font_40)

# NEW: Particle system for visual effects
class Particle:
    def __init__(self, x, y, color, velocity_x, velocity_y, radius, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.radius = radius
        self.lifetime = lifetime
        self.age = 0
        
    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.velocity_y += 0.1  # Gravity
        self.age += 1
        return self.age < self.lifetime
        
    def draw(self, screen):
        alpha = 255 * (1 - self.age / self.lifetime)
        color_with_alpha = (self.color[0], self.color[1], self.color[2], int(alpha))
        surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, color_with_alpha, (self.radius, self.radius), self.radius)
        screen.blit(surf, (int(self.x - self.radius), int(self.y - self.radius)))

def create_particles(x, y, color, count=5):
    # Limit particle creation to prevent lag
    if len(particles) >= MAX_PARTICLES:
        return
        
    for _ in range(min(count, MAX_PARTICLES - len(particles))):
        velocity_x = random.uniform(-2, 2)
        velocity_y = random.uniform(-3, -1)
        radius = random.randint(2, 5)
        lifetime = random.randint(20, 40)
        particles.append(Particle(x, y, color, velocity_x, velocity_y, radius, lifetime))

# NEW: Boss class
class Boss(pygame.sprite.Sprite):
    def __init__(self, health, animations, x, y, speed, damage, attack_range, attack_speed):
        super().__init__()
        self.health = health
        self.max_health = health
        self.animations = animations
        self.frame_index = 0
        self.action = 0  # 0: walk, 1: attack, 2: death
        self.update_time = pygame.time.get_ticks()
        self.move_counter = 0
        self.idling = False
        self.idling_counter = 0
        self.speed = speed
        self.damage = damage
        self.attack_range = attack_range
        self.attack_speed = attack_speed
        self.alive = True
        self.last_attack = pygame.time.get_ticks()
        
        # Safety: Clamp frame_index to available frames
        if self.frame_index >= len(self.animations[self.action]):
            self.frame_index = len(self.animations[self.action]) - 1 if len(self.animations[self.action]) > 0 else 0
        self.image = self.animations[self.action][self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Boss-specific properties
        self.is_boss = True
        self.boss_spawn_time = pygame.time.get_ticks()
        self.spawn_effect_active = True

    def update(self, screen, castle, bullet_group, ally_group=None):
        if game_paused:
            return
            
        # Handle spawn effect
        if self.spawn_effect_active:
            if pygame.time.get_ticks() - self.boss_spawn_time > 2000:
                self.spawn_effect_active = False
            else:
                if random.random() < 0.3:
                    create_particles(self.rect.centerx, self.rect.centery, PURPLE, 3)
                return

        # Check if boss is dead
        if self.health <= 0:
            if self.action != 2:
                self.action = 2
                self.frame_index = 0
                self.update_time = pygame.time.get_ticks()
                create_particles(self.rect.centerx, self.rect.centery, PURPLE, 20)
            
            ANIMATION_COOLDOWN = 150
            if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
                self.update_time = pygame.time.get_ticks()
                self.frame_index += 1
                if self.frame_index >= len(self.animations[self.action]):
                    self.frame_index = len(self.animations[self.action]) - 1
                    self.alive = False
                    self.kill()
                    castle.money += 2000
                    castle.score += 5000
                    create_particles(self.rect.centerx, self.rect.centery, GOLD, 30)
                    return
            
            # Safety: Clamp frame_index to available frames
            if self.frame_index >= len(self.animations[self.action]):
                self.frame_index = len(self.animations[self.action]) - 1 if len(self.animations[self.action]) > 0 else 0
            self.image = self.animations[self.action][self.frame_index]
            return

        # Boss prioritizes attacking nearby allies over castle
        attacking_ally = False
        
        # Check if there are any allies nearby to attack first (only if ally_group exists)
        if ally_group:
            for ally in ally_group:
                if hasattr(ally, 'alive') and ally.alive:
                    distance = math.sqrt((ally.rect.centerx - self.rect.centerx)**2 + 
                                       (ally.rect.centery - self.rect.centery)**2)
                    if distance < self.attack_range + 100:  # Extended range to prioritize allies
                        self.action = 1
                        if pygame.time.get_ticks() - self.last_attack > self.attack_speed:
                            ally.health -= self.damage
                            self.last_attack = pygame.time.get_ticks()
                            create_particles(ally.rect.centerx, ally.rect.centery, RED, 10)
                        attacking_ally = True
                        break
        
        # If no allies nearby, attack castle
        if not attacking_ally:
            can_attack = self.rect.right > castle.rect.left - self.attack_range
            if can_attack:
                self.action = 1
                if pygame.time.get_ticks() - self.last_attack > self.attack_speed:
                    castle.health -= self.damage
                    self.last_attack = pygame.time.get_ticks()
                    create_particles(castle.rect.left, castle.rect.centery, RED, 10)
            else:
                self.action = 0
                self.rect.x += self.speed

        if self.action == 0:
            ANIMATION_COOLDOWN = 150
        elif self.action == 1:
            ANIMATION_COOLDOWN = 200
        else:
            ANIMATION_COOLDOWN = 150
            
        if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1
            if self.frame_index >= len(self.animations[self.action]):
                self.frame_index = 0

        # Safety: Clamp frame_index to available frames
        if self.frame_index >= len(self.animations[self.action]):
            self.frame_index = len(self.animations[self.action]) - 1 if len(self.animations[self.action]) > 0 else 0
        self.image = self.animations[self.action][self.frame_index]

        for bullet in bullet_group:
            if pygame.sprite.collide_rect(self, bullet):
                self.health -= 25
                bullet.kill()
                create_particles(bullet.rect.centerx, bullet.rect.centery, RED, 3)
                if self.health <= 0:
                    break

    def draw_health_bar(self, screen):
        bar_width = 400
        bar_height = 30
        x = SCREEN_WIDTH // 2 - bar_width // 2
        y = 50
        
        pygame.draw.rect(screen, RED, (x, y, bar_width, bar_height))
        health_width = int((self.health / self.max_health) * bar_width)
        pygame.draw.rect(screen, GREEN, (x, y, health_width, bar_height))
        pygame.draw.rect(screen, BLACK, (x, y, bar_width, bar_height), 2)
        
        boss_text = font.render("BOSS", True, RED)
        screen.blit(boss_text, (x - 60, y + 5))

# function for outputting text
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))

# Enhanced health bars with borders
def draw_health_bar(surface, x, y, width, height, current, maximum, color):
    ratio = current / maximum
    pygame.draw.rect(surface, RED, (x, y, width, height))
    pygame.draw.rect(surface, color, (x, y, width * ratio, height))
    pygame.draw.rect(surface, BLACK, (x, y, width, height), 1)

def draw_enemy_health_bars(group):
    for e in group:
        if not hasattr(e, "rect") or not hasattr(e, "health"):
            continue
        if hasattr(e, "alive") and not e.alive:
            continue
        if hasattr(e, "is_boss") and e.is_boss:
            continue
        max_hp = getattr(e, "max_health", max(1, e.health))
        bar_w = e.rect.width
        bar_h = 6
        x = e.rect.x
        y = e.rect.y - 10
        draw_health_bar(screen, x, y, bar_w, bar_h, e.health, max_hp, GREEN)

def draw_ally_health_bars(group):
    for a in group:
        if not hasattr(a, "rect") or not hasattr(a, "health") or not a.alive:
            continue
        max_hp = getattr(a, "max_health", max(1, a.health))
        bar_w = a.rect.width
        bar_h = 6
        x = a.rect.x
        y = a.rect.y - 10
        draw_health_bar(screen, x, y, bar_w, bar_h, a.health, max_hp, BLUE)

# Enhanced status display with better layout
def show_info():
    pygame.draw.rect(screen, DARK_GREY, (0, 0, SCREEN_WIDTH, 40))
    
    draw_text(f'Money: ${castle.money}', font, GOLD, 10, 10)
    draw_text(f'Score: {castle.score}', font, WHITE, 200, 10)
    draw_text(f'High Score: {high_score}', font, WHITE, 350, 10)
    draw_text(f'Level: {level}', font, WHITE, SCREEN_WIDTH // 2 - 30, 10)
    draw_text(f'Health: {castle.health}/{castle.max_health}', font, GREEN, SCREEN_WIDTH - 230, 10)

# Enhanced reset function
def reset_game():
    global level, target_difficulty, level_difficulty, last_enemy, game_over, particles, boss_spawned, boss_15_spawned, boss_20_spawned
    game_over = False
    level = 1
    target_difficulty = 1000
    level_difficulty = 0
    last_enemy = pygame.time.get_ticks()
    enemy_group.empty()
    tower_group.empty()
    ally_group.empty()
    bullet_group.empty()
    boss_group.empty()
    particles.clear()
    boss_spawned = False
    boss_15_spawned = False
    boss_20_spawned = False
    castle.score = 0
    castle.health = 1000
    castle.max_health = castle.health
    castle.money = INITIAL_MONEY

def draw_pause_menu():
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(150)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    draw_text('GAME PAUSED', font_60, WHITE, SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 150)

    play_rect = pygame.Rect(SCREEN_WIDTH // 2 - play_button_img.get_width() // 2, SCREEN_HEIGHT // 2 - 75,
                             play_button_img.get_width(), play_button_img.get_height())
    restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - restart_button_img.get_width() // 2, SCREEN_HEIGHT // 2 - 15,
                               restart_button_img.get_width(), restart_button_img.get_height())
    exit_rect = pygame.Rect(SCREEN_WIDTH // 2 - exit_button_img.get_width() // 2, SCREEN_HEIGHT // 2 + 45,
                            exit_button_img.get_width(), exit_button_img.get_height())

    mpos = pygame.mouse.get_pos()
    screen.blit(play_button_hover if play_rect.collidepoint(mpos) else play_button_img, play_rect)
    screen.blit(restart_button_hover if restart_rect.collidepoint(mpos) else restart_button_img, restart_rect)
    screen.blit(exit_button_hover if exit_rect.collidepoint(mpos) else exit_button_img, exit_rect)

    return play_rect, restart_rect, exit_rect

# FIXED: Simplified Game Over screen with centered text
def draw_game_over():
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    
    container_width = 600
    container_height = 550
    container_x = (SCREEN_WIDTH - container_width) // 2
    container_y = (SCREEN_HEIGHT - container_height) // 2
    
    pygame.draw.rect(screen, (30, 30, 50), (container_x, container_y, container_width, container_height), border_radius=20)
    pygame.draw.rect(screen, RED, (container_x, container_y, container_width, container_height), 4, border_radius=20)
    
    # Game Over title - FIXED: centered properly
    game_over_text = font_60.render("GAME OVER", True, BLUE)
    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, container_y + 80))
    screen.blit(game_over_text, game_over_rect)
    
    # Stats - FIXED: centered properly
    stats_y = container_y + 150
    final_score_text = font_40.render(f"Final Score: {castle.score}", True, WHITE)
    final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y))
    screen.blit(final_score_text, final_score_rect)
    
    high_score_text = font_40.render(f"High Score: {high_score}", True, GOLD)
    high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 50))
    screen.blit(high_score_text, high_score_rect)
    
    level_text = font_40.render(f"Level Reached: {level}", True, WHITE)
    level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 100))
    screen.blit(level_text, level_rect)
    
    # Buttons - FIXED: properly centered
    button_y = container_y + 300
    button_spacing = 70
    
    retry_rect = pygame.Rect(SCREEN_WIDTH // 2 - retry_button_img.get_width() // 2, button_y, 
                            retry_button_img.get_width(), retry_button_img.get_height())
    menu_rect = pygame.Rect(SCREEN_WIDTH // 2 - menu_button_img.get_width() // 2, button_y + button_spacing, 
                           menu_button_img.get_width(), menu_button_img.get_height())
    quit_rect = pygame.Rect(SCREEN_WIDTH // 2 - quit_game_button_img.get_width() // 2, button_y + button_spacing * 2, 
                           quit_game_button_img.get_width(), quit_game_button_img.get_height())
    
    mouse_pos = pygame.mouse.get_pos()
    screen.blit(retry_button_hover if retry_rect.collidepoint(mouse_pos) else retry_button_img, retry_rect)
    screen.blit(menu_button_hover if menu_rect.collidepoint(mouse_pos) else menu_button_img, menu_rect)
    screen.blit(quit_game_button_hover if quit_rect.collidepoint(mouse_pos) else quit_game_button_img, quit_rect)
    
    return retry_rect, menu_rect, quit_rect

# Enhanced Ally class
class Ally(pygame.sprite.Sprite):
    def __init__(self, health, animations, x, y, speed, ally_type):
        super().__init__()
        self.health = health
        self.max_health = health
        self.animations = animations
        self.frame_index = 0
        self.action = 0
        self.update_time = pygame.time.get_ticks()
        self.move_counter = 0
        self.idling = False
        self.idling_counter = 0
        self.speed = speed
        self.alive = True
        self.last_attack = pygame.time.get_ticks()
        self.ally_type = ally_type
        self.damage = ALLY_DAMAGE[ally_type]
        self.attack_range = ALLY_ATTACK_RANGE[ally_type]
        self.attack_speed = ALLY_ATTACK_SPEED[ally_type]
        
        self.image = self.animations[self.action][self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def update(self, screen, enemy_group):
        if game_paused:
            return
            
        if self.health <= 0:
            if self.action != 2:
                self.action = 2
                self.frame_index = 0
                self.update_time = pygame.time.get_ticks()
                create_particles(self.rect.centerx, self.rect.centery, BLUE, 10)
            
            ANIMATION_COOLDOWN = 100
            if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
                self.update_time = pygame.time.get_ticks()
                self.frame_index += 1
                if self.frame_index >= len(self.animations[self.action]) - 1:
                    self.frame_index = len(self.animations[self.action]) - 1
                    self.alive = False
                    self.kill()
                    return
            
            self.image = self.animations[self.action][self.frame_index]
            return

        nearest_enemy = None
        min_distance = float('inf')
        
        for enemy in enemy_group:
            if hasattr(enemy, 'alive') and enemy.alive:
                distance = math.sqrt((enemy.rect.centerx - self.rect.centerx)**2 + 
                                   (enemy.rect.centery - self.rect.centery)**2)
                if distance < min_distance:
                    min_distance = distance
                    nearest_enemy = enemy

        if nearest_enemy and min_distance < self.attack_range:
            self.action = 1
            if nearest_enemy.rect.centerx > self.rect.centerx:
                self.image = pygame.transform.flip(self.animations[self.action][self.frame_index], True, False)
            else:
                self.image = self.animations[self.action][self.frame_index]
                
            if pygame.time.get_ticks() - self.last_attack > self.attack_speed:
                nearest_enemy.health -= self.damage
                self.last_attack = pygame.time.get_ticks()
                create_particles(nearest_enemy.rect.centerx, nearest_enemy.rect.centery, BLUE, 3)
        else:
            self.action = 0
            if nearest_enemy and min_distance < 300:
                if nearest_enemy.rect.centerx > self.rect.centerx:
                    self.rect.x += self.speed
                    self.image = pygame.transform.flip(self.animations[self.action][self.frame_index], True, False)
                elif nearest_enemy.rect.centerx < self.rect.centerx:
                    self.rect.x -= self.speed
                    self.image = self.animations[self.action][self.frame_index]
            else:
                if self.rect.x < SCREEN_WIDTH - 200:
                    self.rect.x += self.speed
                    self.image = pygame.transform.flip(self.animations[self.action][self.frame_index], True, False)
                elif self.rect.x > SCREEN_WIDTH - 150:
                    self.rect.x -= self.speed
                    self.image = self.animations[self.action][self.frame_index]

        if self.rect.right > SCREEN_WIDTH - 50:
            self.rect.right = SCREEN_WIDTH - 50
        elif self.rect.left < 50:
            self.rect.left = 50

        ANIMATION_COOLDOWN = 100
        if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1
            if self.frame_index >= len(self.animations[self.action]):
                self.frame_index = 0

        if self.action != 1:
            self.image = self.animations[self.action][self.frame_index]

# Enhanced castle class
class Castle():
    def __init__(self, image100, image50, image25, x, y, scale):
        self.health = 1000
        self.max_health = self.health
        self.fired = False
        self.money = INITIAL_MONEY
        self.score = 0
        width = image100.get_width()
        height = image100.get_height()
        self.image100 = pygame.transform.scale(image100, (int(width * scale), int(height * scale)))
        self.image50 = pygame.transform.scale(image50, (int(width * scale), int(height * scale)))
        self.image25 = pygame.transform.scale(image25, (int(width * scale), int(height * scale)))
        self.image = self.image100
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def shoot(self):
        if game_paused:
            return
        pos = pygame.mouse.get_pos()
        x_dist = pos[0] - self.rect.midleft[0]
        y_dist = -(pos[1] - self.rect.midleft[1])
        self.angle = math.degrees(math.atan2(y_dist, x_dist))
        if pygame.mouse.get_pressed()[0] and not self.fired and pos[1] > 70:
            self.fired = True
            bullet = Bullet(bullet_img, self.rect.midleft[0], self.rect.midleft[1], self.angle)
            bullet_group.add(bullet)
            bullet_sound.play()
        if not pygame.mouse.get_pressed()[0]:
            self.fired = False

    def draw(self):
        if self.health <= 250:
            self.image = self.image25
        elif self.health <= 500:
            self.image = self.image50
        else:
            self.image = self.image100
        screen.blit(self.image, self.rect)

    def repair(self):
        if self.money >= 1000 and self.health < self.max_health:
            self.health += 500
            if self.health > self.max_health:
                self.health = self.max_health
            self.money -= 1000
            repair_sound.play()
            create_particles(self.rect.centerx, self.rect.centery, GREEN, 15)
            return True
        return False

    def armour(self):
        if self.money >= 500:
            self.max_health += 250
            self.health += 250
            self.money -= 500
            repair_sound.play()
            create_particles(self.rect.centerx, self.rect.centery, GOLD, 15)
            return True
        return False

# Enhanced tower class
class Tower(pygame.sprite.Sprite):
    def __init__(self, image100, image50, image25, x, y, scale):
        super().__init__()
        self.got_target = False
        self.angle = 0
        self.last_shot = pygame.time.get_ticks()
        width = image100.get_width()
        height = image100.get_height()
        self.image100 = pygame.transform.scale(image100, (int(width * scale), int(height * scale)))
        self.image50 = pygame.transform.scale(image50, (int(width * scale), int(height * scale)))
        self.image25 = pygame.transform.scale(image25, (int(width * scale), int(height * scale)))
        self.image = self.image100
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.level = 1

    def update(self, enemy_group):
        if game_paused:
            return
        self.got_target = False
        target_enemy = None
        min_x = float('inf')
        
        for e in enemy_group:
            if getattr(e, "alive", True) and e.rect.x < min_x:
                target_enemy = e
                min_x = e.rect.x
                self.got_target = True
                
        if self.got_target and target_enemy:
            target_x, target_y = target_enemy.rect.midleft
            x_dist = target_x - self.rect.midleft[0]
            y_dist = -(target_y - self.rect.midleft[1])
            self.angle = math.degrees(math.atan2(y_dist, x_dist))
            shot_cooldown = 1000 - (self.level * 100)
            if pygame.time.get_ticks() - self.last_shot > shot_cooldown:
                self.last_shot = pygame.time.get_ticks()
                bullet = Bullet(bullet_img, self.rect.midleft[0], self.rect.midleft[1], self.angle)
                bullet_group.add(bullet)
                bullet_sound.play()

        if castle.health <= 250:
            self.image = self.image25
        elif castle.health <= 500:
            self.image = self.image50
        else:
            self.image = self.image100

# Enhanced bullet class
class Bullet(pygame.sprite.Sprite):
    def __init__(self, image, x, y, angle):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.angle = math.radians(angle)
        self.speed = 10
        self.dx = math.cos(self.angle) * self.speed
        self.dy = -(math.sin(self.angle) * self.speed)

    def update(self):
        if game_paused:
            return
        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()
        self.rect.x += self.dx
        self.rect.y += self.dy
        
        # Reduced particle creation frequency
        if random.random() < 0.1:  # Changed from 0.3 to 0.1
            create_particles(self.rect.centerx, self.rect.centery, (255, 165, 0), 1)

class Crosshair():
    def __init__(self, scale):
        image = pygame.image.load('img/crosshair.png').convert_alpha()
        width = image.get_width()
        height = image.get_height()
        self.image = pygame.transform.scale(image, (int(width * scale), int(height * scale)))
        self.rect = self.image.get_rect()

    def draw(self):
        mx, my = pygame.mouse.get_pos()
        self.rect.center = (mx, my)
        screen.blit(self.image, self.rect)

# NEW: Tooltip system
class Tooltip:
    def __init__(self):
        self.active = False
        self.text = ""
        self.x = 0
        self.y = 0
        
    def show(self, text, x, y):
        self.active = True
        self.text = text
        self.x = x
        self.y = y
        
    def hide(self):
        self.active = False
        
    def draw(self):
        if self.active:
            lines = self.text.split('\n')
            max_width = 0
            total_height = 0
            
            for line in lines:
                text_surface = font_20.render(line, True, WHITE)
                if text_surface.get_width() > max_width:
                    max_width = text_surface.get_width()
                total_height += text_surface.get_height() + 2
            
            tooltip_rect = pygame.Rect(self.x, self.y, max_width + 10, total_height + 10)
            pygame.draw.rect(screen, DARK_GREY, tooltip_rect)
            pygame.draw.rect(screen, LIGHT_GREY, tooltip_rect, 1)
            
            y_offset = 5
            for line in lines:
                text_surface = font_20.render(line, True, WHITE)
                screen.blit(text_surface, (self.x + 5, self.y + y_offset))
                y_offset += text_surface.get_height() + 2

tooltip = Tooltip()

# Initialize game objects
bg = pygame.image.load('img/bg.png').convert_alpha()
bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

pygame.display.set_caption('Cartoon Wars 2.0 - Enhanced')

# Reduced FPS for better performance
clock = pygame.time.Clock()
FPS = 40  # Reduced from 60 to 40

# Load sound effects
bullet_sound = pygame.mixer.Sound("music/flame.mp3")
bullet_sound.set_volume(0.2)

game_over_sound = pygame.mixer.Sound("music/gm.mp3")
game_over_sound.set_volume(0.2)

repair_sound = pygame.mixer.Sound("music/repair.mp3")
repair_sound.set_volume(0.5)

ally_spawn_sound = pygame.mixer.Sound("music/ally_spawn.mp3")
ally_spawn_sound.set_volume(0.5)

tower_build_sound = pygame.mixer.Sound("music/tower_build.mp3")
tower_build_sound.set_volume(0.5)

boss_spawn_sound = pygame.mixer.Sound("music/ally_spawn.mp3")
boss_spawn_sound.set_volume(0.5)

# Sound toggle state and images
is_muted = False
try:
    if os.path.exists('img/unmute.png') and os.path.exists('img/mute.png'):
        unmute_img = pygame.image.load('img/unmute.png').convert_alpha()
        mute_img = pygame.image.load('img/mute.png').convert_alpha()
        unmute_img = pygame.transform.scale(unmute_img, (50, 50))
        mute_img = pygame.transform.scale(mute_img, (50, 50))
    else:
        raise Exception("icons not found")
except:
    mute_img = create_sound_button(muted=True)
    unmute_img = create_sound_button(muted=False)

def set_muted(muted: bool):
    global is_muted
    is_muted = muted
    try:
        pygame.mixer.music.set_volume(0 if muted else 0.2)
    except:
        pass
    try:
        bullet_sound.set_volume(0 if muted else 0.2)
        game_over_sound.set_volume(0 if muted else 0.2)
        repair_sound.set_volume(0 if muted else 0.5)
        ally_spawn_sound.set_volume(0 if muted else 0.5)
        tower_build_sound.set_volume(0 if muted else 0.5)
        boss_spawn_sound.set_volume(0 if muted else 0.5)
    except:
        pass

castle = Castle(castle_img_100, castle_img_50, castle_img_25, SCREEN_WIDTH - 350, SCREEN_HEIGHT // 2 - 200, 0.5)
crosshair = Crosshair(0.025)

ally_buttons = []
for i in range(4):
    ally_buttons.append(button.Button(10 + i * 90, 50, ally_button_images[i], 1.0))

button_size = 56
button_gap = 15
right_edge = SCREEN_WIDTH - 20

repair_btn_img, repair_btn_hover = mk_icon_button(repair_img, size=56)
repair_button = button.Button(right_edge - (button_size + button_gap) * 5, 50, repair_btn_img, 1.0)

tower_btn_img, tower_btn_hover = mk_icon_button(tower_img_100, size=56)
tower_button = button.Button(right_edge - (button_size + button_gap) * 4, 50, tower_btn_img, 1.0)

armour_btn_img, armour_btn_hover = mk_icon_button(armour_img, size=56)
armour_button = button.Button(right_edge - (button_size + button_gap) * 3, 50, armour_btn_img, 1.0)

pause_btn_img, pause_btn_hover = mk_icon_button(pause_button_img, size=56)
pause_button = button.Button(right_edge - (button_size + button_gap) * 2, 50, pause_btn_img, 1.0)

sound_btn_img, sound_btn_hover = mk_icon_button(unmute_img, size=56)
sound_button = button.Button(right_edge - (button_size + button_gap), 50, sound_btn_img, 1.0)

# create groups
tower_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
enemy_group = pygame.sprite.Group()
ally_group = pygame.sprite.Group()
boss_group = pygame.sprite.Group()

# Music management
def load_menu_music():
    try:
        pygame.mixer.music.load('music/menu.mp3')
        pygame.mixer.music.set_volume(0 if is_muted else 0.3)
        pygame.mixer.music.play(-1)
        return True
    except:
        print("Menu music not found.")
        return False

def load_game_music():
    try:
        pygame.mixer.music.load('music/bg1.mp3')
        pygame.mixer.music.set_volume(0 if is_muted else 0.2)
        pygame.mixer.music.play(-1)
        return True
    except:
        print("Game music not found.")
        return False

# game loop
run = True
show_instructions = False

menu_music_loaded = load_menu_music()

while run:
    clock.tick(FPS)
    
    if game_state == MENU:
        # Draw either the main menu or the instructions screen before handling events
        if show_instructions:
            back_button = draw_instructions()
        else:
            start_button, instructions_button, quit_button = draw_main_menu()

        # Handle events once per frame and route clicks depending on which view is active
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # If instructions are visible, check the back button
                if show_instructions:
                    # Use the event position for reliable single-click detection
                    if back_button and back_button.rect.collidepoint(event.pos):
                        show_instructions = False
                else:
                    # Main menu button clicks (use rect collidepoint to avoid double-consuming the event)
                    if start_button.rect.collidepoint(event.pos):
                        game_state = PLAYING
                        load_game_music()
                        pygame.mouse.set_visible(False)
                    elif instructions_button.rect.collidepoint(event.pos):
                        show_instructions = True
                    elif quit_button.rect.collidepoint(event.pos):
                        run = False
    
    elif game_state == PLAYING:
        # Limit particle updates to prevent lag
        particles = [p for p in particles if p.update()]
        if len(particles) > MAX_PARTICLES:
            particles = particles[:MAX_PARTICLES]

        if game_paused:
            screen.blit(bg, (0, 0))
            castle.draw()
            tower_group.draw(screen)
            bullet_group.draw(screen)
            enemy_group.draw(screen)
            ally_group.draw(screen)
            boss_group.draw(screen)
            draw_enemy_health_bars(enemy_group)
            draw_ally_health_bars(ally_group)
            
            for p in particles:
                p.draw(screen)
                
            show_info()

            play_rect, restart_rect, exit_rect = draw_pause_menu()
            pygame.mouse.set_visible(True)

        elif not game_over:
            screen.blit(bg, (0, 0))
            castle.draw()
            castle.shoot()
            tower_group.draw(screen)
            tower_group.update(enemy_group)
            crosshair.draw()
            bullet_group.update()
            bullet_group.draw(screen)
            
            enemy_group.update(screen, castle, bullet_group)
            
            ally_group.update(screen, enemy_group)
            ally_group.draw(screen)
            
            boss_group.update(screen, castle, bullet_group, ally_group)
            boss_group.draw(screen)
            
            for boss in boss_group:
                boss.draw_health_bar(screen)
            
            draw_enemy_health_bars(enemy_group)
            draw_ally_health_bars(ally_group)
            
            for p in particles:
                p.draw(screen)
                
            show_info()
            
            tooltip.draw()

            pause_x = right_edge - (button_size + button_gap) * 2
            if pause_button.rect.collidepoint(pygame.mouse.get_pos()):
                pause_button.image = pause_btn_hover
                pause_button.rect = pause_button.image.get_rect()
                pause_button.rect.topleft = (pause_x, 50)
            else:
                pause_button.image = pause_btn_img
                pause_button.rect = pause_button.image.get_rect()
                pause_button.rect.topleft = (pause_x, 50)

            if pause_button.draw(screen):
                game_paused = True

            sound_x = right_edge - (button_size + button_gap)
            if sound_button.draw(screen):
                set_muted(not is_muted)
                base_icon = mute_img if is_muted else unmute_img
                sound_btn_img, sound_btn_hover = mk_icon_button(base_icon, size=56)
                sound_button.image = sound_btn_img
                sound_button.rect = sound_button.image.get_rect()
                sound_button.rect.topleft = (sound_x, 50)

            mouse_pos = pygame.mouse.get_pos()
            if pause_button.rect.collidepoint(mouse_pos):
                tooltip.show("Pause Game (ESC)", mouse_pos[0], mouse_pos[1] + 20)
            elif sound_button.rect.collidepoint(mouse_pos):
                tooltip.show("Mute / Unmute", mouse_pos[0], mouse_pos[1] + 20)
            else:
                tooltip.hide()

            repair_x = right_edge - (button_size + button_gap) * 5
            if repair_button.rect.collidepoint(mouse_pos):
                repair_button.image = repair_btn_hover
                repair_button.rect = repair_button.image.get_rect()
                repair_button.rect.topleft = (repair_x, 50)
            else:
                repair_button.image = repair_btn_img
                repair_button.rect = repair_button.image.get_rect()
                repair_button.rect.topleft = (repair_x, 50)

            if repair_button.draw(screen):
                if castle.repair():
                    create_particles(castle.rect.centerx, castle.rect.centery, GREEN, 20)

            if repair_button.rect.collidepoint(mouse_pos):
                tooltip.show("Repair Castle\nCost: $1000\n+500 Health", mouse_pos[0], mouse_pos[1] + 20)

            tower_x = right_edge - (button_size + button_gap) * 4
            if tower_button.rect.collidepoint(mouse_pos):
                tower_button.image = tower_btn_hover
                tower_button.rect = tower_button.image.get_rect()
                tower_button.rect.topleft = (tower_x, 50)
            else:
                tower_button.image = tower_btn_img
                tower_button.rect = tower_button.image.get_rect()
                tower_button.rect.topleft = (tower_x, 50)

            if tower_button.draw(screen):
                if castle.money >= TOWER_COST and len(tower_group) < max_towers:
                    tower = Tower(tower_img_100, tower_img_50, tower_img_25,
                                  tower_positions[len(tower_group)][0],
                                  tower_positions[len(tower_group)][1],
                                  0.2)
                    tower_group.add(tower)
                    castle.money -= TOWER_COST
                    tower_build_sound.play()
                    create_particles(tower.rect.centerx, tower.rect.centery, GOLD, 15)

            if tower_button.rect.collidepoint(mouse_pos):
                tooltip.show(f"Build Tower\nCost: ${TOWER_COST}\nAuto-attacks enemies", mouse_pos[0], mouse_pos[1] + 20)

            armour_x = right_edge - (button_size + button_gap) * 3
            if armour_button.rect.collidepoint(mouse_pos):
                armour_button.image = armour_btn_hover
                armour_button.rect = armour_button.image.get_rect()
                armour_button.rect.topleft = (armour_x, 50)
            else:
                armour_button.image = armour_btn_img
                armour_button.rect = armour_button.image.get_rect()
                armour_button.rect.topleft = (armour_x, 50)

            if armour_button.draw(screen):
                if castle.armour():
                    create_particles(castle.rect.centerx, castle.rect.centery, GOLD, 20)

            if armour_button.rect.collidepoint(mouse_pos):
                tooltip.show("Upgrade Armor\nCost: $500\n+250 Max Health", mouse_pos[0], mouse_pos[1] + 20)

            for i, ally_button in enumerate(ally_buttons):
                if ally_button.rect.collidepoint(mouse_pos):
                    ally_button.image = ally_button_hover_images[i]
                    ally_button.rect = ally_button.image.get_rect()
                    ally_button.rect.topleft = (10 + i * 90, 50)
                else:
                    ally_button.image = ally_button_images[i]
                    ally_button.rect = ally_button.image.get_rect()
                    ally_button.rect.topleft = (10 + i * 90, 50)

                if ally_button.draw(screen):
                    if castle.money >= ALLY_COSTS[i]:
                        # Spawn ally in front of the castle and keep it stationary so it defends the castle
                        # Place ally slightly left of the castle's left edge with random vertical position
                        offset_from_castle = 100
                        spawn_x = castle.rect.left - offset_from_castle
                        
                        # Randomly spawn at top, center, or bottom
                        vertical_positions = [
                            castle.rect.centery - 120,  # Top
                            castle.rect.centery,        # Center
                            castle.rect.centery + 120   # Bottom
                        ]
                        spawn_y = random.choice(vertical_positions)

                        # Use speed 0 so the ally stays in place (will still attack enemies within range)
                        ally = Ally(ally_health[i], ally_animations[i], spawn_x, spawn_y, 0, i)
                        # Ensure ally does not overlap the castle visually
                        ally.rect.right = castle.rect.left - 10
                        ally_group.add(ally)
                        castle.money -= ALLY_COSTS[i]
                        ally_spawn_sound.play()
                        create_particles(ally.rect.centerx, ally.rect.centery, BLUE, 10)
                        
                if ally_button.rect.collidepoint(mouse_pos):
                    tooltip.show(f"{ally_names[i]}\nCost: ${ALLY_COSTS[i]}\nHP: {ally_health[i]} DMG: {ALLY_DAMAGE[i]}", 
                                mouse_pos[0], mouse_pos[1] + 20)

            if level == 1 and not boss_spawned and len(boss_group) == 0:
                boss = Boss(boss_health, boss_animations, -200, SCREEN_HEIGHT // 2 - 100, 
                           boss_speed, boss_damage, boss_attack_range, boss_attack_speed)
                boss_group.add(boss)
                boss_spawned = True
                boss_spawn_sound.play()
                create_particles(boss.rect.centerx, boss.rect.centery, PURPLE, 50)
                
            if level == 2 and not boss_15_spawned and len(boss_group) == 0:
                boss = Boss(boss_15_health, boss2_animations, -200, SCREEN_HEIGHT // 2 - 100, 
                           boss_15_speed, boss_15_damage, boss_15_attack_range, boss_15_attack_speed)
                boss_group.add(boss)
                boss_15_spawned = True
                boss_spawn_sound.play()
                create_particles(boss.rect.centerx, boss.rect.centery, RED, 70)

            if level == 3 and not boss_20_spawned and len(boss_group) == 0:
                boss = Boss(boss3_health, boss3_animations, -100, SCREEN_HEIGHT // 2 - 100, 
                           boss3_speed, boss3_damage, boss3_attack_range, boss3_attack_speed)
                boss_group.add(boss)
                boss_20_spawned = True
                boss_spawn_sound.play()
                create_particles(boss.rect.centerx, boss.rect.centery, (255, 165, 0), 90)

            if level_difficulty < target_difficulty and level not in [10, 15, 20]:
                if pygame.time.get_ticks() - last_enemy > ENEMY_TIMER:
                    max_enemy_type = min(len(enemy_types) - 1, level // 2)
                    e = random.randint(0, max_enemy_type)
                    
                    for line in [SCREEN_HEIGHT - 150, SCREEN_HEIGHT - 100]:
                        enemy = Enemy(enemy_health[e], enemy_animations[e], -100, line, enemy_speeds[e])
                        enemy.enemy_type_index = e
                        enemy_group.add(enemy)
                    
                    last_enemy = pygame.time.get_ticks()
                    level_difficulty += enemy_health[e] * 2

            # Optimized collision detection: enemies prioritize allies
            for enemy in enemy_group:
                if hasattr(enemy, 'alive') and enemy.alive:
                    enemy_type_index = getattr(enemy, 'enemy_type_index', 0)
                    attacked_ally = False
                    
                    # PRIORITY: Check collision with allies first
                    for ally in ally_group:
                        if hasattr(ally, 'alive') and ally.alive:
                            distance = math.sqrt((enemy.rect.centerx - ally.rect.centerx)**2 + 
                                            (enemy.rect.centery - ally.rect.centery)**2)
                            if distance < 80:  # Increased range to prioritize allies
                                if hasattr(enemy, 'last_attack_ally'):
                                    if pygame.time.get_ticks() - enemy.last_attack_ally > 1000:
                                        ally.health -= enemy_damage[enemy_type_index]
                                        enemy.last_attack_ally = pygame.time.get_ticks()
                                        create_particles(ally.rect.centerx, ally.rect.centery, RED, 3)
                                else:
                                    enemy.last_attack_ally = pygame.time.get_ticks()
                                    ally.health -= enemy_damage[enemy_type_index]
                                    create_particles(ally.rect.centerx, ally.rect.centery, RED, 3)
                                attacked_ally = True
                                break  # Stop checking other allies once attacking one
                    
                    # SECONDARY: Only attack castle if no allies are nearby
                    if not attacked_ally and enemy.rect.right > castle.rect.left - 50:
                        if hasattr(enemy, 'last_attack_castle'):
                            if pygame.time.get_ticks() - enemy.last_attack_castle > 1500:
                                castle.health -= enemy_damage[enemy_type_index]
                                enemy.last_attack_castle = pygame.time.get_ticks()
                                create_particles(castle.rect.left, castle.rect.centery, RED, 5)
                        else:
                            enemy.last_attack_castle = pygame.time.get_ticks()
                            castle.health -= enemy_damage[enemy_type_index]
                            create_particles(castle.rect.left, castle.rect.centery, RED, 5)

            if level_difficulty >= target_difficulty or (level in [10, 15, 20] and len(boss_group) == 0 and (boss_spawned or boss_15_spawned or boss_20_spawned)):
                enemies_alive = 0
                for e in enemy_group:
                    if getattr(e, "alive", False):
                        enemies_alive += 1
                if enemies_alive == 0 and not next_level:
                    next_level = True
                    level_reset_time = pygame.time.get_ticks()
                    castle.money += MONEY_PER_LEVEL
                    castle.score += level * 100
                    if level == 10:
                        castle.money += 2000
                        castle.score += 5000
                    elif level == 15:
                        castle.money += 4000
                        castle.score += 10000
                    elif level == 20:
                        castle.money += 6000
                        castle.score += 15000

            if next_level:
                draw_text('LEVEL COMPLETE!', font_60, WHITE, SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 - 50)
                bonus_text = f'Bonus: ${MONEY_PER_LEVEL}'
                if level == 10:
                    bonus_text = f'Bonus: ${MONEY_PER_LEVEL + 2000}'
                elif level == 15:
                    bonus_text = f'Bonus: ${MONEY_PER_LEVEL + 4000}'
                elif level == 20:
                    bonus_text = f'Bonus: ${MONEY_PER_LEVEL + 6000}'
                draw_text(bonus_text, font_40, GOLD, SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 20)
                if castle.score > high_score:
                    high_score = castle.score
                    with open('score.txt', 'w') as file:
                        file.write(str(high_score))
                if pygame.time.get_ticks() - level_reset_time > 2000:
                    next_level = False
                    level += 1
                    last_enemy = pygame.time.get_ticks()
                    target_difficulty *= DIFFICULTY_MULTIPLIER
                    level_difficulty = 0
                    enemy_group.empty()
                    if level == 11:
                        boss_spawned = False
                    if level == 16:
                        boss_15_spawned = False
                    if level == 21:
                        boss_20_spawned = False

            if castle.health <= 0 and not game_over:
                game_over = True
                game_over_sound.play()
                game_state = GAME_OVER

    elif game_state == GAME_OVER:
        screen.blit(bg, (0, 0))
        castle.draw()
        tower_group.draw(screen)
        bullet_group.draw(screen)
        enemy_group.draw(screen)
        ally_group.draw(screen)
        boss_group.draw(screen)
        draw_enemy_health_bars(enemy_group)
        draw_ally_health_bars(ally_group)
        
        for p in particles:
            p.draw(screen)
            
        show_info()
        
        retry_rect, menu_rect, quit_rect = draw_game_over()
        pygame.mouse.set_visible(True)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and not game_over and game_state == PLAYING:
                game_paused = not game_paused
                if game_paused:
                    pygame.mouse.set_visible(True)
                else:
                    pygame.mouse.set_visible(False)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_paused:
                mouse_pos = pygame.mouse.get_pos()
                if 'play_rect' in locals() and play_rect.collidepoint(mouse_pos):
                    game_paused = False
                    pygame.mouse.set_visible(False)
                elif 'restart_rect' in locals() and restart_rect.collidepoint(mouse_pos):
                    reset_game()
                    game_paused = False
                    pygame.mouse.set_visible(False)
                elif 'exit_rect' in locals() and exit_rect.collidepoint(mouse_pos):
                    game_state = MENU
                    game_paused = False
                    pygame.mouse.set_visible(True)
                    load_menu_music()
            elif game_state == GAME_OVER:
                mouse_pos = pygame.mouse.get_pos()
                if 'retry_rect' in locals() and retry_rect.collidepoint(mouse_pos):
                    reset_game()
                    game_state = PLAYING
                    pygame.mouse.set_visible(False)
                    load_game_music()
                elif 'menu_rect' in locals() and menu_rect.collidepoint(mouse_pos):
                    reset_game()
                    game_state = MENU
                    pygame.mouse.set_visible(True)
                    load_menu_music()
                elif 'quit_rect' in locals() and quit_rect.collidepoint(mouse_pos):
                    run = False

    pygame.display.update()
                     
pygame.quit()