import asyncio
import pygame
import random
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
pygame.display.set_caption("Моята Котка Игра")
clock = pygame.time.Clock()

# Цветове
SKY_BLUE = (135, 206, 235)
CLOUD_WHITE = (245, 250, 255)
GRASS_GREEN = (50, 180, 50)
GRASS_DARK = (30, 130, 30)
DIRT_BROWN = (139, 90, 43)
HOLE_DARK = (45, 25, 10)
ABYSS_BLACK = (15, 15, 20)
POOP_BROWN = (101, 67, 33)
POOP_DARK = (70, 45, 20)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (255, 140, 0)
FISH_FIN = (220, 80, 0)
GREEN_FISH = (40, 230, 40)
GREEN_FISH_FIN = (20, 160, 20)
GREEN = (0, 210, 0)
RED = (220, 0, 0)

# Звуци и музика
jump_sound = pygame.mixer.Sound("pretzl-rubberballbouncing-251948.mp3")
bark_sound = pygame.mixer.Sound("dragon-studio-dog-bark-382732.mp3")
cat_hit_sound = pygame.mixer.Sound("cat_hit.mp3")

jump_sound.set_volume(0.6)
bark_sound.set_volume(0.7)
cat_hit_sound.set_volume(0.8)

MUSIC_DELAY_EVENT = pygame.USEREVENT + 1

pygame.mixer.music.load("bitstream-sprint.mp3")
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(-1)

# Картинки
cat_walking = pygame.transform.scale(pygame.image.load("cat1.png (1) (1).png").convert_alpha(), (90, 90))
cat_jumping = pygame.transform.scale(pygame.image.load("cat1.png").convert_alpha(), (90, 90))
cat_fat = pygame.transform.scale(pygame.image.load("cat1.png (2) (1).png").convert_alpha(), (100, 90))
dog_img = pygame.transform.scale(pygame.image.load("Mumbly3.webp").convert_alpha(), (80, 95))
dog_guard_img = pygame.transform.flip(dog_img, True, False)
play_btn_img = pygame.transform.scale(pygame.image.load("play_btn.png").convert_alpha(), (160, 160))

SURFACE_Y = 310
GROUND_Y = 328
DOG_GROUND_Y = SURFACE_Y + 8
CAT_START_X = 300
FLY_HEIGHT_Y = 185

play_btn_rect = play_btn_img.get_rect(center=(400, 200))

font_big = pygame.font.SysFont("Arial", 32, bold=True)
font_small = pygame.font.SysFont("Arial", 20, bold=True)

