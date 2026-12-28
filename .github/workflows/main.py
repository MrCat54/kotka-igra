import os
import pygame
import random
import math
import sys
import traceback


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

pygame.init()
try:
    pygame.mixer.init()
    SOUND_ENABLED = True
except Exception:
    SOUND_ENABLED = False

screen = pygame.display.set_mode((800, 400), pygame.SCALED | pygame.FULLSCREEN)
if sys.platform == "android" or "ANDROID_ARGUMENT" in os.environ:
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
else:
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)

pygame.display.set_caption("Моята Котка Игра")
clock = pygame.time.Clock()

SKY_TOP = (72, 165, 235)
SKY_BOTTOM = (195, 235, 255)
SUN_CORE = (255, 245, 175)
SUN_GLOW = (255, 225, 100)
MOUNTAIN_FAR = (135, 175, 210)
MOUNTAIN_NEAR = (105, 155, 175)
CLOUD_WHITE = (250, 253, 255)
CLOUD_SHADOW = (215, 228, 242)

GRASS_LIGHT = (75, 210, 75)
GRASS_GREEN = (45, 175, 50)
GRASS_DARK = (25, 120, 30)
DIRT_LIGHT = (155, 102, 52)
DIRT_BROWN = (128, 80, 38)
DIRT_DARK = (92, 55, 24)

HOLE_DARK = (38, 20, 8)
HOLE_INNER = (22, 10, 4)
ABYSS_BLACK = (12, 12, 18)
POOP_BROWN = (101, 67, 33)
POOP_DARK = (70, 45, 20)

WHITE = (255, 255, 255)
BLACK = (18, 20, 26)
ORANGE = (255, 145, 15)
FISH_FIN = (225, 75, 0)
GREEN_FISH = (50, 245, 70)
GREEN_FISH_FIN = (15, 165, 35)
GREEN = (35, 215, 75)
RED = (230, 45, 45)
YELLOW = (255, 220, 40)
GOLD = (255, 200, 25)
SIGN_POST = (90, 60, 30)
DUST_COLOR = (230, 220, 198)

class DummySound:
    def play(self): pass
    def stop(self): pass
    def set_volume(self, v): pass
    def get_length(self): return 1.0

if SOUND_ENABLED:
    try:
        jump_sound = pygame.mixer.Sound("pretzl-rubberballbouncing-251948.mp3")
        bark_sound = pygame.mixer.Sound("dragon-studio-dog-bark-382732.mp3")
        cat_hit_sound = pygame.mixer.Sound("cat_hit.mp3")
        jump_sound.set_volume(0.6)
        bark_sound.set_volume(0.7)
        cat_hit_sound.set_volume(0.8)
        pygame.mixer.music.load("bitstream-sprint.mp3")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except Exception:
        SOUND_ENABLED = False
        jump_sound = bark_sound = cat_hit_sound = DummySound()
else:
    jump_sound = bark_sound = cat_hit_sound = DummySound()

MUSIC_DELAY_EVENT = pygame.USEREVENT + 1

def play_music_loop():
    if SOUND_ENABLED:
        try:
            pygame.mixer.music.play(-1)
        except Exception:
            pass

def stop_music_loop():
    if SOUND_ENABLED:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

cat_walking = pygame.image.load("cat1.png (1) (1).png").convert_alpha()
cat_jumping = pygame.image.load("cat1.png").convert_alpha()
cat_fat = pygame.image.load("cat1.png (2) (1).png").convert_alpha()
marvin_cat_img = pygame.image.load("Marvin_Cat.png").convert_alpha()
dog_img = pygame.image.load("banjamin.png").convert_alpha()
play_btn_img = pygame.image.load("play_btn.png").convert_alpha()

cat_walking = pygame.transform.scale(cat_walking, (90, 90))
cat_jumping = pygame.transform.scale(cat_jumping, (90, 90))
cat_fat = pygame.transform.scale(cat_fat, (100, 90))
marvin_cat_img = pygame.transform.scale(marvin_cat_img, (150, 150))
dog_img = pygame.transform.scale(dog_img, (80, 95))
dog_guard_img = pygame.transform.flip(dog_img, True, False)

dog_alpha_img = pygame.transform.scale(dog_img, (100, 118)).copy()
dog_alpha_img.fill((255, 135, 135, 255), special_flags=pygame.BLEND_RGBA_MULT)

dog_yellow_img = pygame.transform.scale(dog_img, (92, 109)).copy()
dog_yellow_img.fill((255, 235, 80, 255), special_flags=pygame.BLEND_RGBA_MULT)

play_btn_img = pygame.transform.scale(play_btn_img, (160, 160))

SKY_SURFACE = pygame.Surface((WIDTH, 310))
for y in range(310):
    ratio = y / 310.0
    r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
    g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
    b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
    pygame.draw.line(SKY_SURFACE, (r, g, b), (0, y), (WIDTH, y))

sun_x, sun_y = 690, 68
for radius, alpha in [(55, 35), (40, 65), (28, 120)]:
    s_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(s_surf, (*SUN_GLOW, alpha), (radius, radius), radius)
    SKY_SURFACE.blit(s_surf, (sun_x - radius, sun_y - radius))
pygame.draw.circle(SKY_SURFACE, SUN_CORE, (sun_x, sun_y), 20)

SURFACE_Y = 310
GROUND_Y = 328
DOG_GROUND_Y = SURFACE_Y + 8
CAT_START_X = 130
FLY_HEIGHT_Y = 185
MIN_HOLE_DISTANCE = 520

play_btn_rect = play_btn_img.get_rect(center=(400, 200))
cat_rect = cat_walking.get_rect(bottomleft=(CAT_START_X, GROUND_Y))

btn_shift_rect = pygame.Rect(22, HEIGHT - 76, 120, 56)
btn_jump_rect = pygame.Rect(WIDTH - 142, HEIGHT - 76, 120, 56)
touch_shift = False
active_shift_fingers = set()

dogs = []
holes = []
ground_piles = []
fart_clouds = []
slam_effects = []
run_dust = []
clouds = [[120, 48, 85], [380, 75, 105], [640, 42, 75], [860, 65, 95]]

ground_pebbles = [[random.randint(0, WIDTH), random.randint(SURFACE_Y + 22, HEIGHT - 10), random.randint(4, 9)] for _ in range(28)]
grass_tufts = [[x, random.choice([0, 1])] for x in range(0, WIDTH + 40, 32)]
mountain_offset = 0.0
hill_offset = 0.0

next_spawn_x = WIDTH + 150
spawns_count = 0

gravity = 0
is_jumping = False
jumps_used = 0
falling_into_abyss = False
crushed_by_alpha = False
active_hole = None
hole_enter_time = 0
game_speed = 7.5
MAX_SPEED = 15.5
screen_shake = 0

score = 0.0
dogs_passed = 0
jumps_since_meal = 0
fish_in_window = 0
total_fish_eaten = 0
is_fat = False
last_was_bottomless = False
last_was_alpha = False
last_was_yellow = False

