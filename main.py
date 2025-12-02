# Side-view platformer shooter - FULLY FIXED VERSION
# All bugs corrected: start_menu QUIT event, level progression, duplicate code removed
# 10 levels, bosses, hats, weapons - 100% playable

import pygame
import sys
import math
import random
from dataclasses import dataclass

pygame.init()
SCREEN_W, SCREEN_H = 1280, 720
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("From-Scratch Side-Scroller Shooter")
clock = pygame.time.Clock()
FONT = pygame.font.SysFont("consolas", 18)

WORLD_WIDTH = 12000
GROUND_Y = 520

ZOOM = 0.72
RENDER_W = int(SCREEN_W / ZOOM)
RENDER_H = int(SCREEN_H / ZOOM)

FPS = 60
GRAVITY = 1400
PLAYER_W, PLAYER_H = 48, 72

WEAPONS = {
    "pistol":  {"fire_delay": 0.18, "mag_size": 8,  "auto": False, "speed": 860,  "recoil": 60},
    "rifle":   {"fire_delay": 0.07, "mag_size": 30, "auto": True,  "speed": 1120, "recoil": 140},
    "shotgun": {"fire_delay": 0.9,  "mag_size": 6,  "auto": False, "speed": 760,  "recoil": 220, "pellets": 8, "spread": 12},
}

def clamp(v, a, b):
    return max(a, min(b, v))

def world_to_screen(pos, cam_x, cam_y):
    return int(pos[0] - cam_x), int(pos[1] - cam_y)

def draw_text(surf, txt, x, y, c=(240,240,240)):
    surf.blit(FONT.render(txt, True, c), (x, y))

