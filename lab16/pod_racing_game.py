#Assisted with Claude
"""
Controls:
  SPACE      pause / resume
  R          restart
  ESC / Q    quit
"""
from dataclasses import dataclass, field
from typing import Callable
import pygame

# ---------------------------------------------------------------- simulation

TRACK_LENGTH = 1500   # metres
SIM_DT = 1            # fixed simulation step in seconds (keeps t integral)
SIM_SPEED = 10        # simulated seconds per real second


@dataclass
class Pod:
    name: str
    velocity_at: Callable[[float], float]
    color: tuple = (255, 255, 255)

    # per-race state
    distance: float = field(default=0.0, init=False)
    velocity: float = field(default=0.0, init=False)
    finish_time: float | None = field(default=None, init=False)
    trail: list = field(default_factory=list, init=False)

    def reset(self):
        self.distance = 0.0
        self.velocity = self.velocity_at(0)
        self.finish_time = None
        self.trail.clear()

    def step(self, t, dt):
        """Advance one step using the same trapezoid rule as the original."""
        if self.finish_time is not None:
            return
        v_t = self.velocity_at(t)
        v_next = self.velocity_at(t + dt)
        prev = self.distance
        self.distance += ((v_t + v_next) / 2) * dt
        self.velocity = v_next
        if self.distance >= TRACK_LENGTH:
            # interpolate the exact finish moment inside this step
            span = self.distance - prev
            frac = (TRACK_LENGTH - prev) / span if span else 1
            self.finish_time = t + dt * frac
            self.distance = TRACK_LENGTH


