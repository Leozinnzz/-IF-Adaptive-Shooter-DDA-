import pygame 

WIDTH = 1920
HEIGHT = 1080

TIME_SCALE = 1.0

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_BLUE = (17, 17, 50)
IF_GREEN = (0, 166, 81)
RED = (255, 60, 60)


def init_display():
    global MONITOR_WIDTH, MONITOR_HEIGHT, WIDTH, HEIGHT
    info = pygame.display.Info()
    MONITOR_WIDTH = info.current_w
    MONITOR_HEIGHT = info.current_h

    WIDTH = int(MONITOR_WIDTH * 0.85)
    HEIGHT = int(WIDTH * (9 / 16))

    if HEIGHT > int(MONITOR_HEIGHT * 0.85):
        HEIGHT = int(MONITOR_HEIGHT * 0.85)
        WIDTH = int(HEIGHT * (16 / 9))

def scale_x(ratio):
    return int(WIDTH * ratio)

def scale_y(ratio):
    return int(HEIGHT * ratio)