async def main():
    cat_rect = cat_walking.get_rect(bottomleft=(CAT_START_X, GROUND_Y))
    dogs = []
    holes = []
    ground_piles = []
    fart_clouds = []
    clouds = [[150, 50, 70], [450, 80, 90], [720, 40, 60]]
    next_spawn_x = WIDTH + 150
    spawns_count = 0

    gravity = 0
    is_jumping = False
    falling_into_abyss = False
    active_hole = None
    hole_enter_time = 0
    game_speed = 7.5
    MAX_SPEED = 15.5

    score = 0.0
    dogs_passed = 0
    dogs_since_meal = 0
    fish_in_window = 0
    total_fish_eaten = 0
    is_fat = False

    guard_blocks_left = 0
    guard_rect = dog_guard_img.get_rect(bottomleft=(CAT_START_X + 100, DOG_GROUND_Y))

    is_flying_fart = False
    fart_end_time = 0

    game_state = "MENU"
    game_over_reason = ""
    high_score = 0

    def draw_environment():
        screen.fill(SKY_BLUE)
        for c in clouds:
            pygame.draw.ellipse(screen, CLOUD_WHITE, (c[0], c[1], c[2], 30))
            pygame.draw.ellipse(screen, CLOUD_WHITE, (c[0] + 15, c[1] - 12, c[2] - 20, 30))
        pygame.draw.rect(screen, DIRT_BROWN, (0, SURFACE_Y, WIDTH, HEIGHT - SURFACE_Y))
        pygame.draw.rect(screen, GRASS_GREEN, (0, SURFACE_Y, WIDTH, 14))
        pygame.draw.line(screen, GRASS_DARK, (0, SURFACE_Y), (WIDTH, SURFACE_Y), 3)

    while True:
        current_time = pygame.time.get_ticks()
        touch_jump = False
        touch_action = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == MUSIC_DELAY_EVENT:
                pygame.time.set_timer(MUSIC_DELAY_EVENT, 0)
                if game_state == "GAME_OVER":
                    pygame.mixer.music.play(-1)

            if event.type == pygame.MOUSEBUTTONDOWN:
                tap_x, tap_y = event.pos
                if game_state == "MENU":
                    if play_btn_rect.collidepoint(event.pos):
                        game_state = "PLAYING"
                        pygame.mixer.music.stop()
                elif game_state == "PLAYING":
                    if tap_x >= WIDTH // 2:
                        touch_jump = True
                    else:
                        touch_action = True
                elif game_state == "GAME_OVER":
                    game_state = "PLAYING"
                    pygame.time.set_timer(MUSIC_DELAY_EVENT, 0)
                    cat_hit_sound.stop()
                    pygame.mixer.music.stop()
                    dogs.clear()
                    holes.clear()
                    ground_piles.clear()
                    fart_clouds.clear()
                    active_hole = None
                    falling_into_abyss = False
                    next_spawn_x = WIDTH + 150
                    spawns_count = 0
                    cat_rect = cat_walking.get_rect(bottomleft=(CAT_START_X, GROUND_Y))
                    gravity = 0
                    is_jumping = False
                    score = 0.0
                    dogs_passed = 0
                    game_speed = 7.5
                    dogs_since_meal = 0
                    fish_in_window = 0
                    total_fish_eaten = 0
                    is_fat = False
                    guard_blocks_left = 0
                    is_flying_fart = False

            if event.type == pygame.KEYDOWN:
                if game_state == "PLAYING":
                    if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                        touch_jump = True
                    elif event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
                        touch_action = True

        keys = pygame.key.get_pressed()
        mouse_held = pygame.mouse.get_pressed()[0] and pygame.mouse.get_pos()[0] < WIDTH // 2
        action_active = touch_action or mouse_held or keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        if touch_jump and game_state == "PLAYING" and not falling_into_abyss and not is_flying_fart:
            if active_hole is not None:
                active_hole = None
                gravity = -10 if is_fat else -24
                is_jumping = True
                jump_sound.play()
            elif not is_jumping:
                gravity = -6 if is_fat else -21
                is_jumping = True
                jump_sound.play()

        if game_state == "PLAYING" and active_hole is None and not falling_into_abyss:
            for c in clouds:
                c[0] -= game_speed * 0.2
                if c[0] + c[2] < 0:
                    c[0] = WIDTH + random.randint(20, 100)
                    c[1] = random.randint(30, 100)

        draw_environment()

        if game_state == "MENU":
            screen.blit(play_btn_img, play_btn_rect)
            record_text = font_big.render(f"Рекорд: {high_score:06d}", True, BLACK)
            screen.blit(record_text, record_text.get_rect(center=(400, 90)))
            hint_text = font_small.render("ЛЯВО: дупка/отслабване | ДЯСНО: скок", True, BLACK)
            screen.blit(hint_text, hint_text.get_rect(center=(400, 355)))

        elif game_state == "PLAYING":
            if active_hole is None and not falling_into_abyss:
                score += game_speed * 0.35

            if is_flying_fart and current_time >= fart_end_time:
                danger_below = False
                for d in dogs:
                    if not d["smashed"] and not d["is_friend"]:
                        if d["rect"].right > cat_rect.left - 30 and d["rect"].left < cat_rect.right + 230:
                            danger_below = True
                            break
                for h in holes:
                    if h["bottomless"] and not h["filled"]:
                        if h["rect"].right > cat_rect.left - 30 and h["rect"].left < cat_rect.right + 160:
                            danger_below = True
                            break
                if not danger_below:
                    is_flying_fart = False
                    is_jumping = True
                    gravity = 0

            if not falling_into_abyss:
                next_spawn_x -= game_speed
                if next_spawn_x <= WIDTH:
                    spawns_count += 1
                    pack_size = random.choice([1, 2]) if dogs_passed < 8 else random.choice([1, 2, 2, 3])
                    is_friend = False
                    is_jumper = False
                    if spawns_count % 4 == 0 and guard_blocks_left == 0 and dogs_passed >= 2:
                        pack_size = 1
                        is_friend = True
                    elif pack_size == 1 and dogs_passed >= 15:
                        jumper_chance = 0.75 if dogs_passed >= 50 else 0.35
                        if random.random() < jumper_chance:
                            is_jumper = True

                    for i in range(pack_size):
                        new_dog = dog_img.get_rect(bottomleft=(WIDTH + (i * 55), DOG_GROUND_Y))
                        dogs.append({
                            "rect": new_dog, "barked": False, "attacking_hole": False,
                            "vy": 0, "angle": 0, "is_jumper": is_jumper,
                            "has_jumped": False, "is_friend": is_friend, "smashed": False
                        })

                    min_safe_gap = int(game_speed * 68)
                    gap = random.randint(min_safe_gap, min_safe_gap + 320)

                    if active_hole is None:
                        is_bottomless = (dogs_passed >= 10 and dogs_since_meal < 7 and not is_fat and random.random() < 0.45)
                        if is_bottomless:
                            hole_w = 100
                            hole_x = WIDTH + (pack_size * 55) + (gap // 2) - (hole_w // 2)
                            holes.append({"rect": pygame.Rect(hole_x, SURFACE_Y, hole_w, HEIGHT - SURFACE_Y), "eaten": True, "bottomless": True, "is_green": False, "filled": False})
                        else:
                            hole_x = WIDTH + (pack_size * 55) + (gap // 2) - 62
                            make_green = (total_fish_eaten >= 3 and not is_flying_fart and not is_fat and random.random() < 0.4)
                            holes.append({"rect": pygame.Rect(hole_x, SURFACE_Y, 125, 88), "eaten": False, "bottomless": False, "is_green": make_green, "filled": False})

                    next_spawn_x = WIDTH + (pack_size * 55) + gap

            for h in holes[:]:
                if active_hole is None and not falling_into_abyss:
                    h["rect"].x -= game_speed

                if h["filled"]:
                    pygame.draw.rect(screen, POOP_BROWN, h["rect"], border_bottom_left_radius=14, border_bottom_right_radius=14)
                    pygame.draw.rect(screen, POOP_DARK, h["rect"], 3, border_bottom_left_radius=14, border_bottom_right_radius=14)
                    pygame.draw.ellipse(screen, POOP_BROWN, (h["rect"].centerx - 30, SURFACE_Y - 10, 60, 20))
                    pygame.draw.ellipse(screen, POOP_DARK, (h["rect"].centerx - 20, SURFACE_Y - 16, 40, 16))
                elif h["bottomless"]:
                    pygame.draw.rect(screen, ABYSS_BLACK, h["rect"])
                    pygame.draw.line(screen, GRASS_DARK, h["rect"].topleft, h["rect"].bottomleft, 3)
                    pygame.draw.line(screen, GRASS_DARK, h["rect"].topright, h["rect"].bottomright, 3)

                    if is_fat and not is_jumping and not falling_into_abyss and not is_flying_fart and action_active:
                        if cat_rect.centerx >= h["rect"].left - 15 and cat_rect.centerx <= h["rect"].right + 15:
                            h["filled"] = True
                            h["bottomless"] = False
                            is_fat = False
                            fish_in_window = 0
                            cat_rect = cat_walking.get_rect(bottomleft=cat_rect.bottomleft)
                            jump_sound.play()

                    if not h["filled"] and not is_jumping and not falling_into_abyss and not is_flying_fart:
                        if cat_rect.centerx >= h["rect"].left + 15 and cat_rect.centerx <= h["rect"].right - 15:
                            falling_into_abyss = True
                            gravity = 4
                else:
                    pygame.draw.rect(screen, HOLE_DARK, h["rect"], border_bottom_left_radius=14, border_bottom_right_radius=14)
                    pygame.draw.line(screen, GRASS_DARK, h["rect"].topleft, h["rect"].bottomleft, 3)
                    pygame.draw.line(screen, GRASS_DARK, h["rect"].topright, h["rect"].bottomright, 3)
                    pygame.draw.line(screen, GRASS_DARK, h["rect"].bottomleft, h["rect"].bottomright, 3)

                    if not h["eaten"]:
                        fx, fy = h["rect"].centerx, h["rect"].bottom - 14
                        body_col = GREEN_FISH if h["is_green"] else ORANGE
                        fin_col = GREEN_FISH_FIN if h["is_green"] else FISH_FIN
                        pygame.draw.polygon(screen, fin_col, [(fx + 10, fy), (fx + 22, fy - 8), (fx + 22, fy + 8)])
                        pygame.draw.ellipse(screen, body_col, (fx - 15, fy - 8, 28, 16))
                        pygame.draw.circle(screen, BLACK, (fx - 8, fy - 2), 2)

                    if active_hole is None and not is_jumping and not falling_into_abyss and not is_flying_fart and action_active:
                        if cat_rect.centerx >= h["rect"].left and cat_rect.centerx <= h["rect"].right:
                            if is_fat:
                                h["filled"] = True
                                h["eaten"] = True
                                is_fat = False
                                fish_in_window = 0
                                cat_rect = cat_walking.get_rect(bottomleft=cat_rect.bottomleft)
                                jump_sound.play()
                            else:
                                active_hole = h
                                hole_enter_time = current_time
                                gravity = 0
                                offset_x = -18 if guard_blocks_left > 0 else 0
                                cat_rect.centerx = h["rect"].centerx + offset_x
                                cat_rect.bottom = h["rect"].bottom - 2

                                if not h["eaten"]:
                                    h["eaten"] = True
                                    dogs_since_meal = 0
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

            if is_fat and active_hole is None and not is_jumping and not falling_into_abyss and not is_flying_fart and action_active:
                ground_piles.append([cat_rect.left - 15, SURFACE_Y])
                is_fat = False
                fish_in_window = 0
                cat_rect = cat_walking.get_rect(bottomleft=cat_rect.bottomleft)
                jump_sound.play()

            for gp in ground_piles[:]:
                if active_hole is None and not falling_into_abyss:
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
            if is_flying_fart:
                target_y = FLY_HEIGHT_Y + int(pygame.math.Vector2(1, 0).rotate(current_time * 0.4).y * 6)
                cat_rect.bottom += (target_y - cat_rect.bottom) * 0.2
                is_jumping = True
                fart_clouds.append([cat_rect.left + 15, cat_rect.bottom - 25 + random.randint(-8, 8), random.randint(14, 22), 180])
            elif falling_into_abyss:
                gravity += 1.0
                cat_rect.y += gravity
                if cat_rect.top > HEIGHT:
                    game_state = "GAME_OVER"
                    game_over_reason = "Падна в бездънна пропаст!"
                    cat_hit_sound.play()
                    pygame.time.set_timer(MUSIC_DELAY_EVENT, int(cat_hit_sound.get_length() * 1000))
                    if int(score) > high_score:
                        high_score = int(score)
            elif active_hole is not None:
                offset_x = -18 if guard_blocks_left > 0 else 0
                cat_rect.centerx = active_hole["rect"].centerx + offset_x
                cat_rect.bottom = active_hole["rect"].bottom - 2
                time_in_hole = current_time - hole_enter_time
                bar_width = 100
                remaining_ratio = max(0, 1 - (time_in_hole / 2000))
                bar_color = RED if time_in_hole >= 2000 else GREEN
                pygame.draw.rect(screen, BLACK, (active_hole["rect"].centerx - 52, SURFACE_Y - 22, bar_width + 4, 12))
                pygame.draw.rect(screen, bar_color, (active_hole["rect"].centerx - 50, SURFACE_Y - 20, int(bar_width * remaining_ratio) if remaining_ratio > 0 else bar_width, 8))
            else:
                gravity += 0.85
                cat_rect.y += gravity
                if cat_rect.bottom >= GROUND_Y:
                    cat_rect.bottom = GROUND_Y
                    is_jumping = False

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

            if is_fat:
                screen.blit(cat_fat, cat_rect)
            elif is_jumping or falling_into_abyss or is_flying_fart:
                screen.blit(cat_jumping, cat_rect)
            else:
                screen.blit(cat_walking, cat_rect)

            if guard_blocks_left > 0 and not falling_into_abyss:
                if active_hole is not None:
                    guard_rect.centerx = active_hole["rect"].centerx + 22
                    guard_rect.bottom = active_hole["rect"].bottom - 2
                elif is_flying_fart:
                    guard_rect.left = cat_rect.right + 15
                    guard_rect.bottom = DOG_GROUND_Y
                else:
                    guard_rect.left = cat_rect.right + 15
                    guard_rect.bottom = cat_rect.bottom + 8
                screen.blit(dog_guard_img, guard_rect)
                pygame.draw.circle(screen, BLACK, (guard_rect.centerx + 8, guard_rect.top + 12), 8)
                pygame.draw.circle(screen, GREEN, (guard_rect.centerx + 8, guard_rect.top + 12), 6)

            for d in dogs[:]:
                d_rect = d["rect"]
                if d["smashed"]:
                    d_rect.x += 14
                    d["vy"] += 0.8
                    d_rect.y += d["vy"]
                    d["angle"] -= 20
                    rotated_dog = pygame.transform.rotate(dog_img, d["angle"])
                    screen.blit(rotated_dog, rotated_dog.get_rect(center=d_rect.center))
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
                    rotated_dog = pygame.transform.rotate(dog_img, d["angle"])
                    screen.blit(rotated_dog, rotated_dog.get_rect(center=d_rect.center))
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
                            game_over_reason = "Седя над 2 сек. в дупката!"
                            cat_hit_sound.play()
                            pygame.time.set_timer(MUSIC_DELAY_EVENT, int(cat_hit_sound.get_length() * 1000))
                            if int(score) > high_score:
                                high_score = int(score)
                    continue

                if not falling_into_abyss:
                    d_rect.x -= game_speed

                if d["is_jumper"]:
                    trigger_distance = int(game_speed * 22)
                    if not d["has_jumped"] and active_hole is None and not falling_into_abyss and 0 < (d_rect.centerx - cat_rect.centerx) <= trigger_distance:
                        d["vy"] = -21
                        d["has_jumped"] = True
                        bark_sound.play()
                    if d["has_jumped"]:
                        d["vy"] += 0.85
                        d_rect.y += d["vy"]
                        if d_rect.bottom >= DOG_GROUND_Y:
                            d_rect.bottom = DOG_GROUND_Y
                            d["vy"] = 0

                screen.blit(dog_img, d_rect)

                if d["is_friend"]:
                    pygame.draw.circle(screen, BLACK, (d_rect.centerx - 8, d_rect.top + 12), 8)
                    pygame.draw.circle(screen, GREEN, (d_rect.centerx - 8, d_rect.top + 12), 6)
                elif d["is_jumper"]:
                    pygame.draw.circle(screen, BLACK, (d_rect.centerx - 8, d_rect.top + 12), 8)
                    pygame.draw.circle(screen, RED, (d_rect.centerx - 8, d_rect.top + 12), 6)

                if guard_blocks_left > 0 and not d["is_friend"] and active_hole is None and not falling_into_abyss:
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

                if active_hole is None and not falling_into_abyss:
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
                            pygame.time.set_timer(MUSIC_DELAY_EVENT, int(cat_hit_sound.get_length() * 1000))
                            if int(score) > high_score:
                                high_score = int(score)

                if d_rect.right < 0:
                    dogs.remove(d)
                    if not d["is_friend"]:
                        dogs_passed += 1
                        if not is_flying_fart:
                            dogs_since_meal += 1
                        if game_speed < MAX_SPEED:
                            game_speed += 0.2
                        if dogs_passed % 10 == 0:
                            fish_in_window = 0
                        if dogs_since_meal >= 10:
                            game_state = "GAME_OVER"
                            game_over_reason = "Котката остана без енергия (глад)!"
                            pygame.mixer.music.play(-1)
                            if int(score) > high_score:
                                high_score = int(score)

            score_text = font_big.render(f"Точки: {int(score):06d}", True, BLACK)
            screen.blit(score_text, score_text.get_rect(topright=(WIDTH - 20, 15)))

            if is_flying_fart:
                sec_left = max(0.0, (fart_end_time - current_time) / 1000.0)
                fly_text = font_big.render(f"РЕАКТИВЕН ПОЛЕТ: {sec_left:.1f} сек!", True, (0, 150, 0))
                screen.blit(fly_text, (20, 15))
            else:
                hunger_color = RED if dogs_since_meal >= 7 else GREEN
                screen.blit(font_small.render(f"Глад: {dogs_since_meal}/10 (ЛЯВО: дупка | ДЯСНО: скок)", True, hunger_color), (20, 15))
                fish_color = RED if is_fat else BLACK
                status_str = "ДЕБЕЛА КОТКА (Докосни ЛЯВО да отслабнеш!)" if is_fat else f"Риби: {fish_in_window}/3"
                screen.blit(font_small.render(status_str, True, fish_color), (20, 45))

            if guard_blocks_left > 0:
                screen.blit(font_small.render(f"Бодигард: пази от още {guard_blocks_left} кучета!", True, (0, 140, 0)), (20, 75))

        elif game_state == "GAME_OVER":
            panel = pygame.Surface((640, 220))
            panel.set_alpha(215)
            panel.fill(WHITE)
            screen.blit(panel, (80, 80))
            pygame.draw.rect(screen, BLACK, (80, 80, 640, 220), 3)

            over_text = font_big.render("КРАЙ НА ИГРАТА!", True, RED)
            screen.blit(over_text, over_text.get_rect(center=(400, 115)))
            reason_text = font_small.render(game_over_reason, True, BLACK)
            screen.blit(reason_text, reason_text.get_rect(center=(400, 165)))
            final_score = font_small.render(f"Твоите точки: {int(score):06d} | Рекорд: {high_score:06d}", True, BLACK)
            screen.blit(final_score, final_score.get_rect(center=(400, 210)))
            restart_text = font_small.render("Докосни екрана, за да играеш отново", True, BLACK)
            screen.blit(restart_text, restart_text.get_rect(center=(400, 260)))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

asyncio.run(main())