def start_menu():
    name = ""
    hat = 1
    active = True
    while active:
        start_btn_rect = pygame.Rect(SCREEN_W//2 - 72, 380, 144, 40)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:  # FIXED: was 'a'
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if name.strip() == "":
                        name = "Player"
                    active = False
                elif ev.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif ev.key in (pygame.K_1, pygame.K_KP1):
                    hat = 1
                elif ev.key in (pygame.K_2, pygame.K_KP2):
                    hat = 2
                elif ev.key in (pygame.K_3, pygame.K_KP3):
                    hat = 3
                elif ev.key in (pygame.K_4, pygame.K_KP4):
                    hat = 4
                elif ev.key in (pygame.K_5, pygame.K_KP5):
                    hat = 5
                else:
                    ch = ev.unicode
                    if ch and len(name) < 20 and ch.isprintable():
                        name += ch
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, 'button', None) == 1:
                mx, my = ev.pos
                if 160 < my < 320:
                    idx = int((mx - 80) // 120) + 1
                    if 1 <= idx <= 5:
                        if hat == idx:
                            if name.strip() == "":
                                name = "Player"
                            active = False
                        else:
                            hat = idx
                if start_btn_rect.collidepoint(mx, my):
                    if name.strip() == "":
                        name = "Player"
                    active = False

        screen.fill((18, 24, 38))
        title = FONT.render("Choose Your Hat & Enter Name", True, (240,240,240))
        screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 40))
        instr = FONT.render("Type name, press Enter/Space to start. Keys 1-5 to pick hat.", True, (200,200,200))
        screen.blit(instr, (SCREEN_W//2 - instr.get_width()//2, 80))
        pygame.draw.rect(screen, (255,255,255), (SCREEN_W//2 - 200, 120, 400, 40), border_radius=6)
        pygame.draw.rect(screen, (40,40,40), (SCREEN_W//2 - 198, 122, 396, 36), border_radius=6)
        name_text = FONT.render(name if name else "Enter name...", True, (240,240,240))
        screen.blit(name_text, (SCREEN_W//2 - name_text.get_width()//2, 128))

        start_x = 80
        y = 180
        for i in range(1,6):
            box_x = start_x + (i-1)*120
            box = pygame.Rect(box_x, y, 96, 96)
            pygame.draw.rect(screen, (28,36,52), box, border_radius=8)
            cx = box_x + 48; cy = y + 36
            if i == 1:
                pygame.draw.rect(screen, (60,40,20), (cx-22, cy-12, 44, 6))
                pygame.draw.ellipse(screen, (80,50,20), (cx-18, cy-24, 36, 18))
            if i == 2:
                pygame.draw.ellipse(screen, (200,200,220), (cx-18, cy-24, 36, 18))
                pygame.draw.ellipse(screen, (60,130,200), (cx-12, cy-20, 24, 12))
            if i == 3:
                pygame.draw.ellipse(screen, (40,80,200), (cx-20, cy-26, 40, 18))
            if i == 4:
                pygame.draw.polygon(screen, (120,40,160), [(cx-18,cy-14),(cx+18,cy-14),(cx+6,cy+6),(cx-6,cy+6)])
            if i == 5:
                pygame.draw.polygon(screen, (80,20,160), [(cx,cy-28),(cx+20,cy+16),(cx-20,cy+16)])
            if hat == i:
                pygame.draw.rect(screen, (220,200,60), box, 4, border_radius=8)
            lbl = FONT.render(str(i), True, (200,200,200))
            screen.blit(lbl, (box_x + 6, y + 6))

        pygame.draw.rect(screen, (40,120,200), start_btn_rect, border_radius=8)
        start_lbl = FONT.render("START", True, (255,255,255))
        screen.blit(start_lbl, (start_btn_rect.x + (start_btn_rect.w - start_lbl.get_width())//2,
                                start_btn_rect.y + (start_btn_rect.h - start_lbl.get_height())//2))

        hint = FONT.render("Click a hat or press 1-5. Press Enter/Space or START to begin.", True, (180,180,180))
        screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, 340))

        pygame.display.flip()
        clock.tick(30)

    return name.strip(), hat

@dataclass
class Bullet:
    x: float; y: float; vx: float; vy: float; life: float; owner: str; rect: pygame.Rect; damage: int = 1
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        self.rect.x = int(self.x); self.rect.y = int(self.y)
    def draw(self, surf, camx, camy):
        sx, sy = world_to_screen((self.x, self.y), camx, camy)
        color = (255,240,140) if self.owner == "player" else (255,140,120)
        pygame.draw.rect(surf, color, (sx, sy, self.rect.w, self.rect.h), border_radius=2)

class Player:
    def __init__(self, x, y):
        self.x = x; self.y = y
        self.w = PLAYER_W; self.h = PLAYER_H
        self.vx = 0; self.vy = 0
        self.max_speed = 380
        self.accel = 4200
        self.friction = 3000
        self.jump_power = 560
        self.on_ground = False
        self.facing = 1
        self.current = "pistol"
        self.mag = WEAPONS[self.current]["mag_size"]
        self.reserve = WEAPONS[self.current]["mag_size"] * 3
        self.reloading = False; self.reload_time = 1.05; self.reload_timer = 0
        self.fire_timer = 0
        self.hp = 20
        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        self.name = ""
        self.hat = 1

    def switch(self, name):
        if name not in WEAPONS: return
        self.current = name
        self.mag = WEAPONS[name]["mag_size"]
        self.reserve = max(self.reserve, WEAPONS[name]["mag_size"]*2)

    def start_reload(self):
        if self.reloading: return
        if self.mag == WEAPONS[self.current]["mag_size"] or self.reserve <= 0: return
        self.reloading = True; self.reload_timer = 0

    def try_shoot(self):
        w = WEAPONS[self.current]
        if self.reloading or self.fire_timer > 0:
            return None
        if self.mag <= 0:
            if self.reserve > 0:
                self.start_reload()
            return None

        muzzle_x = self.x + (self.w - 8 if self.facing == 1 else -10)
        muzzle_y = self.y + self.h * 0.48

        if self.current == "shotgun":
            pellets = []
            pcount = w.get("pellets", 6)
            spread = w.get("spread", 10)
            for i in range(pcount):
                ang = math.radians(random.uniform(-spread, spread))
                speed = w["speed"]
                vx = speed * math.cos(ang) * self.facing
                vy = speed * math.sin(ang)
                rect = pygame.Rect(int(muzzle_x), int(muzzle_y)-4, 10, 6)
                pellets.append(Bullet(muzzle_x, muzzle_y-4, vx, vy, 1.2, "player", rect, damage=1))
            self.mag -= 1
            self.fire_timer = w["fire_delay"]
            return pellets, w["recoil"]

        spread = random.uniform(-6,6) if self.current == "pistol" else random.uniform(-3,3)
        ang = math.radians(spread)
        speed = w["speed"]
        vx = speed * math.cos(ang) * self.facing
        vy = speed * math.sin(ang)
        rect = pygame.Rect(int(muzzle_x), int(muzzle_y)-4, 12, 6)
        self.mag -= 1
        self.fire_timer = w["fire_delay"]
        return [Bullet(muzzle_x, muzzle_y-4, vx, vy, 2.0, "player", rect, damage=1)], w["recoil"]

    def update(self, dt, keys):
        ax = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            ax -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            ax += 1
        if ax != 0:
            self.facing = 1 if ax > 0 else -1

        target_vx = ax * self.max_speed
        if self.vx < target_vx:
            self.vx = min(target_vx, self.vx + self.accel * dt)
        elif self.vx > target_vx:
            self.vx = max(target_vx, self.vx - self.accel * dt)

        if ax == 0:
            if self.vx > 0:
                self.vx = max(0, self.vx - self.friction * dt)
            elif self.vx < 0:
                self.vx = min(0, self.vx + self.friction * dt)

        self.vy += GRAVITY * dt
        jump_pressed = keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]
        if jump_pressed and self.on_ground:
            self.vy = -self.jump_power
            self.on_ground = False

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.x = clamp(self.x, 0, WORLD_WIDTH - self.w)

        if self.y > GROUND_Y - self.h:
            self.y = GROUND_Y - self.h
            self.vy = 0
            self.on_ground = True

        self.rect.x = int(self.x); self.rect.y = int(self.y)

        if self.reloading:
            self.reload_timer += dt
            if self.reload_timer >= self.reload_time:
                to_load = min(WEAPONS[self.current]["mag_size"], self.reserve)
                self.mag = to_load
                self.reserve -= to_load
                self.reloading = False
                self.reload_timer = 0
        if self.fire_timer > 0:
            self.fire_timer -= dt

    def draw(self, surf, camx, camy):
        sx, sy = world_to_screen((self.x, self.y), camx, camy)
        pygame.draw.rect(surf, (65,130,220), (sx, sy, self.w, self.h), border_radius=8)
        armor_rect = (sx + 6, sy + 8, self.w - 12, int(self.h * 0.45))
        pygame.draw.rect(surf, (190,200,220), armor_rect, border_radius=6)
        pygame.draw.ellipse(surf, (245,220,190), (sx+10, sy-18, 28, 28))

        if self.current == "pistol":
            gw = 28
            if self.facing == 1:
                gx = sx + (self.w - 8)
            else:
                gx = sx - gw + 8
            pygame.draw.rect(surf, (190,190,190), (gx, sy+36, gw, 8))
        else:
            gw = 44
            if self.facing == 1:
                gx = sx + (self.w - 12)
            else:
                gx = sx - gw + 12
            pygame.draw.rect(surf, (40,40,40), (gx, sy+28, gw, 12))

        if getattr(self, 'name', ''):
            name_surf = FONT.render(self.name, True, (240,240,240))
            nx = sx + (self.w//2) - (name_surf.get_width()//2)
            surf.blit(name_surf, (nx, sy - 36))

        hx = sx + 10; hy = sy - 22
        if getattr(self, 'hat', 1) == 1:
            pygame.draw.rect(surf, (60,40,20), (hx-2, hy-6, 32, 6))
            pygame.draw.ellipse(surf, (80,50,20), (hx+2, hy-14, 24, 14))
        elif self.hat == 2:
            pygame.draw.ellipse(surf, (200,200,220), (hx, hy-14, 28, 12))
            pygame.draw.ellipse(surf, (70,140,200), (hx+4, hy-12, 20, 8))
        elif self.hat == 3:
            pygame.draw.ellipse(surf, (40,80,200), (hx-2, hy-16, 34, 14))
        elif self.hat == 4:
            pygame.draw.polygon(surf, (120,40,160), [(hx,hy-10),(hx+34,hy-10),(hx+22,hy+8),(hx+6,hy+8)])
        elif self.hat == 5:
            pygame.draw.polygon(surf, (80,20,160), [(hx+16,hy-28),(hx+36,hy+8),(hx-4,hy+8)])

class Enemy:
    def __init__(self, x, y, kind=1, level=1):
        self.x = x; self.y = y
        self.w = 44; self.h = 56
        self.kind = kind  # 1 walker,2 shooter,3 charger,4 katana,5 cowboy,6 dragon
        self.level = level
        # base speeds
        if kind == 1:
            self.speed = 60 + level * 6
        elif kind == 2:
            self.speed = 40 + level * 5
        elif kind == 3:
            self.speed = 120 + level * 10
        else:
            self.speed = 60 + level * 6
        if kind == 4:
            self.speed = 90 + level * 8
        if kind == 5:
            self.speed = 45 + level * 5

        # base HP
        if kind == 1:
            self.hp = 1 + level
        elif kind == 2:
            self.hp = 2 + level
        else:
            self.hp = 1 + level

        self.vy = 0
        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        self.shoot_timer = random.uniform(0,1.0)
        self.shoot_delay = max(0.9, 1.6 - level*0.12)
        self.melee_cooldown = 0.0
        if kind == 5:
            self.cowboy_shot_speed = 340 + level * 12
        self.is_boss = False
        self.is_dragon = False
        self.max_hp = self.hp

    def update(self, dt, player):
        dx = player.x - self.x
        dist = abs(dx)
        if self.kind == 1:
            if dist > 40:
                self.x += self.speed * dt * (1 if dx > 0 else -1)
        elif self.kind == 2:
            if dist > 260:
                self.x += self.speed * dt * (1 if dx > 0 else -1)
            elif dist < 140:
                self.x -= self.speed * dt * (1 if dx > 0 else -1)
            self.shoot_timer += dt
        elif self.kind == 3:
            if random.random() < 0.002:
                self.x += (self.speed * 2) * dt * (1 if dx > 0 else -1)
        elif self.kind == 4:
            if dist > 24:
                self.x += self.speed * dt * (1 if dx > 0 else -1)
            if self.melee_cooldown > 0:
                self.melee_cooldown = max(0.0, self.melee_cooldown - dt)
            if dist < 64 and self.melee_cooldown <= 0:
                self.melee_cooldown = 0.8
                self.x += (16 if dx > 0 else -16)
        elif self.kind == 5:
            if dist > 300:
                self.x += self.speed * dt * (1 if dx > 0 else -1)
            elif dist < 120:
                self.x -= self.speed * dt * (1 if dx > 0 else -1)
            self.shoot_timer += dt
        elif self.kind == 6:
            self.shoot_timer += dt

        self.vy += GRAVITY * dt
        self.y += self.vy * dt
        if self.y > GROUND_Y - self.h:
            self.y = GROUND_Y - self.h
            self.vy = 0

        self.rect.x = int(self.x); self.rect.y = int(self.y)

    def try_shoot(self, player):
        results = []
        if self.kind not in (2,5,6):
            return results
        if self.shoot_timer < self.shoot_delay:
            return results
        self.shoot_timer = 0
        dx = player.x - self.x; dy = player.y - self.y
        d = max(1, math.hypot(dx, dy))

        if self.kind == 6:  # dragon breath
            pellets = []
            pcount = 12
            spread_deg = 35
            speed = 320
            base_x = self.x + self.w/2
            base_y = self.y + self.h/2
            for i in range(pcount):
                ang = math.atan2(dy, dx) + math.radians(random.uniform(-spread_deg, spread_deg))
                vx = math.cos(ang) * speed
                vy = math.sin(ang) * speed
                rect = pygame.Rect(int(base_x), int(base_y), 16, 10)
                pellets.append(Bullet(base_x, base_y, vx, vy, 2.2, "enemy", rect, damage=3))
            return pellets
        else:
            sp = 420 if self.kind == 2 else getattr(self, 'cowboy_shot_speed', 380)
            vx = dx / d * sp; vy = dy / d * sp
            rect = pygame.Rect(int(self.x), int(self.y + self.h//2), 10, 6)
            dmg = 2 if getattr(self, 'is_boss', False) else 1
            return [Bullet(self.x, self.y + self.h//2, vx, vy, 3.0, "enemy", rect, damage=dmg)]

    def draw(self, surf, camx, camy):
        sx, sy = world_to_screen((self.x, self.y), camx, camy)
        if self.kind == 1:
            col = (190,60,60)
        elif self.kind == 2:
            col = (190,150,60)
        elif self.kind == 3:
            col = (160,40,160)
        elif self.kind == 4:
            col = (160,30,30)
        elif self.kind == 5:
            col = (180,120,70)
        elif self.kind == 6:
            col = (120,30,30)
        else:
            col = (180,180,180)

        pygame.draw.rect(surf, col, (sx, sy, self.w, self.h), border_radius=8)
        pygame.draw.ellipse(surf, (230,200,160), (sx+8, sy-16, 28, 28))

        if self.kind in (2,5):
            armor_rect = (sx + 6, sy + 8, self.w - 12, int(self.h*0.45))
            pygame.draw.rect(surf, (180,190,200), armor_rect, border_radius=6)

        if self.kind == 1:
            mx = sx + 12
            my = sy - 6
            pygame.draw.arc(surf, (40,20,10), (mx-6, my-2, 12, 8), math.radians(200), math.radians(300), 3)
            pygame.draw.arc(surf, (40,20,10), (mx+6, my-2, 12, 8), math.radians(240), math.radians(340), 3)

        if self.kind == 4:
            hx = sx + (self.w - 6)
            hy = sy + int(self.h*0.5)
            pygame.draw.line(surf, (220,220,240), (hx, hy), (hx + 44, hy - 6), 6)
            pygame.draw.line(surf, (160,160,180), (hx, hy), (hx + 44, hy - 6), 2)

        if self.kind == 3:
            pygame.draw.ellipse(surf, (200,200,220), (sx+4, sy-26, 36, 18))
            vis_rect = pygame.Rect(sx+10, sy-22, 24, 16)
            pygame.draw.ellipse(surf, (60,130,200), vis_rect)
            pygame.draw.ellipse(surf, (160,200,255), (sx+14, sy-18, 8, 6))

        if self.kind == 5:
            pygame.draw.rect(surf, (60,40,20), (sx+6, sy-22, 32, 6))
            pygame.draw.ellipse(surf, (80,50,20), (sx+10, sy-30, 24, 12))

        if getattr(self, 'is_boss', False):
            label_text = "DRAGON" if getattr(self, 'is_dragon', False) else "BOSS"
            lbl = FONT.render(label_text, True, (220,40,40))
            surf.blit(lbl, (sx + (self.w//2) - lbl.get_width()//2, sy - 48))
            bar_w = int(self.w * 1.5)
            bar_h = 10
            bx = sx + (self.w//2) - (bar_w//2)
            by = sy - 36
            pygame.draw.rect(surf, (60,60,60), (bx, by, bar_w, bar_h), border_radius=4)
            max_hp = getattr(self, 'max_hp', getattr(self, 'hp', 1))
            if max_hp <= 0:
                max_hp = 1
            fill_w = int(bar_w * max(0.0, min(1.0, self.hp / max_hp)))
            pygame.draw.rect(surf, (200,40,40), (bx, by, fill_w, bar_h), border_radius=4)

class HealthPickup:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.w = 28
        self.h = 28
        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        self.t = 0.0
    def update_rect(self):
        self.rect.x = int(self.x); self.rect.y = int(self.y)
    def draw(self, surf, camx, camy):
        self.t += 0.04
        bob = math.sin(self.t) * 4
        sx = int(self.x - camx); sy = int(self.y - camy + bob)
        pygame.draw.circle(surf, (120,20,30), (sx + 8, sy + 8), 9)
        pygame.draw.circle(surf, (120,20,30), (sx + 20, sy + 8), 9)
        pygame.draw.polygon(surf, (120,20,30), [(sx + 2, sy + 14), (sx + 26, sy + 14), (sx + 14, sy + 28)])
        pygame.draw.circle(surf, (220,40,60), (sx + 8, sy + 6), 7)
        pygame.draw.circle(surf, (220,40,60), (sx + 20, sy + 6), 7)
        pygame.draw.polygon(surf, (220,40,60), [(sx + 4, sy + 12), (sx + 24, sy + 12), (sx + 14, sy + 26)])
        pygame.draw.circle(surf, (255,160,180), (sx + 10, sy + 5), 3)

class Game:
    def __init__(self):
        self.player = Player(180, GROUND_Y - PLAYER_H)
        self.bullets = []
        self.enemy_bullets = []
        self.particles = []
        self.level = 1
        self.max_levels = 10
        self.enemies = []
        self.next_level_timer = 0.0
        self.running = True
        self.cam_x = 0
        self.camera_shake = 0.0
        self.prev_mouse = False
        self.prev_z = False
        self.pickups = []
        self.spawn_level(self.level)

    def spawn_level(self, n):
        self.enemies = []
        count = 3 + n
        start_x = int(clamp(int(self.player.x) + 800, 100, WORLD_WIDTH - 400))
        spacing = 420
        for i in range(count):
            ex = start_x + i * spacing + random.randint(-120, 120) + (n-1) * 30
            ex = int(clamp(ex, 100, WORLD_WIDTH - 200))
            ey = GROUND_Y - 80
            kind = (i % 5) + 1
            self.enemies.append(Enemy(ex, ey, kind=kind, level=n))

        if n == 5:
            bx = int(clamp(int(self.player.x) + 1200, 200, WORLD_WIDTH - 800))
            by = GROUND_Y - 160
            boss = Enemy(bx, by, kind=2, level=n)
            boss.w *= 2; boss.h *= 2
            normal_hp = 1 + n
            boss.max_hp = normal_hp * 3
            boss.hp = boss.max_hp
            boss.is_boss = True
            boss.speed = max(40, boss.speed * 0.6)
            boss.rect = pygame.Rect(int(boss.x), int(boss.y), boss.w, boss.h)
            self.enemies.append(boss)

        if n == 10:
            dx = int(clamp(int(self.player.x) + 1400, 200, WORLD_WIDTH - 1000))
            dragon = Enemy(dx, GROUND_Y - PLAYER_H*3, kind=6, level=n)
            dragon.w *= 3; dragon.h *= 3
            normal_hp = 1 + n
            dragon.max_hp = normal_hp * 5
            dragon.hp = dragon.max_hp
            dragon.is_boss = True
            dragon.is_dragon = True
            dragon.speed = max(20, dragon.speed * 0.4)
            dragon.shoot_delay = 2.6
            dragon.rect = pygame.Rect(int(dragon.x), int(dragon.y), dragon.w, dragon.h)
            self.enemies.append(dragon)

        try:
            px = getattr(self.player, "x", 0)
            new_px = clamp(int(px - 600), 50, WORLD_WIDTH - self.player.w - 50)
            self.player.x = new_px
            self.player.rect.x = int(self.player.x)
            self.cam_x = int(clamp(self.player.x - (RENDER_W/2), 0, max(0, WORLD_WIDTH - RENDER_W)))
        except Exception:
            pass
        try:
            pick_x = int(clamp(int(self.player.x) + 700 + random.randint(-120,120), 80, WORLD_WIDTH - 80))
            pick_y = GROUND_Y - 38
            hp = HealthPickup(pick_x, pick_y)
            hp.update_rect()
            self.pickups[:] = [hp]
        except Exception:
            pass

    def update(self, dt, keys):
        mouse_down = pygame.mouse.get_pressed()[0]
        z_down = keys[pygame.K_z] or keys[pygame.K_LCTRL]
        new_click = (mouse_down and not self.prev_mouse) or (z_down and not self.prev_z)
        self.prev_mouse = mouse_down; self.prev_z = z_down

        w = WEAPONS[self.player.current]
        if w["auto"]:
            if mouse_down or z_down:
                res = self.player.try_shoot()
                if res:
                    out_bullets, recoil = res
                    for b in out_bullets:
                        self.bullets.append(b)
                    self.camera_shake = min(1.2, self.camera_shake + recoil * 0.0015)
                    for _ in range(6):
                        if out_bullets:
                            b0 = out_bullets[0]
                            self.particles.append([b0.x, b0.y, random.uniform(-200,200), random.uniform(-320,-60), 0.35])
        else:
            if new_click:
                res = self.player.try_shoot()
                if res:
                    out_bullets, recoil = res
                    for b in out_bullets:
                        self.bullets.append(b)
                    self.camera_shake = min(1.2, self.camera_shake + recoil * 0.0015)
                    for _ in range(8):
                        if out_bullets:
                            b0 = out_bullets[0]
                            self.particles.append([b0.x, b0.y, random.uniform(-220,220), random.uniform(-340,-80), 0.35])

        if keys[pygame.K_r]:
            self.player.start_reload()
        if keys[pygame.K_1]:
            self.player.switch("pistol")
        if keys[pygame.K_2]:
            self.player.switch("rifle")
        if keys[pygame.K_3]:
            self.player.switch("shotgun")

        self.player.update(dt, keys)

        for e in list(self.enemies):
            e.update(dt, self.player)
            nb = e.try_shoot(self.player)
            if nb:
                for b in nb:
                    self.enemy_bullets.append(b)

        for b in list(self.bullets):
            b.update(dt)
            if b.life <= 0 or b.x < -100 or b.x > WORLD_WIDTH + 100:
                try: self.bullets.remove(b)
                except: pass
                continue
            hit = None
            for e in list(self.enemies):
                if b.rect.colliderect(e.rect):
                    e.hp -= getattr(b, 'damage', 1)
                    hit = e
                    try: self.bullets.remove(b)
                    except: pass
                    break
            if hit:
                if hit.hp <= 0:
                    try: self.enemies.remove(hit)
                    except: pass
                    for _ in range(16):
                        self.particles.append([hit.x + hit.w/2, hit.y + hit.h/2, random.uniform(-300,300), random.uniform(-420,-80), 0.9])

        for eb in list(self.enemy_bullets):
            eb.update(dt)
            if eb.life <= 0:
                try: self.enemy_bullets.remove(eb)
                except: pass
                continue
            if eb.rect.colliderect(self.player.rect):
                self.player.hp -= getattr(eb, 'damage', 1)
                try: self.enemy_bullets.remove(eb)
                except: pass
                if self.player.hp <= 0:
                    print("YOU DIED")
                    self.running = False
                    return

        for p in list(self.particles):
            p[0] += p[2] * dt; p[1] += p[3] * dt; p[3] += GRAVITY * dt; p[4] -= dt
            if p[4] <= 0:
                try: self.particles.remove(p)
                except: pass

        for e in list(self.enemies):
            if e.rect.colliderect(self.player.rect):
                if e.kind == 4:
                    self.player.hp -= 2
                    self.player.x -= 24 if e.x > self.player.x else -24
                else:
                    self.player.hp -= 1
                try: self.enemies.remove(e)
                except: pass
                if self.player.hp <= 0:
                    print("YOU DIED")
                    self.running = False
                    return

        for e in list(self.enemies):
            if e.kind == 4:
                dx = abs(self.player.x - e.x)
                dy = abs(self.player.y - e.y)
                if dx < 48 and dy < 30 and getattr(e, 'melee_cooldown', 0) > 0:
                    if e.melee_cooldown > 0.6:
                        self.player.hp -= 2
                        e.melee_cooldown = 0.4
                        if self.player.hp <= 0:
                            print("YOU DIED")
                            self.running = False
                            return

        # FIXED: Pickup collection - separate from level progress
        collected = False
        for pu in list(self.pickups):
            pu.update_rect()
            if pu.rect.colliderect(self.player.rect):
                self.player.hp += 1
                self.pickups.remove(pu)
                collected = True
                for _ in range(8):
                    self.particles.append([pu.x + pu.w/2, pu.y + pu.h/2, random.uniform(-180,180), random.uniform(-300,-60), 0.6])

        # FIXED: Level progression - now OUTSIDE pickup loop, triggers on no enemies
        if not self.enemies and self.next_level_timer == 0.0:
            self.next_level_timer = 2.0  # brief pause
        if self.next_level_timer > 0:
            self.next_level_timer -= dt
            if self.next_level_timer <= 0:
                if self.level < self.max_levels:
                    self.level += 1
                    self.spawn_level(self.level)
                    self.player.reserve += 12
                    self.next_level_timer = 0.0
                else:
                    print("YOU WIN! All levels cleared.")
                    self.running = False
                    return

        target_cam_x = int(self.player.x - (RENDER_W / 2))
        target_cam_x = clamp(target_cam_x, 0, max(0, WORLD_WIDTH - RENDER_W))
        self.cam_x = getattr(self, "cam_x", target_cam_x)
        self.cam_x += (target_cam_x - self.cam_x) * clamp(10 * dt, 0, 1)
        self.camera_shake = max(0.0, self.camera_shake - 2.8 * dt)

    def draw(self, surface):
        render = pygame.Surface((RENDER_W, RENDER_H))
        render.fill((135,200,255))
        camx = int(getattr(self, "cam_x", 0) + (random.uniform(-1,1) * self.camera_shake * 28))
        camy = 0

        for i in range(-1, 12):
            hx = i * 900 - int(camx * 0.2) % 900
            pygame.draw.ellipse(render, (40,120,70), (hx, RENDER_H - 380, 1400, 520))

        pygame.draw.rect(render, (80,200,110), (-camx, GROUND_Y, WORLD_WIDTH, RENDER_H - GROUND_Y))

        for e in self.enemies:
            e.draw(render, camx, camy)
        for b in self.bullets:
            b.draw(render, camx, camy)
        for pu in self.pickups:
            pu.draw(render, camx, camy)
        for eb in self.enemy_bullets:
            eb.draw(render, camx, camy)
        self.player.draw(render, camx, camy)

        for p in self.particles:
            sx = int(p[0] - camx); sy = int(p[1] - camy)
            s = max(1, int(6 * p[4]))
            surf = pygame.Surface((s, s), pygame.SRCALPHA)
            surf.fill((255,220,140, int(255 * clamp(p[4], 0, 1))))
            render.blit(surf, (sx, sy))

        draw_text(render, f"Level: {self.level}/{self.max_levels}", 20, 16)
        draw_text(render, f"HP: {self.player.hp}", 20, 40)
        draw_text(render, f"Weapon: {self.player.current.upper()}  Ammo: {self.player.mag}/{self.player.reserve}", 20, 64)
        draw_text(render, "Press 1:Pistol  2:Rifle  3:Shotgun  (Left click to fire, R to reload)", 20, 88)

        scaled = pygame.transform.smoothscale(render, (SCREEN_W, SCREEN_H))
        surface.blit(scaled, (0,0))

def main():
    name, hat = start_menu()  # FIXED: Now calls start_menu properly
    game = Game()
    game.player.name = name
    game.player.hat = hat

    game.player.x = 200
    game.player.y = GROUND_Y - game.player.h
    game.player.rect.x = int(game.player.x); game.player.rect.y = int(game.player.y)

    while game.running:
        dt = clock.tick(FPS) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                game.running = False
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                game.running = False

        keys = pygame.key.get_pressed()
        game.update(dt, keys)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()
    print("Thanks for playing!")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")  # Pause to see error