def make_racers():
    return [
        Pod("Solid Performer", lambda t: t if t < 20 else 20, (80, 180, 255)),
        Pod("Slow Starter", lambda t: 0 if t < 30 else min(25, (t - 30) / 2), (120, 220, 120)),
        Pod("To Infinity and Beyond", lambda t: t * 0.75, (255, 210, 70)),
        Pod("Jerky", lambda t: 15 if (t // 10) % 2 == 0 else -5, (255, 120, 120)),
        Pod("Shroom", lambda t: -10 if t % 3 == 0 else 20, (200, 130, 255)),
        Pod("Vincent", lambda t: 200 if t % 117 == 0 else 5, (255, 160, 60)),
    ]


# ------------------------------------------------------------------ drawing

W, H = 1240, 660
TRACK_X0, TRACK_X1 = 200, 920
LANE_TOP, LANE_H = 110, 76
BG = (18, 20, 28)
LANE_A, LANE_B = (30, 34, 46), (35, 40, 54)
TEXT = (230, 232, 240)
DIM = (140, 146, 165)


def x_for(distance):
    frac = max(0.0, min(1.0, distance / TRACK_LENGTH))
    return TRACK_X0 + frac * (TRACK_X1 - TRACK_X0)


def draw_pod(screen, pod, cx, cy):
    body = pygame.Rect(0, 0, 46, 22)
    body.center = (cx, cy)
    # engine flame (forward) or reverse thrust (backward)
    if pod.finish_time is None and abs(pod.velocity) > 0.5:
        length = min(30, abs(pod.velocity) * 0.9)
        direction = -1 if pod.velocity > 0 else 1
        fx = body.left if direction < 0 else body.right
        pts = [(fx, cy - 6), (fx + direction * length, cy), (fx, cy + 6)]
        pygame.draw.polygon(screen, (255, 150, 40) if pod.velocity > 0 else (90, 170, 255), pts)
    pygame.draw.rect(screen, pod.color, body, border_radius=11)
    pygame.draw.rect(screen, (255, 255, 255), body, width=2, border_radius=11)
    cockpit = pygame.Rect(0, 0, 14, 10)
    cockpit.center = (cx + 8, cy - 1)
    pygame.draw.ellipse(screen, (20, 24, 34), cockpit)


def draw_track(screen, fonts, pods):
    n = len(pods)
    # lanes
    for i, pod in enumerate(pods):
        y = LANE_TOP + i * LANE_H
        pygame.draw.rect(screen, LANE_A if i % 2 == 0 else LANE_B,
                         (TRACK_X0 - 10, y, TRACK_X1 - TRACK_X0 + 40, LANE_H))
        label = fonts["small"].render(pod.name, True, pod.color)
        screen.blit(label, (16, y + LANE_H // 2 - label.get_height() // 2))

    # distance markers
    step = 250
    for d in range(0, TRACK_LENGTH + 1, step):
        x = x_for(d)
        pygame.draw.line(screen, (60, 66, 86), (x, LANE_TOP), (x, LANE_TOP + n * LANE_H), 1)
        lbl = fonts["tiny"].render(f"{d}m", True, DIM)
        screen.blit(lbl, (x - lbl.get_width() // 2, LANE_TOP - 22))

    # start / finish lines (checkered finish)
    pygame.draw.line(screen, (90, 220, 120), (TRACK_X0, LANE_TOP),
                     (TRACK_X0, LANE_TOP + n * LANE_H), 3)
    fx = TRACK_X1
    sq = 8
    for row in range(n * LANE_H // sq):
        for col in range(2):
            c = (240, 240, 240) if (row + col) % 2 == 0 else (20, 20, 20)
            pygame.draw.rect(screen, c, (fx + col * sq, LANE_TOP + row * sq, sq, sq))


def draw_pods(screen, fonts, pods):
    for i, pod in enumerate(pods):
        cy = LANE_TOP + i * LANE_H + LANE_H // 2
        # trail
        if len(pod.trail) > 1:
            pts = [(x_for(d), cy) for d in pod.trail]
            pygame.draw.lines(screen, tuple(int(c * 0.45) for c in pod.color), False, pts, 2)
        draw_pod(screen, pod, int(x_for(pod.distance)), cy)
        # live speed readout
        if pod.finish_time is None:
            txt = f"{pod.velocity:6.1f} m/s"
            col = TEXT if pod.velocity >= 0 else (255, 110, 110)
        else:
            txt = "FINISHED"
            col = (120, 230, 140)
        s = fonts["tiny"].render(txt, True, col)
        screen.blit(s, (TRACK_X1 + 40, cy - s.get_height() // 2 + 2) if False else
                    (x_for(pod.distance) - s.get_width() // 2, cy + 16))


def draw_leaderboard(screen, fonts, pods, sim_time):
    x0, y0 = 1010, LANE_TOP - 30
    pygame.draw.rect(screen, (26, 30, 42), (x0 - 14, y0 - 10, 240, 40 + len(pods) * 44),
                     border_radius=10)
    screen.blit(fonts["med"].render("Leaderboard", True, TEXT), (x0, y0))

    finished = sorted((p for p in pods if p.finish_time is not None), key=lambda p: p.finish_time)
    running = sorted((p for p in pods if p.finish_time is None), key=lambda p: -p.distance)
    medals = [(255, 215, 0), (200, 205, 215), (205, 127, 50)]
    for rank, pod in enumerate(finished + running, start=1):
        y = y0 + 12 + rank * 44 - 10
        col = medals[rank - 1] if pod.finish_time is not None and rank <= 3 else DIM
        screen.blit(fonts["med"].render(f"{rank}", True, col), (x0, y))
        pygame.draw.circle(screen, pod.color, (x0 + 38, y + 12), 7)
        screen.blit(fonts["tiny"].render(pod.name[:18], True, TEXT), (x0 + 52, y - 2))
        sub = (f"{pod.finish_time:6.1f}s" if pod.finish_time is not None
               else f"{max(pod.distance, 0):6.0f} m")
        screen.blit(fonts["tiny"].render(sub, True, DIM), (x0 + 52, y + 14))


def draw_hud(screen, fonts, sim_time, paused, done):
    screen.blit(fonts["big"].render("POD RACING", True, TEXT), (16, 16))
    status = "FINISHED" if done else ("PAUSED" if paused else "RACING")
    info = f"t = {sim_time:6.1f}s    {status}"
    screen.blit(fonts["med"].render(info, True, DIM), (16, 62))
    help_txt = "SPACE pause   R restart   ESC quit"
    screen.blit(fonts["tiny"].render(help_txt, True, DIM), (16, H - 28))


# --------------------------------------------------------------------- main

def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Pod Race")
    clock = pygame.time.Clock()
    fonts = {
        "big": pygame.font.SysFont("arial", 40, bold=True),
        "med": pygame.font.SysFont("arial", 22, bold=True),
        "small": pygame.font.SysFont("arial", 18, bold=True),
        "tiny": pygame.font.SysFont("arial", 14),
    }

    pods = make_racers()

    def restart():
        for p in pods:
            p.reset()
        return 0.0, 0.0  # sim_time, accumulator

    sim_time, acc = restart()
    paused = False
    running = True

    while running:
        real_dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    sim_time, acc = restart()

        done = all(p.finish_time is not None for p in pods)

        if not paused and not done:
            acc += real_dt * SIM_SPEED
            while acc >= SIM_DT and not done:
                for p in pods:
                    p.step(sim_time, SIM_DT)
                    if p.finish_time is None and (not p.trail or abs(p.trail[-1] - p.distance) > 3):
                        p.trail.append(p.distance)
                sim_time += SIM_DT
                acc -= SIM_DT
                done = all(p.finish_time is not None for p in pods)

        screen.fill(BG)
        draw_track(screen, fonts, pods)
        draw_pods(screen, fonts, pods)
        draw_leaderboard(screen, fonts, pods, sim_time)
        draw_hud(screen, fonts, sim_time, paused, done)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