guard_blocks_left = 0
guard_rect = dog_guard_img.get_rect(bottomleft=(CAT_START_X + 100, DOG_GROUND_Y))

is_flying_fart = False
fart_end_time = 0

is_riding_megacat = False
megacat_end_time = 0

no_spawn_until = 0

def get_font(size):
    try:
        return pygame.font.SysFont("DejaVu Sans,Arial", size, bold=True)
    except Exception:
        return pygame.font.Font(None, size + 6)

font_big = get_font(28)
font_med = get_font(19)
font_small = get_font(15)
font_sign = get_font(18)
game_state = "MENU"
game_over_reason = ""

HIGHSCORE_FILE = os.path.join(os.environ.get("ANDROID_PRIVATE", BASE_DIR), "highscore.txt")

try:
    with open(HIGHSCORE_FILE, "r") as f:
        high_score = int(f.read().strip())
except Exception:
    high_score = 0

def save_high_score():
    global high_score
    current_int_score = int(score)
    if current_int_score > high_score:
        high_score = current_int_score
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                f.write(str(high_score))
        except Exception:
            pass

def add_jump_hunger():
    global jumps_since_meal, game_state, game_over_reason
    if not is_flying_fart and not is_riding_megacat:
        jumps_since_meal += 1
        if jumps_since_meal >= 10:
            game_state = "GAME_OVER"
            game_over_reason = "Котката остана без енергия от скачане (глад)!"
            play_music_loop()
            save_high_score()

def trigger_jump():
    global active_hole, gravity, is_jumping, jumps_used
    if game_state == "PLAYING" and not falling_into_abyss and not crushed_by_alpha and not is_flying_fart and not is_riding_megacat:
        if active_hole is not None:
            active_hole = None
            gravity = -10 if is_fat else -24
            is_jumping = True
            jumps_used = 1
            jump_sound.play()
            add_jump_hunger()
        else:
            max_jumps = 2 if score >= 2000 else 1
            if not is_jumping:
                gravity = -6 if is_fat else -21
                is_jumping = True
                jumps_used = 1
                jump_sound.play()
                add_jump_hunger()
            elif jumps_used < max_jumps:
                gravity = -6 if is_fat else -19
                jumps_used += 1
                jump_sound.play()

def reset_game():
    global game_state, active_hole, falling_into_abyss, crushed_by_alpha, next_spawn_x, spawns_count
    global cat_rect, gravity, is_jumping, jumps_used, score, dogs_passed, game_speed, jumps_since_meal
    global fish_in_window, total_fish_eaten, is_fat, last_was_bottomless, last_was_alpha, last_was_yellow
    global guard_blocks_left, is_flying_fart, is_riding_megacat, no_spawn_until, screen_shake, touch_shift
    game_state = "PLAYING"
    pygame.time.set_timer(MUSIC_DELAY_EVENT, 0)
    cat_hit_sound.stop()
    stop_music_loop()
    dogs.clear()
    holes.clear()
    ground_piles.clear()
    fart_clouds.clear()
    slam_effects.clear()
    run_dust.clear()
    active_hole = None
    falling_into_abyss = False
    crushed_by_alpha = False
    next_spawn_x = WIDTH + 150
    spawns_count = 0
    cat_rect = cat_walking.get_rect(bottomleft=(CAT_START_X, GROUND_Y))
    gravity = 0
    is_jumping = False
    jumps_used = 0
    score = 0.0
    dogs_passed = 0
    game_speed = 7.5
    jumps_since_meal = 0
    fish_in_window = 0
    total_fish_eaten = 0
    is_fat = False
    last_was_bottomless = False
    last_was_alpha = False
    last_was_yellow = False
    guard_blocks_left = 0
    is_flying_fart = False
    is_riding_megacat = False
    no_spawn_until = 0
    screen_shake = 0
    touch_shift = False
    active_shift_fingers.clear()
def draw_environment(ox=0, oy=0):
    screen.blit(SKY_SURFACE, (ox, oy))

    for i in range(-1, 5):
        mx = int(i * 260 - (mountain_offset % 260)) + ox
        pts = [(mx, SURFACE_Y), (mx + 130, SURFACE_Y - 105), (mx + 260, SURFACE_Y)]
        pygame.draw.polygon(screen, MOUNTAIN_FAR, pts)
        snow_pts = [(mx + 130, SURFACE_Y - 105), (mx + 102, SURFACE_Y - 82), (mx + 130, SURFACE_Y - 75), (mx + 158, SURFACE_Y - 82)]
        pygame.draw.polygon(screen, CLOUD_WHITE, snow_pts)

    for i in range(-1, 6):
        hx = int(i * 220 - (hill_offset % 220)) + ox
        pygame.draw.ellipse(screen, MOUNTAIN_NEAR, (hx - 30, SURFACE_Y - 48, 280, 96))

    for c in clouds:
        cx, cy, cw = int(c[0]) + ox, int(c[1]) + oy, int(c[2])
        pygame.draw.ellipse(screen, CLOUD_SHADOW, (cx, cy + 5, cw, 28))
        pygame.draw.ellipse(screen, CLOUD_WHITE, (cx, cy, cw, 28))
        pygame.draw.ellipse(screen, CLOUD_WHITE, (cx + int(cw * 0.2), cy - 13, int(cw * 0.6), 30))
        pygame.draw.ellipse(screen, CLOUD_WHITE, (cx + int(cw * 0.45), cy - 7, int(cw * 0.45), 24))

    pygame.draw.rect(screen, DIRT_BROWN, (ox, SURFACE_Y + oy, WIDTH, HEIGHT - SURFACE_Y))
    pygame.draw.rect(screen, DIRT_LIGHT, (ox, SURFACE_Y + 14 + oy, WIDTH, 16))
    pygame.draw.rect(screen, DIRT_DARK, (ox, SURFACE_Y + 52 + oy, WIDTH, HEIGHT - SURFACE_Y - 52))

    for pb in ground_pebbles:
        pygame.draw.ellipse(screen, DIRT_DARK, (int(pb[0]) + ox, int(pb[1]) + oy, pb[2] + 3, pb[2]))
        pygame.draw.ellipse(screen, DIRT_LIGHT, (int(pb[0]) + ox + 1, int(pb[1]) + oy + 1, pb[2], pb[2] - 2))

    pygame.draw.rect(screen, GRASS_GREEN, (ox, SURFACE_Y + oy, WIDTH, 15))
    pygame.draw.rect(screen, GRASS_LIGHT, (ox, SURFACE_Y + oy, WIDTH, 5))
    pygame.draw.line(screen, GRASS_DARK, (ox, SURFACE_Y + oy), (WIDTH + ox, SURFACE_Y + oy), 2)
    pygame.draw.line(screen, GRASS_DARK, (ox, SURFACE_Y + 15 + oy), (WIDTH + ox, SURFACE_Y + 15 + oy), 2)

    for gt in grass_tufts:
        gx = int(gt[0]) + ox
        gy = SURFACE_Y + oy
        pygame.draw.line(screen, GRASS_DARK, (gx, gy), (gx - 4, gy - 6), 2)
        pygame.draw.line(screen, GRASS_GREEN, (gx + 3, gy), (gx + 5, gy - 7), 2)
        if gt[1] == 1:
            pygame.draw.circle(screen, YELLOW, (gx + 5, gy - 8), 3)
            pygame.draw.circle(screen, WHITE, (gx + 5, gy - 8), 1)

