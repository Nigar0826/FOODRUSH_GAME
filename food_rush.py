# Student Name: Nigar Ahmadova  
# Student ID: 041211083  
# Course: CST8279 - Intro to Computer Programming using Python  
# Semester: 1  
# Assignment: Food Rush - Catch the Good, Dodge the Junk


# Food Rush Game: MVP + in-memory sound effects + Pause/Resume 
import pygame, sys, random, os, io, wave, math, struct

# Small audio buffer; runs silently if audio unavailable
pygame.mixer.pre_init(22050, -16, 1, 256)
pygame.init()

# Screen / timing
W, H = 480, 640
FPS = 60
BG = (245, 248, 255)
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Food Rush")
clock = pygame.time.Clock()

# Fonts and colors
FONT = pygame.font.SysFont(None, 28)
TITLE = pygame.font.SysFont(None, 56)
DARK = (40, 40, 40)
PLAYER_COLOR = (50, 90, 200)   # blue tray
GOOD_COLOR   = (80, 200, 120)  # green (good food)
BAD_COLOR    = (240, 90, 90)   # red (junk)

# Player
player_w, player_h = 60, 18
player_speed = 7
player = pygame.Rect((W - player_w)//2, H - 60, player_w, player_h)

# Items (falling objects)
items = []  
spawn_ms = 900
last_spawn = 0
base_dy = 3.0

# Game state
score = 0
lives = 3
level = 1
highscore_path = "highscore.txt"  # created/updated on first run

def load_highscore():
    try:
        with open(highscore_path, "r", encoding="utf-8") as f:
            return int(f.read().strip() or "0")
    except:
        return 0

def save_highscore(val):
    try:
        with open(highscore_path, "w", encoding="utf-8") as f:
            f.write(str(val))
    except:
        pass

high_score = load_highscore()

def draw_text(t, x, y, color=DARK, big=False, center=False):
    font = TITLE if big else FONT
    img = font.render(t, True, color)
    r = img.get_rect(topleft=(x, y))
    if center:
        r = img.get_rect(center=(x, y))
    screen.blit(img, r)

def spawn_item():
    # Create a new falling item 
    x = random.randint(20, W - 20 - 24)
    rect = pygame.Rect(x, -30, 24, 24)
    good = random.random() < 0.7  
    dy = base_dy + level*0.4 + random.random()*0.8
    items.append({"rect": rect, "dy": dy, "good": good})

# In-memory sounds
def _make_tone(freq_hz=440, ms=120, volume=0.5, shape="sine"):
    """Return pygame.mixer.Sound generated on the fly (no files)."""
    try:
        rate = 22050
        nframes = int(rate * ms / 1000)
        buf = bytearray()
        for i in range(nframes):
            t = i / rate
            if shape == "square":
                val = 1.0 if math.sin(2*math.pi*freq_hz*t) >= 0 else -1.0
            else:  # sine
                val = math.sin(2*math.pi*freq_hz*t)
            sample = int(max(-1.0, min(1.0, val)) * volume * 32767)
            buf.extend(struct.pack("<h", sample))  

        bio = io.BytesIO()
        with wave.open(bio, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)  
            w.setframerate(rate)
            w.writeframes(bytes(buf))
        bio.seek(0)
        return pygame.mixer.Sound(file=bio)
    except Exception:
        return None  

def build_sounds():
    # Good = bright beep; Bad = low square buzz; Miss = soft tick
    return {
        "good": _make_tone(880, 90, 0.45, "sine"),
        "bad":  _make_tone(220, 130, 0.40, "square"),
        "miss": _make_tone(660, 60, 0.25, "sine"),
    }

SND = build_sounds()

def play(name):
    s = SND.get(name)
    if s:
        s.play()

# Screens 
def title_screen():
    # Start with Space/Enter/Mouse; ESC quits app
    while True:
        dt = clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                    return
                if e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                return

        screen.fill(BG)
        draw_text("Food Rush", W//2, H//2 - 90, big=True, center=True)
        draw_text("Catch good food (+10). Avoid junk (-1 life).", W//2, H//2 - 20, center=True)
        draw_text("SPACE/ENTER/Click to start, ESC to quit", W//2, H//2 + 10, center=True)
        draw_text(f"High Score: {high_score}", W//2, H//2 + 50, center=True)
        pygame.display.flip()

def game_over_screen(final_score):
    # R = restart, ENTER = back to Title, ESC = quit app
    global high_score
    if final_score > high_score:
        high_score = final_score
        save_highscore(high_score)

    while True:
        dt = clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r:
                    return "restart"
                if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    return "title"
                if e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

        screen.fill(BG)
        draw_text("Game Over!", W//2, H//2 - 70, big=True, center=True)
        draw_text(f"Final Score: {final_score}", W//2, H//2 - 25, center=True)
        draw_text(f"High Score: {high_score}", W//2, H//2 + 5, center=True)
        draw_text("R = Restart   ENTER = Title   ESC = Quit", W//2, H//2 + 40, center=True)
        pygame.display.flip()

# One gameplay run
def reset_run():
    # Reset per-run state
    global score, lives, level, items, last_spawn, spawn_ms
    score, lives, level = 0, 3, 1
    items.clear()
    last_spawn = 0
    spawn_ms = 900
    player.x = (W - player_w)//2

def run_once():
    # Main gameplay loop
    global last_spawn, level, spawn_ms, score, lives
    paused = False
    while True:
        dt = clock.tick(FPS)

        # Events:
        # During gameplay, ESC or window close triggers Game Over
        for e in pygame.event.get(): 
            if e.type == pygame.QUIT:
                lives = 0
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    lives = 0
                if e.key == pygame.K_p:
                    paused = not paused

        # Paused: draw current scene, skip updates 
        if paused:
            screen.fill(BG)
            pygame.draw.rect(screen, PLAYER_COLOR, player, border_radius=9)
            for it in items:
                r = it["rect"]
                if it["good"]:
                    pygame.draw.ellipse(screen, GOOD_COLOR, r)
                else:
                    pts = [(r.centerx, r.top), (r.right, r.centery),
                           (r.centerx, r.bottom), (r.left, r.centery)]
                    pygame.draw.polygon(screen, BAD_COLOR, pts)
            draw_text(f"Score: {score}", 12, 10)
            draw_text(f"Lives: {lives}", 200, 10)
            draw_text(f"Level: {level}", 360, 10)
            draw_text("PAUSED — press P to resume", W//2, H//2, center=True)
            pygame.display.flip()
            continue  # skip updates while paused

        # Input
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:  player.x -= player_speed
        if keys[pygame.K_RIGHT]: player.x += player_speed
        player.x = max(0, min(W - player_w, player.x))

        # Spawning new items
        now = pygame.time.get_ticks()
        if now - last_spawn > spawn_ms:
            spawn_item()
            last_spawn = now

        # Update items
        for it in items[:]:
            r = it["rect"]
            r.y += it["dy"]

            # Caught by player?
            if r.colliderect(player):
                if it["good"]:
                    score += 10
                    play("good")
                else:
                    lives -= 1
                    play("bad")
                items.remove(it)
                continue

            # Missed off screen
            if r.top > H:
                if it["good"]:
                    score = max(0, score - 2)  # penalty for missing good food
                    play("miss")
                items.remove(it)

        # Difficulty: faster spawns with score (down to 350ms)
        level = max(1, score // 150 + 1)
        spawn_ms = max(350, 900 - (level - 1) * 80)

        # Draw frame
        screen.fill(BG)
        pygame.draw.rect(screen, PLAYER_COLOR, player, border_radius=9)
        for it in items:
            r = it["rect"]
            if it["good"]:
                pygame.draw.ellipse(screen, GOOD_COLOR, r)
            else:
                pts = [(r.centerx, r.top), (r.right, r.centery),
                       (r.centerx, r.bottom), (r.left, r.centery)]
                pygame.draw.polygon(screen, BAD_COLOR, pts)

        draw_text(f"Score: {score}", 12, 10)
        draw_text(f"Lives: {lives}", 200, 10)
        draw_text(f"Level: {level}", 360, 10)
        pygame.display.flip()

        # End of round condition
        if lives <= 0:
            return score

# App flow
while True:
    title_screen()
    reset_run()
    final = run_once()
    choice = game_over_screen(final)
    if choice == "title":
        continue
    if choice != "restart":
        break
