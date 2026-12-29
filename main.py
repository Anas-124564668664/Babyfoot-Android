# BABYFOOT ARENA v4 - Pydroid3 (Pip > pygame). Hold the phone upright.
# Flat coins slide the rods. Upright coins work like a gear stick for the feet.
import math, os, random
from array import array
import pygame

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
clock = pygame.time.Clock()

PANEL, FRAME, M = int(H * .17), int(W * .045), int(W * .025)
FH = H - 2 * PANEL - 2 * FRAME
FW = min(W - 4 * FRAME, int(FH * .68))
F = pygame.Rect((W - FW) // 2, PANEL + FRAME, FW, FH)
GW, R = FW * .36, max(8, FW * .028)
PW, PH, REACH, T = FW * .065, FH * .02, FH * .055, .2
GOLD, WHITE = (255, 205, 80), (255, 255, 255)

# name, pitch1, pitch2, frame, lines, team1, team2, ball, pattern
SKINS = [
    ("CLASSIC", (30, 128, 70), (36, 142, 78), (146, 88, 44), (215, 240, 220),
     (255, 128, 40), (30, 195, 215), (248, 248, 240), 0),
    ("DESERT", (192, 154, 96), (208, 172, 114), (122, 72, 40), (255, 246, 222),
     (212, 40, 52), (250, 250, 250), (45, 40, 40), 1),
    ("NEON", (18, 16, 44), (28, 24, 66), (70, 34, 112), (90, 240, 255),
     (255, 50, 170), (150, 255, 60), (255, 255, 120), 2),
    ("ICE", (190, 220, 240), (210, 234, 250), (56, 86, 128), (50, 90, 150),
     (32, 48, 118), (225, 62, 62), (22, 22, 32), 1)]
LEVELS = (("EASY", .8), ("NORMAL", 1.4), ("HARD", 2.3))

def font(k):
    return pygame.font.Font(None, max(20, int(W * k)))

big, mid, small = font(.13), font(.075), font(.045)

def clamp(v, a, b):
    return max(a, min(b, v))

def text(s, f, color, pos, flip=False):
    img = f.render(s, True, color)
    if flip:
        img = pygame.transform.rotate(img, 180)
    screen.blit(img, img.get_rect(center=(int(pos[0]), int(pos[1]))))

# ---------- sounds made in code (no files needed) ----------
def wave(freq, ms, vol, noise=0.0, slide=0):
    rate, _, channels = pygame.mixer.get_init()
    n = rate * ms // 1000
    out, phase = array("h"), 0.0
    for i in range(n):
        k = i / n
        phase += math.tau * (freq + slide * k) / rate
        v = math.sin(phase) * (1 - noise) + random.uniform(-1, 1) * noise
        out.extend([int(v * (1 - k) ** 2 * vol * 32000)] * channels)
    return out

def ball_touch():
    rate, _, channels = pygame.mixer.get_init()
    out, phase, low = array("h"), 0.0, 0.0
    for i in range(rate * 120 // 1000):
        t = i / rate
        phase += math.tau * (90 + 150 * math.exp(-t * 45)) / rate
        body = (math.sin(phase) + .4 * math.sin(2 * phase)) * math.exp(-t * 34)
        low += .35 * (random.uniform(-1, 1) - low)
        v = body * .8 + low * 1.5 * math.exp(-t * 140)
        v = max(-1, min(1, v)) * min(1, i / (rate * .002))
        out.extend([int(v * 31000)] * channels)
    return out

sounds, last_played = {}, {}
if pygame.mixer.get_init():  # only two sounds: ball strike and goal
    for name, data in (
            ("hit", ball_touch()),
            ("goal", wave(523, 120, .6) + wave(659, 120, .6) +
             wave(784, 120, .6) + wave(1047, 420, .7))):
        sounds[name] = pygame.mixer.Sound(buffer=data.tobytes())
    # optional: a real recording named touch.wav beside this file replaces the sound
    own = os.path.join(os.path.dirname(os.path.abspath(__file__)), "touch.wav")
    if os.path.exists(own):
        sounds["hit"] = pygame.mixer.Sound(own)

def play(name, volume=1.0):
    now = pygame.time.get_ticks()
    if name in sounds and now - last_played.get(name, -999) > 80:
        sounds[name].set_volume(max(.3, min(1.0, volume)))
        sounds[name].play()
        last_played[name] = now

def make_table():
    _, g1, g2, wood, line = skin[:5]
    s = pygame.Surface((W, H))
    s.fill((14, 17, 26))
    for i, k in enumerate((.5, .8, 1.0, .6)):
        d = FRAME - i * FRAME // 5
        pygame.draw.rect(s, [int(c * k) for c in wood],
                         F.inflate(2 * d, 2 * d), border_radius=28)
    s.fill(g1, F)
    s.set_clip(F)
    cell = FH // 10 + 1
    for i in range(10):
        if skin[8] == 0 and i % 2:
            s.fill(g2, (F.x, F.y + i * cell, FW, cell))
        elif skin[8] == 1:
            for j in range(FW // cell + 1):
                if (i + j) % 2:
                    s.fill(g2, (F.x + j * cell, F.y + i * cell, cell, cell))
        elif skin[8] == 2:
            pygame.draw.line(s, g2, (F.x, F.y + i * cell), (F.right, F.y + i * cell), 4)
            pygame.draw.line(s, g2, (F.x + i * cell, F.y), (F.x + i * cell, F.bottom), 4)
    s.set_clip(None)
    pygame.draw.rect(s, line, F, 3)
    pygame.draw.line(s, line, (F.left, F.centery), (F.right, F.centery), 3)
    pygame.draw.circle(s, line, F.center, int(FW * .15), 3)
    for top, color in ((True, skin[6]), (False, skin[5])):
        box = pygame.Rect(F.centerx - GW * .7, 0, GW * 1.4, FH * .09)
        goal = pygame.Rect(F.centerx - GW / 2, 0, GW, FRAME * .7)
        if top:
            box.top, goal.bottom = F.top, F.top
        else:
            box.bottom, goal.top = F.bottom, F.bottom
        pygame.draw.rect(s, line, box, 3)
        pygame.draw.rect(s, (8, 8, 12), goal)
        pygame.draw.rect(s, color, goal, 4)
    return s

ANG, LEG = 1.45, FH * .062  # max swing angle, leg length

class Rod:
    def __init__(self, frac, n, team, group):
        self.y, self.n, self.team, self.group = F.top + frac * FH, n, team, group
        self.gap = FW * {1: 0, 2: .36, 3: .28, 5: .18}[n]
        if n == 1:
            self.lo, self.travel = F.centerx - GW * .6, GW * 1.2
        else:
            self.lo = F.left + PW / 2 + 4
            self.travel = FW - PW - 8 - (n - 1) * self.gap
        self.u, self.vx = .5, 0
        self.k, self.w, self.t = 0.0, 0.0, -1.0  # leg position, speed, cpu timer
        self.d = -1 if team == 0 else 1  # kicking direction

    def xs(self):
        x = self.lo + self.u * self.travel
        return [x + i * self.gap for i in range(self.n)]

    def raised(self):  # high enough for the ball to pass under
        return abs(self.k) > .72

    def foot(self):  # offset from the rod and foot speed
        a = self.k * ANG
        return (self.d * LEG * math.sin(a),
                self.d * LEG * math.cos(a) * ANG * self.w)

    def swing(self, goal, rate, dt):
        self.w = clamp((goal - self.k) * 45, -rate, rate)
        self.k += self.w * dt

    def move(self, goal, speed, dt):
        old = self.u
        self.u += clamp(clamp(goal, 0, 1) - self.u, -speed * dt, speed * dt)
        self.vx = (self.u - old) * self.travel / dt

# fraction of table, men, team, control group (0 = keeper+2, 1 = 5+3)
rods = [Rod(*a) for a in (
    (.06, 1, 1, 0), (.18, 2, 1, 0), (.30, 3, 0, 1), (.44, 5, 1, 1),
    (.56, 5, 0, 1), (.70, 3, 1, 1), (.82, 2, 0, 0), (.94, 1, 0, 0))]

def apply_control_profile():
    # Each control group can operate a different pair of player lines.
    for rod in rods:
        if control_profile == 0:
            rod.group = 0 if rod.n in (1, 2) else 1  # original: GK+2 / 5+3
        elif control_profile == 1:
            rod.group = 0 if rod.n in (1, 5) else 1  # 5+GK / 3+2
        else:
            rod.group = 0 if rod.n in (3, 5) else 1  # 5+3 / GK+2

apply_control_profile()

# flat pads slide the rods, upright levers swing the feet (top side turned around)
zone, sw = int(PANEL * .7), int(W * .62)
lw, top_y = (W - sw - 4 * M) // 2, H - PANEL + int(PANEL * .24)
PADS, LEVERS = {}, {}
for g in (0, 1):
    pad = pygame.Rect(M, top_y + (1 - g) * (zone // 2 + 3), sw, zone // 2 - 3)
    lev = pygame.Rect(2 * M + sw + g * (lw + M), top_y, lw, zone)
    for rects, r in ((PADS, pad), (LEVERS, lev)):
        rects[0, g] = r
        rects[1, g] = pygame.Rect(W - r.right, H - r.bottom, r.w, r.h)
KNOB = int(min(zone * .23, lw * .42))

skin_no, level, players = 0, 1, 1
control_profile = 0  # 0=GK+2 / 5+3, 1=5+3 / GK+2, 2=5+GK / باقي الخطوط
skin = SKINS[0]
table = make_table()
state, winner, running = "menu", None, True
targets = [[.5, .5], [.5, .5]]
levers = [[0.0, 0.0], [0.0, 0.0]]
touches = {}
ball, trail, score = [F.centerx, F.centery, 0, 0], [], [0, 0]
flash = stuck = cpu_wait = 0.0

bw, bh = int(FW * .78), int(FH * .085)
BUTTONS = [pygame.Rect(F.centerx - bw // 2, F.y + int(FH * (.3 + i * .12)), bw, bh)
           for i in range(4)]
menu_pos, menu_r = (int(W * .045), F.centery), int(W * .04)

def serve(to=None):
    d = random.choice((-1, 1)) if to is None else (1 if to == 0 else -1)
    side = random.choice((-1, 1))
    ball[:] = [F.centerx - side * FW * .4, F.centery,
               side * FH * .20, d * FH * random.uniform(.025, .075)]
    trail.clear()

reset_pos = (W - int(W * .046), F.centery)

def reset_ready():
    return stuck > 1 and winner is None and flash <= 0

def center_ball():
    global stuck
    stuck = 0.0
    ball[:] = [F.centerx, F.centery, random.choice((-1, 1)) * FH * .12,
               random.uniform(-.04, .04) * FH]
    trail.clear()

def draw_reset():
    x, y = reset_pos
    r = int(W * .043)
    pulse = int(3 + 3 * math.sin(pygame.time.get_ticks() / 150))
    dark = (20, 20, 30)
    pygame.draw.circle(screen, GOLD, reset_pos, r)
    pygame.draw.circle(screen, WHITE, reset_pos, r + pulse, 3)
    pygame.draw.arc(screen, dark, (x - r * .55, y - r * .55, r * 1.1, r * 1.1),
                    .7, 5.7, max(4, r // 7))
    ax, ay, a = x + r * .48 * math.cos(.7), y - r * .48 * math.sin(.7), r * .26
    pygame.draw.polygon(screen, dark, [(ax - a, ay), (ax + a, ay - a * .2),
                                       (ax + a * .1, ay + a)])

def new_game():
    global winner, flash, state
    score[:] = [0, 0]
    targets[0][:], targets[1][:] = [.5, .5], [.5, .5]
    levers[0][:], levers[1][:] = [0.0, 0.0], [0.0, 0.0]
    winner, flash, state = None, 0, "play"
    serve()
    play("whistle")

def physics(dt):
    x, y, vx, vy = ball
    x, y = x + vx * dt, y + vy * dt
    damp = math.exp(-.82 * dt)
    vx, vy = vx * damp, vy * damp
    loud = FH * .12
    if x < F.left + R or x > F.right - R:
        x = clamp(x, F.left + R, F.right - R)
        if abs(vx) > loud:
            play("wall")
        vx = -vx * .74
    if abs(x - F.centerx) >= GW / 2 and (y < F.top + R or y > F.bottom - R):
        y = clamp(y, F.top + R, F.bottom - R)
        if abs(vy) > loud:
            play("wall")
        vy = -vy * .72
    hits = [(F.centerx + s * GW / 2, gy, 0, 0, None)
            for s in (-1, 1) for gy in (F.top, F.bottom)]
    for rod in rods:
        if rod.raised():
            continue
        off, fv = rod.foot()
        for mx in rod.xs():
            px = clamp(x, mx - PW / 2, mx + PW / 2)
            py = clamp(y, rod.y + off - PH / 2, rod.y + off + PH / 2)
            hits.append((px, py, rod.vx, fv, (rod, mx)))
    for px, py, ox, oy, man in hits:
        dx, dy = x - px, y - py
        dist = math.hypot(dx, dy)
        if dist >= R:
            continue
        nx, ny = (dx / dist, dy / dist) if dist > .01 else (0, man[0].d if man else 1)
        x, y = x + nx * (R - dist), y + ny * (R - dist)
        dot = (vx - ox) * nx + (vy - oy) * ny
        if dot < 0:
            vx -= 1.48 * dot * nx
            vy -= 1.48 * dot * ny
            if man and -dot > FH * .04:  # soft touch quiet, hard shot loud
                play("hit", -dot / (FH * 1.1))
            if man and abs(man[0].w) > 4:  # aim with the edge of the foot
                vx += (x - man[1]) / PW * FH * .25
    speed = math.hypot(vx, vy)
    if speed > FH * 2.2:
        vx, vy = vx * FH * 2.2 / speed, vy * FH * 2.2 / speed
    ball[:] = [x, y, vx, vy]

def aim_pad(team, group, x):
    r = PADS[team, group]
    targets[team][group] = clamp((x - r.x - KNOB - 6) / (r.w - 2 * KNOB - 12), 0, 1)

def press(pid, x, y):
    global state, skin_no, skin, table, level, players
    if state == "menu":
        for i, r in enumerate(BUTTONS):
            if r.collidepoint(x, y):
                play("click")
                if i < 2:
                    players = i + 1
                    new_game()
                elif i == 2:
                    skin_no = (skin_no + 1) % len(SKINS)
                    skin = SKINS[skin_no]
                    table = make_table()
                elif i == 3:
                    level = (level + 1) % 3
                else:
                    control_profile = (control_profile + 1) % 3
                    apply_control_profile()
        return
    if math.hypot(x - menu_pos[0], y - menu_pos[1]) < menu_r * 1.5:
        play("click")
        state = "menu"
        touches.clear()
        return
    if winner is not None:
        new_game()
        return
    if reset_ready() and math.hypot(x - reset_pos[0], y - reset_pos[1]) < W * .07:
        center_ball()
        return
    for kind, rects in (("slide", PADS), ("kick", LEVERS)):
        for (team, group), r in rects.items():
            if team < players and r.inflate(M, 6).collidepoint(x, y):
                touches[pid] = (kind, team, group, y)
                if kind == "slide":
                    aim_pad(team, group, x)

def motion(pid, x, y):
    if pid not in touches:
        return
    kind, team, group, start = touches[pid]
    if kind == "slide":
        aim_pad(team, group, x)
    else:  # drag toward the opponent = legs forward
        way = -1 if team == 0 else 1
        levers[team][group] = clamp((y - start) * way / (zone * .28), -1, 1)

def release(pid, y):
    t = touches.pop(pid, None)
    if t and t[0] == "kick":
        levers[t[1]][t[2]] = 0.0

def draw_rods():
    for rod in rods:
        y, color = int(rod.y), skin[5 + rod.team]
        dark = [int(c * .55) for c in color]
        shift = (rod.u - .5) * FW * .08
        x1, x2 = F.left - FRAME - FW * .04 + shift, F.right + FRAME + FW * .04 + shift
        for dy, c, w in ((5, (40, 44, 52), 6), (0, (150, 158, 170), 9),
                         (-2, (240, 244, 250), 3)):
            pygame.draw.line(screen, c, (x1, y + dy), (x2, y + dy), w)
        hx = x2 if rod.team == 0 else x1
        pygame.draw.rect(screen, color, (hx - FRAME * .8, y - 14, FRAME * 1.6, 28),
                         border_radius=12)
        off, _ = rod.foot()
        for x in rod.xs():
            body = pygame.Rect(0, 0, PW * 1.25, PH * 1.9)
            body.center = (x, y)
            foot = pygame.Rect(0, 0, PW, PH)
            foot.center = (x, y + off)
            pygame.draw.ellipse(screen, (30, 30, 40), body.move(5, 7))
            pygame.draw.line(screen, dark, (x, y), (x, y + off), int(PW * .5))
            if rod.raised():
                pygame.draw.rect(screen, GOLD, foot.inflate(10, 10), 4, border_radius=8)
            else:
                pygame.draw.rect(screen, dark, foot, border_radius=8)
            pygame.draw.ellipse(screen, color, body)
            pygame.draw.circle(screen, (245, 205, 165), (int(x), y), int(PW * .28))
            pygame.draw.circle(screen, dark, (int(x), int(y - rod.d * 3)), int(PW * .2))

def draw_panel(team):
    flip = team == 1
    color = skin[5 + team]
    header = (W / 2, PANEL * .12 if flip else H - PANEL * .88)
    if team == 1 and players == 1:
        text(f"CPU - {LEVELS[level][0]}", mid, color, (W / 2, PANEL * .5))
        return
    text(f"YOU  {score[team]} : {score[1 - team]}  RIVAL", small, color, header, flip)
    way = -1 if team == 0 else 1
    group_labels = (("GK+2", "5+3"), ("5+GK", "3+2"), ("5+3", "GK+2"))[control_profile]
    for g, label in enumerate(group_labels):
        for kind, r in (("slide", PADS[team, g]), ("kick", LEVERS[team, g])):
            pygame.draw.rect(screen, (30, 36, 56), r, border_radius=24)
            pygame.draw.rect(screen, color, r, 3, border_radius=24)
            if kind == "slide":
                pygame.draw.line(screen, (80, 90, 125), (r.x + KNOB, r.centery),
                                 (r.right - KNOB, r.centery), 8)
                x = r.x + KNOB + 6 + targets[team][g] * (r.w - 2 * KNOB - 12)
                pos = (int(x), r.centery)
            else:
                pygame.draw.line(screen, (80, 90, 125), (r.centerx, r.y + 14),
                                 (r.centerx, r.bottom - 14), 8)
                y = r.centery + way * levers[team][g] * (r.h // 2 - KNOB)
                pos = (r.centerx, int(y))
            held = any(t[:3] == (kind, team, g) for t in touches.values())
            pygame.draw.circle(screen, (10, 10, 18), (pos[0], pos[1] + 6), KNOB)
            pygame.draw.circle(screen, color, pos, KNOB)
            pygame.draw.circle(screen, GOLD if held else WHITE, pos, int(KNOB * .82), 4)
            text(label, small, (20, 20, 28), pos, flip)

def banner(s, team):
    color = skin[5 + team]
    box = pygame.Rect(0, 0, FW * .9, W * .15)
    for dy, flip in ((W * .12, False), (-W * .12, True)):
        if flip and players == 1:
            continue
        box.center = (F.centerx, int(F.centery + dy))
        pygame.draw.rect(screen, (16, 18, 28), box, border_radius=24)
        text(s, big, color, box.center, flip)

last_scorer = 0
while running:
    dt = min(clock.tick(60) / 1000, .033)
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_AC_BACK):
            running = state != "menu"
            state = "menu"
            touches.clear()
        elif e.type == pygame.FINGERDOWN:
            press(e.finger_id, e.x * W, e.y * H)
        elif e.type == pygame.FINGERMOTION:
            motion(e.finger_id, e.x * W, e.y * H)
        elif e.type == pygame.FINGERUP:
            release(e.finger_id, e.y * H)
        elif not getattr(e, "touch", False):  # mouse, for testing on PC
            if e.type == pygame.MOUSEBUTTONDOWN:
                press("mouse", *e.pos)
            elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
                motion("mouse", *e.pos)
            elif e.type == pygame.MOUSEBUTTONUP:
                release("mouse", e.pos[1])

    if state == "play" and winner is None:
        if flash > 0:
            flash -= dt
            if flash <= 0:
                serve(1 - last_scorer)
                play("whistle")
        else:
            step = dt / 8
            for _ in range(8):
                for rod in rods:
                    if rod.team == 0 or players == 2:
                        rod.move(targets[rod.team][rod.group], 3.5, step)
                        rod.swing(levers[rod.team][rod.group], 18, step)
                        continue
                    aim = ball[0] + ball[2] * .08
                    want = min(((aim - rod.lo - i * rod.gap) / rod.travel
                                for i in range(rod.n)), key=lambda u: abs(u - rod.u))
                    rod.move(want, LEVELS[level][1], step)
                    near = (-R < ball[1] - rod.y < LEG + R and
                            any(abs(ball[0] - x) < PW for x in rod.xs()))
                    rod.t -= step
                    if near and rod.t < -(.55 - .15 * level):
                        rod.t = .18
                    rod.swing(1 if rod.t > 0 else 0, 5 + 3 * level if rod.t > 0 else 4, step)
                physics(step)
                if ball[1] < F.top - R or ball[1] > F.bottom + R:
                    last_scorer = 0 if ball[1] < F.centery else 1
                    score[last_scorer] += 1
                    flash = 1.6
                    play("goal")
                    if score[last_scorer] >= 5:
                        winner = last_scorer
                    break
            stuck = stuck + dt if math.hypot(ball[2], ball[3]) < FH * .05 else 0
            trail.append((ball[0], ball[1]))
            del trail[:-10]

    screen.blit(table, (0, 0))
    draw_rods()
    bx, by = int(ball[0]), int(ball[1])
    for i, (x, y) in enumerate(trail):
        pygame.draw.circle(screen, skin[4], (int(x), int(y)), int(R * i / 30))
    pygame.draw.circle(screen, (30, 30, 40), (bx + 5, by + 7), int(R))
    pygame.draw.circle(screen, skin[7], (bx, by), int(R))
    spin = (ball[0] + ball[1]) / R
    pygame.draw.circle(screen, (128, 128, 135), (int(bx + math.cos(spin) * R * .45),
                       int(by + math.sin(spin) * R * .45)), int(R * .3))

    if state == "menu":
        card = F.inflate(-int(FW * .08), -int(FH * .2))
        pygame.draw.rect(screen, (16, 18, 30), card, border_radius=36)
        text("BABYFOOT ARENA", mid, GOLD, (F.centerx, F.y + FH * .2))
        profiles = ("GK+2 / 5+3", "5+GK / 3+2", "5+3 / GK+2")
        labels = ("1 PLAYER", "2 PLAYERS", "SKIN: " + skin[0],
                  "CPU: " + LEVELS[level][0], "CONTROLS: " + profiles[control_profile])
        for i, (r, label) in enumerate(zip(BUTTONS, labels)):
            color = skin[5] if i < 2 else (70, 80, 115)
            pygame.draw.rect(screen, color, r, border_radius=24)
            text(label, mid, (15, 15, 25) if i < 2 else WHITE, r.center)
    else:
        draw_panel(0)
        draw_panel(1)
        pygame.draw.circle(screen, (60, 70, 100), menu_pos, menu_r)
        for dx in (-1, 1):
            pygame.draw.rect(screen, WHITE, (menu_pos[0] + dx * menu_r * .3 - 4,
                             menu_pos[1] - menu_r * .4, 8, menu_r * .8))
        if reset_ready():
            draw_reset()
        if winner is not None:
            banner("YOU WIN!" if players == 2 or winner == 0 else "CPU WINS", winner) \
                if players == 1 else banner("PLAYER %d WINS" % (winner + 1), winner)
            text("Tap to play again", small, WHITE, F.center)
        elif flash > 0:
            banner("GOAL!", last_scorer)
    pygame.display.flip()

pygame.quit()