def draw_ground_shadow(center_x, width, y_pos=SURFACE_Y + 6):
    shadow_surf = pygame.Surface((width, 14), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow_surf, (0, 0, 0, 75), (0, 0, width, 14))
    screen.blit(shadow_surf, (int(center_x - width // 2), int(y_pos - 7)))

def draw_megacat_acrobat(c_rect, ticks):
    mega_center_x = c_rect.centerx + 35
    mega_bottom_y = GROUND_Y + 8

    draw_ground_shadow(mega_center_x, 145)

    mega_rect = marvin_cat_img.get_rect(midbottom=(mega_center_x, mega_bottom_y))
    screen.blit(marvin_cat_img, mega_rect)

    rider_cat = pygame.transform.scale(cat_walking, (68, 68))
    rider_rect = rider_cat.get_rect(midbottom=(mega_center_x, mega_rect.top + 18))
    screen.blit(rider_cat, rider_rect)

def draw_warning_sign(hole_left_x):
    sign_x = hole_left_x - 65
    pygame.draw.rect(screen, (60, 38, 18), (sign_x - 4, SURFACE_Y - 40, 8, 40), border_radius=2)
    pygame.draw.rect(screen, SIGN_POST, (sign_x - 2, SURFACE_Y - 40, 4, 40))
    
    top_pt = (sign_x, SURFACE_Y - 72)
    left_pt = (sign_x - 20, SURFACE_Y - 37)
    right_pt = (sign_x + 20, SURFACE_Y - 37)
    
    pygame.draw.polygon(screen, (255, 230, 230), [top_pt, left_pt, right_pt])
    pygame.draw.polygon(screen, RED, [top_pt, left_pt, right_pt], 4)
    
    excl_surf = font_sign.render("!", True, RED)
    screen.blit(excl_surf, excl_surf.get_rect(center=(sign_x, SURFACE_Y - 49)))

def spawn_slam_effect(x, y, big=False):
    global screen_shake
    screen_shake = 10 if big else 6
    ring_r = 24 if big else 14
    dust_count = 24 if big else 14
    slam_effects.append({"type": "ring", "x": x, "y": y, "r": ring_r, "alpha": 250})
    for _ in range(dust_count):
        slam_effects.append({
            "type": "dust",
            "x": x + random.randint(-35, 35),
            "y": y - random.randint(2, 18),
            "vx": random.uniform(-6.0 if big else -4.5, 6.0 if big else 4.5),
            "vy": random.uniform(-6.5 if big else -4.5, -1.2),
            "r": random.randint(8, 18) if big else random.randint(6, 14),
            "alpha": 240
        })

while True:
    current_time = pygame.time.get_ticks()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == MUSIC_DELAY_EVENT:
            pygame.time.set_timer(MUSIC_DELAY_EVENT, 0)
            if game_state == "GAME_OVER":
                play_music_loop()

        if event.type == pygame.FINGERDOWN:
            fx, fy = int(event.x * WIDTH), int(event.y * HEIGHT)
            if game_state == "MENU":
                if play_btn_rect.collidepoint((fx, fy)):
                    game_state = "PLAYING"
                    stop_music_loop()
            elif game_state == "PLAYING":
                if btn_shift_rect.collidepoint((fx, fy)) or fx < WIDTH // 2:
                    active_shift_fingers.add(event.finger_id)
                else:
                    trigger_jump()
            elif game_state == "GAME_OVER":
                reset_game()

        if event.type == pygame.FINGERUP:
            active_shift_fingers.discard(event.finger_id)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "MENU":
                if play_btn_rect.collidepoint(event.pos):
                    game_state = "PLAYING"
                    stop_music_loop()
            elif game_state == "PLAYING":
                if btn_shift_rect.collidepoint(event.pos) or event.pos[0] < WIDTH // 2:
                    touch_shift = True
                else:
                    trigger_jump()
            elif game_state == "GAME_OVER":
                reset_game()

        if event.type == pygame.MOUSEBUTTONUP:
            touch_shift = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

            if game_state == "PLAYING":
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    trigger_jump()
            
            elif game_state == "GAME_OVER":
                if event.key == pygame.K_SPACE:
                    reset_game()

    keys = pygame.key.get_pressed()
    shift_pressed = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or touch_shift or (len(active_shift_fingers) > 0)

    shake_ox = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
    shake_oy = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
    if screen_shake > 0:
        screen_shake -= 1

    if game_state == "PLAYING" and active_hole is None and not falling_into_abyss and not crushed_by_alpha:
        mountain_offset += game_speed * 0.12
        hill_offset += game_speed * 0.32
        for c in clouds:
            c[0] -= game_speed * 0.18
            if c[0] + c[2] < 0:
                c[0] = WIDTH + random.randint(20, 100)
                c[1] = random.randint(30, 95)
        for pb in ground_pebbles:
            pb[0] -= game_speed
            if pb[0] < -15:
                pb[0] = WIDTH + random.randint(10, 50)
        for gt in grass_tufts:
            gt[0] -= game_speed
            if gt[0] < -20:
                gt[0] = WIDTH + 20
    
    draw_environment(shake_ox, shake_oy)

    if game_state == "MENU":
        draw_ground_shadow(CAT_START_X + 45, 76)
        screen.blit(cat_walking, cat_rect)

        pulse = int(math.sin(current_time * 0.006) * 5)
        scaled_btn = pygame.transform.smoothscale(play_btn_img, (160 + pulse, 160 + pulse))
        screen.blit(scaled_btn, scaled_btn.get_rect(center=(400, 205)))

        banner = pygame.Surface((420, 74), pygame.SRCALPHA)
        pygame.draw.rect(banner, (20, 30, 48, 195), (0, 0, 420, 74), border_radius=16)
        pygame.draw.rect(banner, GOLD, (0, 0, 420, 74), 3, border_radius=16)
        screen.blit(banner, (190, 28))

        title_txt = font_big.render("МОЯТА КОТКА ИГРА", True, GOLD)
        record_text = font_med.render(f"Най-добър рекорд: {high_score:06d}", True, WHITE)
        screen.blit(title_txt, title_txt.get_rect(center=(400, 50)))
        screen.blit(record_text, record_text.get_rect(center=(400, 82)))
        
        esc_text = font_small.render("SPACE / Докосни бутона за старт", True, BLACK)
        screen.blit(esc_text, esc_text.get_rect(center=(400, 365)))

    elif game_state == "PLAYING":
        if active_hole is None and not falling_into_abyss and not crushed_by_alpha:
            score += game_speed * 0.35

        if is_riding_megacat and current_time >= megacat_end_time:
            is_riding_megacat = False
            dogs.clear()
            holes.clear()
            no_spawn_until = current_time + 2000
            next_spawn_x = WIDTH + 120
            jump_sound.play()

        if is_flying_fart and current_time >= fart_end_time:
            danger_below = False
            for d in dogs:
                if not d["smashed"] and not d["knocked_down"] and not d["is_friend"]:
                    if d["rect"].right > cat_rect.left - 30:
                        danger_below = True
                        break
            
            for h in holes:
                if h["bottomless"] and not h["filled"]:
                    if h["rect"].right > cat_rect.left - 30:
                        danger_below = True
                        break

            if not danger_below:
                is_flying_fart = False
                is_jumping = True
                jumps_used = 2
                gravity = 0
                no_spawn_until = current_time + 2000
                next_spawn_x = WIDTH + 100

        if not falling_into_abyss and not crushed_by_alpha and current_time >= no_spawn_until:
            next_spawn_x -= game_speed
            if next_spawn_x <= WIDTH:
                spawns_count += 1
                
                if dogs_passed < 8:
                    pack_size = random.choice([1, 2])
                else:
                    pack_size = random.choice([1, 2, 2, 3])
                
                is_friend = False
                is_jumper = False
                is_alpha = False
                is_yellow = False
                
                if score >= 15000 and not is_riding_megacat and not last_was_yellow and random.random() < 0.10:
                    pack_size = 1
                    is_yellow = True
                    last_was_yellow = True
                    last_was_alpha = False
                elif spawns_count % 7 == 0 and guard_blocks_left == 0 and dogs_passed >= 3:
                    pack_size = 1
                    is_friend = True
                    last_was_alpha = False
                    last_was_yellow = False
                elif dogs_passed >= 5 and not last_was_alpha and random.random() < 0.22:
                    pack_size = 1
                    is_alpha = True
                    last_was_alpha = True
                    last_was_yellow = False
                else:
                    last_was_alpha = False
                    last_was_yellow = False
                    if pack_size == 1:
                        if score > 30000:
                            jumper_chance = 0.30
                        elif score > 10000:
                            jumper_chance = 0.20
                        else:
                            jumper_chance = 0.10
                            
                        if random.random() < jumper_chance:
                            is_jumper = True
                    
                for i in range(pack_size):
                    if is_yellow:
                        img_to_use = dog_yellow_img
                    elif is_alpha:
                        img_to_use = dog_alpha_img
                    else:
                        img_to_use = dog_img
                        
                    new_dog = img_to_use.get_rect(bottomleft=(WIDTH + (i * 55), DOG_GROUND_Y))
                    dogs.append({
                        "rect": new_dog,
                        "pack_id": spawns_count,
                        "barked": False,
                        "attacking_hole": False,
                        "vy": 0,
                        "angle": 0,
                        "is_jumper": is_jumper,
                        "has_jumped": False,
                        "is_friend": is_friend,
                        "is_alpha": is_alpha,
                        "is_yellow": is_yellow,
                        "smashed": False,
                        "knocked_down": False,
                        "slam_played": False
                    })
                
                min_safe_gap = int(game_speed * 68)
                max_gap = min_safe_gap + 320
                gap = random.randint(min_safe_gap, max_gap)
                
                if active_hole is None:
                    is_bottomless = (
                        dogs_passed >= 10
                        and jumps_since_meal < 6
                        and not is_fat
                        and not last_was_bottomless
                        and random.random() < 0.15
                    )
                    
                    if is_bottomless:
                        last_was_bottomless = True
                        hole_w = 100
                        hole_x = WIDTH + (pack_size * 55) + (gap // 2) - (hole_w // 2)
                        if holes and hole_x - holes[-1]["rect"].right < MIN_HOLE_DISTANCE:
                            hole_x = holes[-1]["rect"].right + MIN_HOLE_DISTANCE
                        hole_rect = pygame.Rect(hole_x, SURFACE_Y, hole_w, HEIGHT - SURFACE_Y)
                        holes.append({"rect": hole_rect, "eaten": True, "bottomless": True, "is_green": False, "filled": False})
                    else:
                        last_was_bottomless = False
                        hole_x = WIDTH + (pack_size * 55) + (gap // 2) - 62
                        if holes and hole_x - holes[-1]["rect"].right < MIN_HOLE_DISTANCE:
                            hole_x = holes[-1]["rect"].right + MIN_HOLE_DISTANCE
                        hole_rect = pygame.Rect(hole_x, SURFACE_Y, 125, 88)
                        
                        make_green = (score >= 5000 and not is_flying_fart and not is_riding_megacat and not is_fat and random.random() < 0.12)
                        holes.append({"rect": hole_rect, "eaten": False, "bottomless": False, "is_green": make_green, "filled": False})
                
                last_hole_end = holes[-1]["rect"].right if holes else WIDTH
                next_spawn_x = max(WIDTH + (pack_size * 55) + gap, last_hole_end + 220)

        for h in holes[:]:
            if active_hole is None and not falling_into_abyss and not crushed_by_alpha:
                h["rect"].x -= game_speed
            
            if h["bottomless"] and not h["filled"]:
                draw_warning_sign(h["rect"].left)

            if h["filled"]:
                pygame.draw.rect(screen, POOP_BROWN, h["rect"], border_bottom_left_radius=16, border_bottom_right_radius=16)
                pygame.draw.rect(screen, POOP_DARK, h["rect"], 3, border_bottom_left_radius=16, border_bottom_right_radius=16)
                pygame.draw.ellipse(screen, POOP_BROWN, (h["rect"].centerx - 32, SURFACE_Y - 10, 64, 22))
                pygame.draw.ellipse(screen, POOP_DARK, (h["rect"].centerx - 22, SURFACE_Y - 17, 44, 18))
            
            elif h["bottomless"]:
                pygame.draw.rect(screen, ABYSS_BLACK, h["rect"])
                pygame.draw.line(screen, RED, h["rect"].topleft, h["rect"].bottomleft, 3)
                pygame.draw.line(screen, RED, h["rect"].topright, h["rect"].bottomright, 3)
                
                if is_fat and not is_jumping and not falling_into_abyss and not crushed_by_alpha and not is_flying_fart and not is_riding_megacat and shift_pressed:
                    if cat_rect.centerx >= h["rect"].left - 15 and cat_rect.centerx <= h["rect"].right + 15:
                        h["filled"] = True
                        h["bottomless"] = False
                        is_fat = False
                        fish_in_window = 0
                        old_bottomleft = cat_rect.bottomleft
                        cat_rect = cat_walking.get_rect(bottomleft=old_bottomleft)
                        jump_sound.play()
                
                if not h["filled"] and not is_jumping and not falling_into_abyss and not crushed_by_alpha and not is_flying_fart and not is_riding_megacat:
                    if cat_rect.centerx >= h["rect"].left + 15 and cat_rect.centerx <= h["rect"].right - 15:
                        falling_into_abyss = True
                        gravity = 4
            
            else:
                pygame.draw.rect(screen, HOLE_DARK, h["rect"], border_bottom_left_radius=18, border_bottom_right_radius=18)
                inner_rect = h["rect"].inflate(-14, -10)
                pygame.draw.rect(screen, HOLE_INNER, inner_rect, border_bottom_left_radius=14, border_bottom_right_radius=14)
                pygame.draw.rect(screen, DIRT_DARK, h["rect"], 3, border_bottom_left_radius=18, border_bottom_right_radius=18)
                pygame.draw.ellipse(screen, DIRT_LIGHT, (h["rect"].left - 8, SURFACE_Y - 4, 24, 10))
                pygame.draw.ellipse(screen, DIRT_LIGHT, (h["rect"].right - 16, SURFACE_Y - 4, 24, 10))
                
                if not h["eaten"]:
                    fish_bob = int(math.sin(current_time * 0.008 + h["rect"].x * 0.05) * 3)
                    tail_wag = int(math.sin(current_time * 0.02) * 3)
                    fx, fy = h["rect"].centerx, h["rect"].bottom - 18 + fish_bob
                    
                    if h["is_green"]:
                        glow = pygame.Surface((64, 44), pygame.SRCALPHA)
                        pygame.draw.ellipse(glow, (50, 255, 80, 75), (0, 0, 64, 44))
                        screen.blit(glow, (fx - 32, fy - 22))
                    
                    body_col = GREEN_FISH if h["is_green"] else ORANGE
                    fin_col = GREEN_FISH_FIN if h["is_green"] else FISH_FIN
                    
                    pygame.draw.polygon(screen, fin_col, [(fx + 10, fy), (fx + 24, fy - 9 + tail_wag), (fx + 24, fy + 9 + tail_wag)])
                    pygame.draw.ellipse(screen, body_col, (fx - 16, fy - 9, 30, 18))
                    pygame.draw.circle(screen, WHITE, (fx - 8, fy - 2), 4)
                    pygame.draw.circle(screen, BLACK, (fx - 9, fy - 2), 2)

                if active_hole is None and not is_jumping and not falling_into_abyss and not crushed_by_alpha and not is_flying_fart and not is_riding_megacat and shift_pressed:
                    if cat_rect.centerx >= h["rect"].left and cat_rect.centerx <= h["rect"].right:
                        if is_fat:
                            h["filled"] = True
                            h["eaten"] = True
                            is_fat = False
                            fish_in_window = 0
                            old_bottomleft = cat_rect.bottomleft
                            cat_rect = cat_walking.get_rect(bottomleft=old_bottomleft)
                            jump_sound.play()
                        else:
                            active_hole = h
                            hole_enter_time = current_time
                            gravity = 0
                            jumps_used = 0
                            
                            offset_x = -18 if guard_blocks_left > 0 else 0
                            cat_rect.centerx = h["rect"].centerx + offset_x
                            cat_rect.bottom = h["rect"].bottom - 2
                            
                            if not h["eaten"]:
                                h["eaten"] = True
                                jumps_since_meal = 0
                                total_fish_eaten += 1
                                
                                if h["is_green"]:
                                    active_hole = None
                                    is_flying_fart = True
                                    fart_end_time = current_time + 10000
                                    jump_sound.play()
                                else:
                                    fish_in_window += 1
                                    if fish_in_window > 3 and not is_fat:
                                        is_fat = True
                                        old_center = cat_rect.center
                                        cat_rect = cat_fat.get_rect(center=old_center)
                                        cat_rect.bottom = h["rect"].bottom - 2

            if h["rect"].right < 0 and active_hole != h:
                holes.remove(h)

        if is_fat and active_hole is None and not is_jumping and not falling_into_abyss and not crushed_by_alpha and not is_flying_fart and not is_riding_megacat and shift_pressed:
            ground_piles.append([cat_rect.left - 15, SURFACE_Y])
            is_fat = False
            fish_in_window = 0
            old_bottomleft = cat_rect.bottomleft
            cat_rect = cat_walking.get_rect(bottomleft=old_bottomleft)
            jump_sound.play()

        for gp in ground_piles[:]:
            if active_hole is None and not falling_into_abyss and not crushed_by_alpha:
                gp[0] -= game_speed
            
            px, py = int(gp[0]), int(gp[1])
            pygame.draw.ellipse(screen, POOP_BROWN, (px - 22, py - 10, 44, 14))
            pygame.draw.ellipse(screen, POOP_DARK, (px - 22, py - 10, 44, 14), 2)
            pygame.draw.ellipse(screen, POOP_BROWN, (px - 15, py - 18, 30, 12))
            pygame.draw.ellipse(screen, POOP_DARK, (px - 15, py - 18, 30, 12), 2)
            pygame.draw.ellipse(screen, POOP_BROWN, (px - 8, py - 24, 16, 10))
            
            if px + 30 < 0:
                ground_piles.remove(gp)

        time_in_hole = 0
        run_bob = 0
        if is_riding_megacat:
            cat_rect.bottom = GROUND_Y
            gravity = 0
            is_jumping = False
            draw_megacat_acrobat(cat_rect, current_time)

        elif is_flying_fart:
            target_y = FLY_HEIGHT_Y + int(math.sin(current_time * 0.008) * 8)
            cat_rect.bottom += (target_y - cat_rect.bottom) * 0.2
            is_jumping = True
            
            puff_x = cat_rect.left + 15
            puff_y = cat_rect.bottom - 25 + random.randint(-8, 8)
            fart_clouds.append([puff_x, puff_y, random.randint(14, 22), 180])

        elif crushed_by_alpha:
            cat_rect.y += 22
            if cat_rect.bottom >= GROUND_Y + 35:
                cat_rect.bottom = GROUND_Y + 35
                game_state = "GAME_OVER"
                game_over_reason = "Голямото червено куче те хвана и те помила в земята! Прескачай го изцяло!"
                delay_ms = int(cat_hit_sound.get_length() * 1000)
                pygame.time.set_timer(MUSIC_DELAY_EVENT, delay_ms)
                save_high_score()

        elif falling_into_abyss:
            gravity += 1.0
            cat_rect.y += gravity
            if cat_rect.top > HEIGHT:
                game_state = "GAME_OVER"
                game_over_reason = "Падна в бездънна пропаст! Прескачай черните дупки!"
                cat_hit_sound.play()
                delay_ms = int(cat_hit_sound.get_length() * 1000)
                pygame.time.set_timer(MUSIC_DELAY_EVENT, delay_ms)
                save_high_score()
        elif active_hole is not None:
            offset_x = -18 if guard_blocks_left > 0 else 0
            cat_rect.centerx = active_hole["rect"].centerx + offset_x
            cat_rect.bottom = active_hole["rect"].bottom - 2
            
            time_in_hole = current_time - hole_enter_time
            
            bar_width = 100
            remaining_ratio = max(0, 1 - (time_in_hole / 2000))
            bar_color = RED if time_in_hole >= 2000 else GREEN
            pygame.draw.rect(screen, BLACK, (active_hole["rect"].centerx - 52, SURFACE_Y - 24, bar_width + 4, 14), border_radius=6)
            if remaining_ratio > 0:
                pygame.draw.rect(screen, bar_color, (active_hole["rect"].centerx - 50, SURFACE_Y - 22, int(bar_width * remaining_ratio), 10), border_radius=4)
            else:
                pygame.draw.rect(screen, RED, (active_hole["rect"].centerx - 50, SURFACE_Y - 22, bar_width, 10), border_radius=4)
        else:
            gravity += 0.85
            cat_rect.y += gravity
            if cat_rect.bottom >= GROUND_Y:
                cat_rect.bottom = GROUND_Y
                is_jumping = False
                jumps_used = 0
                run_bob = int(abs(math.sin(current_time * 0.018)) * 4)
                if random.random() < 0.35:
                    run_dust.append([cat_rect.left + 20, SURFACE_Y + 2, random.uniform(-2.5, -1.0), random.uniform(-1.5, -0.3), random.randint(4, 7), 160])

        for rd in run_dust[:]:
            rd[0] += rd[2] - game_speed * 0.5
            rd[1] += rd[3]
            rd[5] -= 10
            if rd[5] <= 0:
                run_dust.remove(rd)
            else:
                ds = pygame.Surface((rd[4] * 2, rd[4] * 2), pygame.SRCALPHA)
                pygame.draw.circle(ds, (*DUST_COLOR, rd[5]), (rd[4], rd[4]), rd[4])
                screen.blit(ds, (int(rd[0]), int(rd[1])))

        for fc in fart_clouds[:]:
            fc[0] -= game_speed * 0.9
            fc[1] += random.uniform(-0.5, 1.2)
            fc[2] += 0.6
            fc[3] -= 5
            
            if fc[3] <= 0:
                fart_clouds.remove(fc)
            else:
                r = int(fc[2])
                puff_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(puff_surf, (60, 220, 60, int(fc[3])), (r, r), r)
                screen.blit(puff_surf, (int(fc[0] - r), int(fc[1] - r)))

        if not is_riding_megacat:
            if active_hole is None and not falling_into_abyss:
                sh_w = max(30, 76 - int((GROUND_Y - cat_rect.bottom) * 0.35))
                draw_ground_shadow(cat_rect.centerx, sh_w)

            if crushed_by_alpha:
                squashed_cat = pygame.transform.scale(cat_jumping, (110, 45))
                screen.blit(squashed_cat, (cat_rect.x - 10, SURFACE_Y - 30))
            elif is_fat:
                screen.blit(cat_fat, (cat_rect.x, cat_rect.y - run_bob))
            elif is_jumping or falling_into_abyss or is_flying_fart:
                screen.blit(cat_jumping, cat_rect)
            else:
                screen.blit(cat_walking, (cat_rect.x, cat_rect.y - run_bob))

        if guard_blocks_left > 0 and not falling_into_abyss and not crushed_by_alpha and not is_riding_megacat:
            if active_hole is not None:
                guard_rect.centerx = active_hole["rect"].centerx + 22
                guard_rect.bottom = active_hole["rect"].bottom - 2
            elif is_flying_fart:
                guard_rect.left = cat_rect.right + 15
                guard_rect.bottom = DOG_GROUND_Y
            else:
                guard_rect.left = cat_rect.right + 15
                guard_rect.bottom = cat_rect.bottom + 8
                draw_ground_shadow(guard_rect.centerx, 64)
                
            screen.blit(dog_guard_img, guard_rect)
            
            g_dot_x = guard_rect.centerx + 8
            g_dot_y = guard_rect.top + 12
            pygame.draw.circle(screen, BLACK, (g_dot_x, g_dot_y), 8)
            pygame.draw.circle(screen, GREEN, (g_dot_x, g_dot_y), 6)

        for d in dogs[:]:
            d_rect = d["rect"]
            if d["is_yellow"]:
                cur_dog_img = dog_yellow_img
            elif d["is_alpha"]:
                cur_dog_img = dog_alpha_img
            else:
                cur_dog_img = dog_img
            
            if d["knocked_down"]:
                if not falling_into_abyss and not crushed_by_alpha:
                    d_rect.x -= game_speed
                d["vy"] += 1.4
                d_rect.y += d["vy"]
                if d["angle"] < 90:
                    d["angle"] = min(90, d["angle"] + 18)
                
                if d_rect.bottom >= DOG_GROUND_Y + 12:
                    d_rect.bottom = DOG_GROUND_Y + 12
                    d["vy"] = 0
                    if not d["slam_played"]:
                        d["slam_played"] = True
                        spawn_slam_effect(d_rect.centerx, SURFACE_Y)
                        cat_hit_sound.play()

                fallen_dog = pygame.transform.rotate(cur_dog_img, d["angle"])
                fallen_rect = fallen_dog.get_rect(midbottom=(d_rect.centerx, d_rect.bottom))
                screen.blit(fallen_dog, fallen_rect)

                for s_idx in range(3):
                    ang = current_time * 0.01 + s_idx * 2.1
                    sx = d_rect.centerx + int(math.cos(ang) * 24)
                    sy = d_rect.top + 15 + int(math.sin(ang) * 8)
                    pygame.draw.circle(screen, YELLOW, (sx, sy), 4)
                    pygame.draw.circle(screen, BLACK, (sx, sy), 4, 1)

                if d_rect.right < -60:
                    dogs.remove(d)
                continue

            if d["smashed"]:
                d_rect.x += 18
                d["vy"] += 0.85
                d_rect.y += d["vy"]
                d["angle"] -= 28
                
                rotated_dog = pygame.transform.rotate(cur_dog_img, d["angle"])
                rotated_rect = rotated_dog.get_rect(center=d_rect.center)
                screen.blit(rotated_dog, rotated_rect)
                
                if d_rect.top > HEIGHT or d_rect.left > WIDTH:
                    dogs.remove(d)
                continue

            if d["attacking_hole"]:
                d["vy"] += 0.9
                d_rect.y += d["vy"]
                if d["angle"] < 360:
                    d["angle"] += 15
                if active_hole is not None:
                    d_rect.centerx += (active_hole["rect"].centerx - d_rect.centerx) * 0.15
                
                rotated_dog = pygame.transform.rotate(cur_dog_img, d["angle"])
                rotated_rect = rotated_dog.get_rect(center=d_rect.center)
                screen.blit(rotated_dog, rotated_rect)
                
                if d_rect.bottom >= cat_rect.top + 25:
                    if guard_blocks_left > 0:
                        d["attacking_hole"] = False
                        d["smashed"] = True
                        d["vy"] = -22
                        guard_blocks_left -= 1
                        bark_sound.play()
                        dogs_passed += 1
                        score += 500
                        if dogs_passed % 10 == 0:
                            fish_in_window = 0
                        continue
                    else:
                        game_state = "GAME_OVER"
                        game_over_reason = "Седя над 2 секунди в дупката и кучето скочи при теб!"
                        cat_hit_sound.play()
                        delay_ms = int(cat_hit_sound.get_length() * 1000)
                        pygame.time.set_timer(MUSIC_DELAY_EVENT, delay_ms)
                        save_high_score()
                continue

            if not falling_into_abyss and not crushed_by_alpha:
                d_rect.x -= game_speed
            
            if d["is_jumper"]:
                trigger_distance = int(game_speed * 22)
                distance_to_cat = d_rect.centerx - cat_rect.centerx
                
                if not d["has_jumped"] and active_hole is None and not falling_into_abyss and 0 < distance_to_cat <= trigger_distance:
                    d["vy"] = -21
                    d["has_jumped"] = True
                    bark_sound.play()
                
                if d["has_jumped"]:
                    d["vy"] += 0.85
                    d_rect.y += d["vy"]
                    if d_rect.bottom >= DOG_GROUND_Y:
                        d_rect.bottom = DOG_GROUND_Y
                        d["vy"] = 0

            draw_ground_shadow(d_rect.centerx, 82 if (d["is_alpha"] or d["is_yellow"]) else 64)
            screen.blit(cur_dog_img, d_rect)

            if d["is_yellow"]:
                dot_x = d_rect.centerx - 8
                dot_y = d_rect.top + 12
                pygame.draw.circle(screen, BLACK, (dot_x, dot_y), 9)
                pygame.draw.circle(screen, YELLOW, (dot_x, dot_y), 7)
            elif d["is_friend"]:
                dot_x = d_rect.centerx - 8
                dot_y = d_rect.top + 12
                pygame.draw.circle(screen, BLACK, (dot_x, dot_y), 8)
                pygame.draw.circle(screen, GREEN, (dot_x, dot_y), 6)
            elif d["is_jumper"]:
                dot_x = d_rect.centerx - 8
                dot_y = d_rect.top + 12
                pygame.draw.circle(screen, BLACK, (dot_x, dot_y), 8)
                pygame.draw.circle(screen, RED, (dot_x, dot_y), 6)

            if is_riding_megacat:
                mega_hitbox = pygame.Rect(cat_rect.left - 15, SURFACE_Y - 190, 205, 200)
                if mega_hitbox.colliderect(d_rect):
                    d["smashed"] = True
                    d["vy"] = random.uniform(-34, -24)
                    d_rect.x += 25
                    spawn_slam_effect(d_rect.centerx, SURFACE_Y, big=True)
                    spawn_slam_effect(d_rect.centerx + 20, SURFACE_Y - 35, big=True)
                    for _ in range(14):
                        slam_effects.append({
                            "type": "dust",
                            "x": d_rect.centerx + random.randint(-25, 25),
                            "y": d_rect.centery + random.randint(-25, 25),
                            "vx": random.uniform(4.0, 14.0),
                            "vy": random.uniform(-12.0, -3.0),
                            "r": random.randint(6, 13),
                            "alpha": 255
                        })
                    bark_sound.play()
                    cat_hit_sound.play()
                    dogs_passed += 1
                    score += 500
                    if dogs_passed % 10 == 0:
                        fish_in_window = 0
                    continue

            if guard_blocks_left > 0 and not d["is_friend"] and not d["is_yellow"] and active_hole is None and not falling_into_abyss and not crushed_by_alpha and not is_riding_megacat:
                if guard_rect.colliderect(d_rect.inflate(-10, -10)):
                    d["smashed"] = True
                    d["vy"] = -17
                    guard_blocks_left -= 1
                    bark_sound.play()
                    dogs_passed += 1
                    score += 500
                    if dogs_passed % 10 == 0:
                        fish_in_window = 0
                    continue

            if active_hole is not None and time_in_hole > 2000:
                if abs(d_rect.centerx - active_hole["rect"].centerx) < 55:
                    d["attacking_hole"] = True
                    d["vy"] = -16
                    bark_sound.play()
                    continue

            if not d["is_jumper"] and not d["is_friend"] and not d["barked"] and cat_rect.bottom < d_rect.top:
                if abs(cat_rect.centerx - d_rect.centerx) < 40:
                    bark_sound.play()
                    d["barked"] = True

            if active_hole is None and not falling_into_abyss and not crushed_by_alpha and not is_riding_megacat:
                if d["is_yellow"] and cat_rect.inflate(-10, -10).colliderect(d_rect.inflate(-10, -10)):
                    dogs.remove(d)
                    is_riding_megacat = True
                    megacat_end_time = current_time + 10000
                    gravity = 0
                    is_jumping = False
                    jumps_used = 0
                    spawn_slam_effect(cat_rect.centerx + 40, SURFACE_Y, big=True)
                    jump_sound.play()
                    bark_sound.play()
                    dogs_passed += 1
                    score += 500
                    if dogs_passed % 10 == 0:
                        fish_in_window = 0
                    continue

                if not d["is_friend"] and not d["is_yellow"] and not is_flying_fart and gravity > 0:
                    head_zone = pygame.Rect(d_rect.left - 5, d_rect.top - 10, d_rect.width + 10, 44)
                    if cat_rect.colliderect(head_zone) and cat_rect.bottom <= d_rect.top + 40:
                        if d["is_alpha"]:
                            crushed_by_alpha = True
                            cat_rect.centerx = d_rect.centerx
                            spawn_slam_effect(d_rect.centerx, SURFACE_Y, big=True)
                            bark_sound.play()
                            cat_hit_sound.play()
                            continue
                        else:
                            target_pack = d["pack_id"]
                            knocked_count = 0
                            for ally in dogs:
                                if ally["pack_id"] == target_pack and not ally["knocked_down"] and not ally["smashed"]:
                                    ally["knocked_down"] = True
                                    ally["vy"] = 12
                                    knocked_count += 1
                            
                            gravity = -19 if not is_fat else -12
                            is_jumping = True
                            jumps_used = 1
                            jump_sound.play()
                            bark_sound.play()
                            dogs_passed += knocked_count
                            score += 300 * knocked_count
                            if dogs_passed % 10 == 0:
                                fish_in_window = 0
                            continue

                if cat_rect.inflate(-20, -20).colliderect(d_rect.inflate(-20, -20)):
                    if is_flying_fart and d["is_jumper"]:
                        d["smashed"] = True
                        d["vy"] = -19
                        bark_sound.play()
                        dogs_passed += 1
                        score += 500
                        if dogs_passed % 10 == 0:
                            fish_in_window = 0
                        continue
                    elif d["is_friend"]:
                        dogs.remove(d)
                        guard_blocks_left = 8
                        bark_sound.play()
                        continue
                    elif not is_flying_fart:
                        game_state = "GAME_OVER"
                        game_over_reason = "Хвана те куче!"
                        cat_hit_sound.play()
                        delay_ms = int(cat_hit_sound.get_length() * 1000)
                        pygame.time.set_timer(MUSIC_DELAY_EVENT, delay_ms)
                        save_high_score()

            if d_rect.right < 0:
                dogs.remove(d)
                if not d["is_friend"]:
                    dogs_passed += 1
                    if game_speed < MAX_SPEED:
                        game_speed += 0.2
                    if dogs_passed % 10 == 0:
                        fish_in_window = 0

        for ef in slam_effects[:]:
            if active_hole is None and not falling_into_abyss and not crushed_by_alpha:
                ef["x"] -= game_speed
            if ef["type"] == "ring":
                ef["r"] += 4.5
                ef["alpha"] -= 18
                if ef["alpha"] <= 0:
                    slam_effects.remove(ef)
                else:
                    rr = int(ef["r"])
                    ring_surf = pygame.Surface((rr * 2, rr * 2), pygame.SRCALPHA)
                    pygame.draw.circle(ring_surf, (255, 245, 200, int(ef["alpha"])), (rr, rr), rr, 4)
                    screen.blit(ring_surf, (int(ef["x"] - rr), int(ef["y"] - rr)))
            elif ef["type"] == "dust":
                ef["x"] += ef["vx"]
                ef["y"] += ef["vy"]
                ef["vy"] += 0.25
                ef["alpha"] -= 12
                if ef["alpha"] <= 0:
                    slam_effects.remove(ef)
                else:
                    dr = int(ef["r"])
                    dust_surf = pygame.Surface((dr * 2, dr * 2), pygame.SRCALPHA)
                    pygame.draw.circle(dust_surf, (*DUST_COLOR, int(ef["alpha"])), (dr, dr), dr)
                    screen.blit(dust_surf, (int(ef["x"] - dr), int(ef["y"] - dr)))

        right_hud = pygame.Surface((235, 68 if score >= 2000 else 46), pygame.SRCALPHA)
        pygame.draw.rect(right_hud, (18, 25, 42, 185), right_hud.get_rect(), border_radius=12)
        pygame.draw.rect(right_hud, GOLD, right_hud.get_rect(), 2, border_radius=12)
        screen.blit(right_hud, (WIDTH - 250, 12))

        score_text = font_big.render(f"Точки: {int(score):06d}", True, GOLD)
        screen.blit(score_text, score_text.get_rect(topright=(WIDTH - 28, 17)))

        if score >= 2000:
            djump_text = font_small.render("Двоен скок: ОТКЛЮЧЕН", True, GREEN)
            screen.blit(djump_text, djump_text.get_rect(topright=(WIDTH - 28, 53)))
        
        left_h = 92 if guard_blocks_left > 0 else 68
        left_hud = pygame.Surface((435, left_h), pygame.SRCALPHA)
        pygame.draw.rect(left_hud, (18, 25, 42, 185), left_hud.get_rect(), border_radius=12)
        pygame.draw.rect(left_hud, (100, 180, 255), left_hud.get_rect(), 2, border_radius=12)
        screen.blit(left_hud, (14, 12))

        if is_riding_megacat:
            sec_left = max(0.0, (megacat_end_time - current_time) / 1000.0)
            mega_text = font_big.render(f"МЕГА КОТКА: {sec_left:.1f} сек!", True, GOLD)
            screen.blit(mega_text, (26, 26))
        elif is_flying_fart:
            sec_left = max(0.0, (fart_end_time - current_time) / 1000.0)
            fly_text = font_big.render(f"РЕАКТИВЕН ПОЛЕТ: {sec_left:.1f} сек!", True, GREEN_FISH)
            screen.blit(fly_text, (26, 26))
        else:
            hunger_color = RED if jumps_since_meal >= 7 else GREEN
            hunger_text = font_small.render(f"Глад (скокове): {jumps_since_meal}/10  (SHIFT дупка | SPACE скок)", True, hunger_color)
            screen.blit(hunger_text, (26, 20))

            fish_color = RED if is_fat else WHITE
            status_str = "ДЕБЕЛА КОТКА (Натисни SHIFT да отслабнеш!)" if is_fat else f"Изядени риби в серия: {fish_in_window}/3"
            fish_text = font_small.render(status_str, True, fish_color)
            screen.blit(fish_text, (26, 48))

        if guard_blocks_left > 0:
            guard_text = font_small.render(f"Бодигард: пази от още {guard_blocks_left} кучета!", True, GREEN_FISH)
            screen.blit(guard_text, (26, 75))

        # ТЪЧ-БУТОНИ ЗА ТЕЛЕФОН (ДУПКА и СКОК)
        s_surf = pygame.Surface((btn_shift_rect.width, btn_shift_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s_surf, (20, 30, 48, 165), s_surf.get_rect(), border_radius=14)
        pygame.draw.rect(s_surf, (100, 180, 255, 225), s_surf.get_rect(), 3, border_radius=14)
        screen.blit(s_surf, btn_shift_rect.topleft)
        s_txt = font_med.render("ДУПКА", True, WHITE)
        screen.blit(s_txt, s_txt.get_rect(center=btn_shift_rect.center))

        j_surf = pygame.Surface((btn_jump_rect.width, btn_jump_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(j_surf, (20, 30, 48, 165), j_surf.get_rect(), border_radius=14)
        pygame.draw.rect(j_surf, (255, 200, 25, 225), j_surf.get_rect(), 3, border_radius=14)
        screen.blit(j_surf, btn_jump_rect.topleft)
        j_txt = font_med.render("СКОК", True, GOLD)
        screen.blit(j_txt, j_txt.get_rect(center=btn_jump_rect.center))

    elif game_state == "GAME_OVER":
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 110))
        screen.blit(dim, (0, 0))

        panel = pygame.Surface((680, 220), pygame.SRCALPHA)
        pygame.draw.rect(panel, (250, 252, 255, 240), (0, 0, 680, 220), border_radius=18)
        pygame.draw.rect(panel, RED, (0, 0, 680, 220), 4, border_radius=18)
        screen.blit(panel, (60, 85))

        over_text = font_big.render("КРАЙ НА ИГРАТА!", True, RED)
        over_rect = over_text.get_rect(center=(400, 122))
        screen.blit(over_text, over_rect)

        reason_text = font_small.render(game_over_reason, True, BLACK)
        reason_rect = reason_text.get_rect(center=(400, 170))
        screen.blit(reason_text, reason_rect)

        final_score = font_med.render(f"Твоите точки: {int(score):06d}   |   Рекорд: {high_score:06d}", True, BLACK)
        final_rect = final_score.get_rect(center=(400, 215))
        screen.blit(final_score, final_rect)

        restart_text = font_small.render("SPACE / Докосни екрана: Нова игра", True, (60, 70, 90))
        restart_rect = restart_text.get_rect(center=(400, 265))
        screen.blit(restart_text, restart_rect)

except Exception:
    err = traceback.format_exc()
    scr = pygame.display.set_mode((800, 400))
    fnt = pygame.font.Font(None, 24)
    while True:
        scr.fill((0, 0, 0))
        y = 10
        for line in err.splitlines()[-14:]:
            scr.blit(fnt.render(line, True, (255, 80, 80)), (10, y))
            y += 26
        pygame.display.flip()

    clock.tick(60)
