import pygame
import sys
import random

def draw_gradient(surface, top_color, bottom_color):
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = top_color[0] * (1 - ratio) + bottom_color[0] * ratio
        g = top_color[1] * (1 - ratio) + bottom_color[1] * ratio
        b = top_color[2] * (1 - ratio) + bottom_color[2] * ratio
        pygame.draw.line(surface, (int(r), int(g), int(b)), (0, y), (WIDTH, y))

pygame.init()

WIDTH = 1280
HEIGHT = 720
UI_HEIGHT = 100
GAME_HEIGHT = HEIGHT - UI_HEIGHT

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sorting Defense Arena")

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 36, bold=True)
title_font = pygame.font.SysFont("arial", 72, bold=True)

def draw_button(rect, text, base_color, hover_color):
    mouse_pos = pygame.mouse.get_pos()

    color = hover_color if rect.collidepoint(mouse_pos) else base_color

    # วาดปุ่มมุมโค้ง
    pygame.draw.rect(screen, color, rect, border_radius=18)

    # ===== TEXT SHADOW (นุ่ม ๆ ไม่ดำทึบ) =====
    shadow = font.render(text, True, (40, 40, 40))
    screen.blit(shadow,
                (rect.centerx - shadow.get_width()//2 + 1,
                 rect.centery - shadow.get_height()//2 + 1))

    # ===== TEXT หลัก =====
    label = font.render(text, True, (255, 255, 255))
    screen.blit(label,
                (rect.centerx - label.get_width()//2,
                 rect.centery - label.get_height()//2))
lane_height = GAME_HEIGHT // 5
zombie_width = 80
zombie_height = 80

# ================= LOAD IMAGES =================
tower_size = 80

tower_img = pygame.image.load("tower.png").convert_alpha()
zombie_img = pygame.image.load("zombie.png").convert_alpha()
menu_bg = pygame.image.load("bg.fist.jpg").convert()
sorting_bg = pygame.image.load("bg.jpg").convert()
gameover_bg = pygame.image.load("bg.gameover.jpg").convert()
win_bg = pygame.image.load("bg.win.jpg").convert()
complete_bg = pygame.image.load("bg.complete.jpg").convert()
howtoplay_bg = pygame.image.load("bg.howtoplay.jpg").convert()

tower_img = pygame.transform.scale(tower_img, (tower_size, tower_size))
zombie_img = pygame.transform.scale(zombie_img, (zombie_width, zombie_height))
menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))
sorting_bg = pygame.transform.scale(sorting_bg, (WIDTH, HEIGHT))
gameover_bg = pygame.transform.scale(gameover_bg, (WIDTH, HEIGHT))
win_bg = pygame.transform.scale(win_bg, (WIDTH, HEIGHT))
complete_bg = pygame.transform.scale(complete_bg, (WIDTH, HEIGHT))
howtoplay_bg = pygame.transform.scale(howtoplay_bg, (WIDTH, HEIGHT))

# ================= LEVEL SYSTEM =================
level = 1
MAX_LEVEL = 5
base_sort_size = 3  # ด่านแรกมี 3 ตัว

def generate_sorting(size):
    return random.sample(range(1, 100), size)

sorting_numbers = generate_sorting(base_sort_size)
sorting_reward = 0
selected_index = None
swap_count = 0

time_limit = 10
start_time = pygame.time.get_ticks()
time_up = False

# ================= DEFENSE =================
game_mode = "menu"
first_round = True

# ================= COUNTDOWN =================
next_mode = None
countdown_start = 0

zombies = []
spawn_timer = 0
spawn_delay = 2000
zombie_speed = 2
zombie_hp = 3

towers = []
tower_cooldown = 300
tower_timers = []
tower_cost = 50
tower_max_shots = 15

bullets = []
bullet_speed = 8

score = 0
money = 0
base_hp = 5
game_over = False

kill_count = 0
KILL_LIMIT = 5

# ================= MENU BUTTONS =================
button_width = 260
button_height = 70

center_x = WIDTH // 2 - button_width // 2
center_y = HEIGHT // 2 + 80

start_button = pygame.Rect(center_x, center_y - 100, button_width, button_height)
howto_button = pygame.Rect(center_x, center_y, button_width, button_height)
exit_button = pygame.Rect(center_x, center_y + 100, button_width, button_height)

# ================= GAME OVER BUTTONS =================
button_width = 260
button_height = 70
button_spacing = 25  # ระยะห่างระหว่างปุ่ม

total_height = button_height * 2 + button_spacing

start_y = HEIGHT//2 - total_height//2 + 60  # +60 คือเลื่อนลงจากคำว่า GAME OVER

restart_button = pygame.Rect(
    WIDTH//2 - button_width//2,
    start_y,
    button_width,
    button_height
)

quit_button = pygame.Rect(
    WIDTH//2 - button_width//2,
    start_y + button_height + button_spacing,
    button_width,
    button_height
)
# ================= MAIN LOOP =================
running = True
while running:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_mode == "howto":
                    game_mode = "menu"
                else:
                    running = False

          # ================= MENU INPUT =================
        if game_mode == "menu" and event.type == pygame.MOUSEBUTTONDOWN:
            if start_button.collidepoint(event.pos):
                    game_mode = "sorting"
                    start_time = pygame.time.get_ticks()

            elif howto_button.collidepoint(event.pos):
                    game_mode = "howto"

            elif exit_button.collidepoint(event.pos):
                    running = False

      #  if game_mode == "howto" and event.type == pygame.MOUSEBUTTONUP:
      #          game_mode = "menu"

        # ================= GAME OVER INPUT =================
        if game_mode == "gameover" and event.type == pygame.MOUSEBUTTONDOWN:
            if restart_button.collidepoint(event.pos):

                # รีเซ็ตค่าทั้งหมด
                level = 1
                score = 0
                money = 0
                base_hp = 5
                kill_count = 0

                zombie_speed = 2
                zombie_hp = 3
                spawn_delay = 2000

                zombies.clear()
                towers.clear()
                tower_timers.clear()
                bullets.clear()

                sorting_numbers = generate_sorting(base_sort_size)
                swap_count = 0
                selected_index = None
                sorting_reward = 0
                start_time = pygame.time.get_ticks()
                time_up = False

                game_over = False
                first_round = True
                game_mode = "menu"

            elif quit_button.collidepoint(event.pos):
                running = False

        if game_mode == "win" and event.type == pygame.MOUSEBUTTONDOWN:

            left_button = pygame.Rect(80, HEIGHT - 120, 260, 70)
            right_button = pygame.Rect(WIDTH - 340, HEIGHT - 120, 260, 70)

            if left_button.collidepoint(event.pos):

                level = 1
                score = 0
                money = 0
                base_hp = 5
                kill_count = 0

                zombies.clear()
                towers.clear()
                tower_timers.clear()
                bullets.clear()

                sorting_numbers = generate_sorting(base_sort_size)
                swap_count = 0
                selected_index = None
                sorting_reward = 0
                start_time = pygame.time.get_ticks()
                time_up = False

                game_mode = "menu"

            elif right_button.collidepoint(event.pos):
                running = False
        # ================= SORTING INPUT =================
        if game_mode == "sorting" and event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = event.pos

            # ต้องใช้ค่าตรงกับตอนวาด
            box_width = 100
            box_height = 100
            spacing = 20

            total_width = len(sorting_numbers) * box_width + (len(sorting_numbers)-1)*spacing
            start_x = WIDTH//2 - total_width//2
            y_pos = 260

            for i in range(len(sorting_numbers)):
                rect = pygame.Rect(
                    start_x + i*(box_width+spacing),
                    y_pos,
                    box_width,
                    box_height
                )

                if rect.collidepoint(mouse_x, mouse_y):

                    if selected_index is None:
                        selected_index = i
                    else:
                        sorting_numbers[selected_index], sorting_numbers[i] = \
                            sorting_numbers[i], sorting_numbers[selected_index]
                        swap_count += 1
                        selected_index = None

                        if sorting_numbers == sorted(sorting_numbers):
                            sorting_reward = max(50, 200 - swap_count*10)
                            money += sorting_reward
                            game_mode = "result"

        # ================= RESULT INPUT =================
        if game_mode == "result" and event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:
                game_mode = "countdown"
                next_mode = "defense"
                countdown_start = pygame.time.get_ticks()
                first_round = False

            if event.key == pygame.K_r and first_round and sorting_reward == 0:
                sorting_numbers = generate_sorting(base_sort_size)
                swap_count = 0
                selected_index = None
                start_time = pygame.time.get_ticks()
                time_up = False
                sorting_reward = 0
                game_mode = "sorting"

        # ================= DEFENSE INPUT =================
        if game_mode == "defense" and event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            mouse_x, mouse_y = pygame.mouse.get_pos()

            if mouse_y > UI_HEIGHT and money >= tower_cost:
                lane = (mouse_y - UI_HEIGHT) // lane_height
                tower_y = UI_HEIGHT + lane * lane_height + lane_height // 2 - tower_size // 2
                tower_x = mouse_x - tower_size // 2

                towers.append([tower_x, tower_y, 0])
                tower_timers.append(0)
                money -= tower_cost

        # ================= MENU SCREEN =================
    if game_mode == "menu":
        screen.blit(menu_bg, (0, 0))

        #title = font.render("Sorting Defense Arena", True, (255,255,255))
        #screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))

        draw_button(start_button, "START GAME", (120, 0, 200), (170, 0, 255))
        draw_button(howto_button, "HOW TO PLAY", (0, 100, 200), (0, 150, 255))
        draw_button(exit_button, "EXIT", (150, 0, 100), (220, 0, 150))

        
        

        pygame.display.flip()
        continue

        # ================= HOW TO PLAY =================
    if game_mode == "howto":
        screen.blit(howtoplay_bg, (0, 0))

       # instructions = [
       #     "HOW TO PLAY",
       #     "",
       #     "1. Sort numbers in ascending order.",
       #     "2. Finish within 10 seconds.",
       #     "3. Earn money based on swaps.",
       #     "4. Place towers in Defense mode.",
       #     "5. Kill zombies to level up.",
       #     "",
       #     "Press ESC to go back",
       #     "Press ESC again to exit the game"
       # ]

       # for i, line in enumerate(instructions):
       #     text = font.render(line, True, (255,255,255))
       #     screen.blit(text, (WIDTH//2 - 220, 120 + i*40))

        pygame.display.flip()
        continue

    # ================= SORTING SCREEN =================
    if game_mode == "sorting":

        # ===== พื้นหลัง Gradient =====
        screen.blit(sorting_bg, (0, 0))

        # ===== TITLE =====
        title = title_font.render(f"LEVEL {level}", True, (0, 0, 0))
        subtitle = font.render("Sort Numbers in Ascending Order (10s)", True, (0, 0, 0))

        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 170))

        # ===== NUMBER BOXES =====
        box_width = 100
        box_height = 100
        spacing = 20

        total_width = len(sorting_numbers) * box_width + (len(sorting_numbers)-1)*spacing
        start_x = WIDTH//2 - total_width//2
        y_pos = 260

        for i, num in enumerate(sorting_numbers):
            rect = pygame.Rect(start_x + i*(box_width+spacing), y_pos, box_width, box_height)

            # เงากล่อง
            shadow_rect = rect.copy()
            shadow_rect.x += 5
            shadow_rect.y += 5
            pygame.draw.rect(screen, (0,0,0), shadow_rect, border_radius=15)

            # สีเมื่อเลือก
            color = (255, 220, 0) if i == selected_index else (255,255,255)

            pygame.draw.rect(screen, color, rect, border_radius=15)
            pygame.draw.rect(screen, (0,0,0), rect, 3, border_radius=15)

            # ตัวเลขกลางกล่อง
            num_text = title_font.render(str(num), True, (0,0,0))
            screen.blit(num_text,
                        (rect.centerx - num_text.get_width()//2,
                        rect.centery - num_text.get_height()//2))

        # ===== SWAPS + TIMER =====
        swaps_text = font.render(f"Swaps: {swap_count}", True, (255, 255, 0))

        current_time = pygame.time.get_ticks()
        elapsed = (current_time - start_time) // 1000
        remaining = max(0, time_limit - elapsed)

        timer_color = (255, 80, 80) if remaining <= 3 else (255, 150, 150)
        timer_text = font.render(f"Time: {remaining}s", True, timer_color)

        screen.blit(swaps_text, (WIDTH//2 - swaps_text.get_width()//2, 420))
        screen.blit(timer_text, (WIDTH//2 - timer_text.get_width()//2, 460))

        if remaining <= 0 and not time_up:
            sorting_reward = 0
            time_up = True
            game_mode = "result"

        pygame.display.flip()
        continue

    # ================= RESULT SCREEN =================
    if game_mode == "result":

        screen.blit(complete_bg, (0, 0))

        title_text = title_font.render("SORTING COMPLETE!", True, (0, 0, 0))
        #money_text = title_font.render(f"+ ${sorting_reward}", True, (0, 0, 0))
        big_money_font = pygame.font.SysFont("arial", 120, bold=True)
        money_text = big_money_font.render(f"+ ${sorting_reward}", True, (255, 255, 0))
        sub_text = font.render("Press SPACE to Start Defense", True, (0, 0, 0))

        spacing = 30
        total_height = (
            #title_text.get_height() +
            #spacing +
            money_text.get_height() +
            spacing +
            sub_text.get_height()
        )

        # 🔥 ถ้าเป็นตาแรกและไม่ได้เงิน ต้องเพิ่มข้อความ R
        show_restart = first_round and sorting_reward == 0

        if show_restart:
            restart_text = font.render(
                "Press R to Restart (First Round Only)",
                True,
                (255, 120, 120)
            )
            total_height += spacing + restart_text.get_height()

        start_y = HEIGHT//2 - total_height//2

        # ===== วาด =====
        #screen.blit(title_text,
        #    (WIDTH//2 - title_text.get_width()//2, start_y))

        screen.blit(money_text,
            (WIDTH//2 - money_text.get_width()//2, start_y + 50))

        screen.blit(sub_text,
            (WIDTH//2 - sub_text.get_width()//2,
            start_y + title_text.get_height() + spacing +
            money_text.get_height() + spacing))

        if show_restart:
            screen.blit(restart_text,
                (WIDTH//2 - restart_text.get_width()//2,
                start_y + title_text.get_height() + spacing +
                money_text.get_height() + spacing +
                sub_text.get_height() + spacing))

        pygame.display.flip()
        continue

    # ================= DEFENSE MODE =================
    if game_mode == "defense" and not game_over:

        spawn_timer += dt
        if spawn_timer >= spawn_delay:
            lane = random.randint(0, 4)
            y = UI_HEIGHT + lane * lane_height + lane_height // 2 - zombie_height // 2
            zombies.append([WIDTH, y, zombie_hp, zombie_hp])
            spawn_timer = 0

        for zombie in zombies[:]:
            zombie[0] -= zombie_speed
            if zombie[0] <= 0:
                zombies.remove(zombie)
                base_hp -= 1

                if base_hp <= 0:
                    game_over = True
                    game_mode = "gameover"

        for i in reversed(range(len(towers))):
            tower = towers[i]
            tower_lane = (tower[1] - UI_HEIGHT) // lane_height
            tower_timers[i] += dt

            if tower_timers[i] >= tower_cooldown:
                for zombie in zombies:
                    zombie_lane = (zombie[1] - UI_HEIGHT) // lane_height
                    if tower_lane == zombie_lane and zombie[0] > tower[0]:
                        bullets.append([tower[0] + tower_size, tower[1] + tower_size//2])
                        tower_timers[i] = 0
                        tower[2] += 1
                        break

            if tower[2] >= tower_max_shots:
                towers.pop(i)
                tower_timers.pop(i)

        for bullet in bullets[:]:
            bullet[0] += bullet_speed
            if bullet[0] > WIDTH:
                bullets.remove(bullet)

        for bullet in bullets[:]:
            bullet_rect = pygame.Rect(bullet[0], bullet[1], 5, 5)
            for zombie in zombies[:]:
                zombie_rect = pygame.Rect(zombie[0], zombie[1], zombie_width, zombie_height)
                if zombie_rect.colliderect(bullet_rect):
                    zombie[2] -= 1
                    bullets.remove(bullet)

                    if zombie[2] <= 0:
                        zombies.remove(zombie)
                        score += 1
                        kill_count += 1
                    break

        if kill_count >= KILL_LIMIT:
            kill_count = 0
            level += 1

            # ===== ถ้าผ่านด่าน 10 แล้ว =====
            if level > MAX_LEVEL:
                game_mode = "win"
            else:
                new_size = base_sort_size + (level - 1)

                sorting_numbers = generate_sorting(new_size)
                swap_count = 0
                selected_index = None
                sorting_reward = 0
                start_time = pygame.time.get_ticks()
                time_up = False
                next_mode = "sorting"
                countdown_start = pygame.time.get_ticks()
                game_mode = "countdown"

    # ================= COUNTDOWN SCREEN =================
    if game_mode == "countdown":
        screen.blit(sorting_bg, (0, 0))

        now = pygame.time.get_ticks()
        elapsed = now - countdown_start
        remaining = 3 - (elapsed // 1000)

        big_font = pygame.font.SysFont(None, 120)

        if remaining > 0:
            number_text = big_font.render(str(remaining), True, (255,255,255))
            screen.blit(number_text,
                        (WIDTH//2 - number_text.get_width()//2,
                        HEIGHT//2 - number_text.get_height()//2))
        else:
            game_mode = next_mode

        pygame.display.flip()
        continue

    # ================= GAME OVER SCREEN =================
    if game_mode == "gameover":
        screen.blit(gameover_bg, (0, 0))

        big_font = pygame.font.SysFont("Segoe UI", 90, bold=True)

        #shadow = big_font.render("GAME OVER", True, (0,0,0))
        #screen.blit(shadow,
        #            (WIDTH//2 - shadow.get_width()//2 + 3, 140 + 3))

        #title = big_font.render("GAME OVER", True, (255,50,50))
        #screen.blit(title,
        #            (WIDTH//2 - title.get_width()//2, 140))

        draw_button(restart_button, "RESTART", (0,180,0), (0,255,0))
        draw_button(quit_button, "EXIT GAME", (180,0,0), (255,0,0))

        pygame.display.flip()
        continue

    # ================= WIN SCREEN =================
    # ================= WIN SCREEN =================
    if game_mode == "win":

        screen.blit(win_bg, (0, 0))

        big_font = pygame.font.SysFont("Segoe UI", 90, bold=True)
        medium_font = pygame.font.SysFont("Segoe UI", 50, bold=True)

        total_score = score + money

        # ===== TITLE =====
        #shadow = big_font.render("YOU WIN!", True, (0,0,0))
        #screen.blit(shadow,
        #            (WIDTH//2 - shadow.get_width()//2 + 3, 120 + 3))

        #title = big_font.render("YOU WIN!", True, (0,255,120))
        #screen.blit(title,
        #            (WIDTH//2 - title.get_width()//2, 120))

        # ===== DETAIL TEXT =====
        score_text = medium_font.render(f"Score: {score}", True, (255,255,255))
        money_text = medium_font.render(f"Money Left: {money}", True, (255,255,255))
        total_text = medium_font.render(f"TOTAL SCORE: {total_score}", True, (255,255,0))

        screen.blit(score_text,
                    (WIDTH//2 - score_text.get_width()//2, 260))

        screen.blit(money_text,
                    (WIDTH//2 - money_text.get_width()//2, 320))

        screen.blit(total_text,
                    (WIDTH//2 - total_text.get_width()//2, 400))

        # ===== ปุ่มล่างสุด ซ้าย / ขวา =====
        left_button = pygame.Rect(80, HEIGHT - 120, 260, 70)
        right_button = pygame.Rect(WIDTH - 340, HEIGHT - 120, 260, 70)

        draw_button(left_button, "RESTART", (0,180,0), (0,255,0))
        draw_button(right_button, "EXIT GAME", (180,0,0), (255,0,0))

        pygame.display.flip()
        continue

    # ================= DRAW =================
    screen.fill((50,50,50),(0,0,WIDTH,UI_HEIGHT))
    screen.fill((34,139,34),(0,UI_HEIGHT,WIDTH,GAME_HEIGHT))

    pygame.draw.line(screen,(0,0,0),(0,UI_HEIGHT),(WIDTH,UI_HEIGHT),3)

    for i in range(6):
        pygame.draw.line(screen,(0,0,0),
                         (0, UI_HEIGHT + i*lane_height),
                         (WIDTH, UI_HEIGHT + i*lane_height),2)

    for zombie in zombies:
        x,y,hp,max_hp = zombie
        screen.blit(zombie_img,(x,y))
        pygame.draw.rect(screen,(0,255,0),
                         (x,y-8,zombie_width*(hp/max_hp),5))

    for tower in towers:
        screen.blit(tower_img,(tower[0],tower[1]))

    for bullet in bullets:
        pygame.draw.circle(screen,(255,255,0),
                           (int(bullet[0]),int(bullet[1])),5)

    ui_text = f"Level:{level} | Score:{score} | Money:{money} | Base:{base_hp}"
    ui_surface = font.render(ui_text, True, (255,255,255))
    screen.blit(ui_surface,(WIDTH//2 - ui_surface.get_width()//2,
                            UI_HEIGHT//2 - ui_surface.get_height()//2))

    if game_over:
        screen.blit(font.render("GAME OVER", True, (255,0,0)),
                    (WIDTH//2 - 100, HEIGHT//2))

    pygame.display.flip()

pygame.quit()
sys.exit()
