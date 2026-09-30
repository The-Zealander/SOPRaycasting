#TODO create stopwatch til calc af ftf times sammenligned med ray antal.
#TODO in game settings, med ray slider.

import pygame  # game library: window, drawing, keyboard input
import sys     # used to exit the program cleanly
import math    # sin, cos and pi for angles

pygame.init()


# settings / configs
SCREEN_HEIGHT = 480
SCREEN_WIDTH = SCREEN_HEIGHT * 2               # window is two squares side by side: minimap on the left, 3D view on the right
MAP_SIZE = 16                                  # the map is 16 x 16 tiles
TILE_SIZE = ((SCREEN_WIDTH / 2) / MAP_SIZE)    # pixel size of one tile on the minimap (480 / 16 = 30)
MAX_DEPTH = int(MAP_SIZE * TILE_SIZE)          # furthest distance a ray will travel before giving up
FOV = math.pi / 3                              # field of view: pi/3 radians = 60 degrees
HALF_FOV = FOV / 2                             # 30 degrees to each side of where the player looks
CASTED_RAYS = 16                              # how many rays we shoot per frame (= how many wall slices we draw)
STEP_ANGLE = FOV / CASTED_RAYS                 # angle between two neighbouring rays
SCALE = (SCREEN_WIDTH / 2) / CASTED_RAYS       # pixel width of each wall slice in the 3D view (480 / 120 = 4)
speed = 2
FPS = 60

# player starts in the middle of the minimap, looking in direction pi
player_x = (SCREEN_WIDTH / 2) / 2
player_y = (SCREEN_WIDTH / 2) / 2
player_angle = math.pi

#colors (red, green, blue), each 0-255
red = (255, 0, 0)
green = (0, 255, 0)
blue = (0, 0, 255)
white = (255, 255, 255)
black = (0, 0, 0)
grey = (100, 100, 100)
yellow = (255, 255, 0)
dark_green = (0, 50, 0)
orange = (255, 165, 0)
purple = (128, 0, 128)
pink = (255, 105, 180)
cyan = (0, 255, 255)
magenta = (255, 0, 255)
brown = (139, 69, 19)
light_grey = (200, 200, 200)
dark_grey = (40, 40, 40)
dark_blue = (0, 0, 60)
dark_red = (60, 0, 0)
forest_green = (34, 139, 34)
moss_green = (60, 80, 30)
bark_brown = (70, 45, 25)
night_sky = (10, 10, 30)
moonlight = (200, 210, 255)
flashlight_yellow = (255, 240, 180)


# map, # for block, space for no wall
# It's written as 16 lines but Python joins them into ONE long string of 256 characters.
# To find tile (row, col) we use the index: row * MAP_SIZE + col
# Every line must be exactly 16 characters, and the player starts at row 8, col 8 (keep that empty!)
MAP = (
    '################'
    '#      #       #'
    '#  ##  #   ##  #'
    '#  #       #   #'
    '#     ##       #'
    '###    #   #   #'
    '#      #   ##  #'
    '#  #           #'
    '#  #         ###'
    '#    #         #'
    '#    #   ##    #'
    '#  ###   #     #'
    '#        #  #  #'
    '#   ##      #  #'
    '#   #          #'
    '################'
)

# create the window
win = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

pygame.display.set_caption("Raycasting DEMO - the doomed forester")

# clock is used to limit the game to 60 frames per second
clock = pygame.time.Clock()

# rendering minimap
def draw_map():
    # draw every tile. Both walls and empty tiles are black, so the map starts out
    # hidden in darkness - walls only show up once a ray (the "flashlight") hits them.
    for row in range(MAP_SIZE):
        for col in range(MAP_SIZE):
            square = row * MAP_SIZE + col  # position of this tile in the MAP string

            pygame.draw.rect(
                win,
                (black) if MAP[square] == '#' else (black),
                (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE - 2, TILE_SIZE - 2)  # -2 leaves a small gap between tiles

            )
    pygame.draw.circle(win, (black), (int(player_x), int(player_y)), 6)  # player marker outline
    pygame.draw.circle(win, (white), (int(player_x), int(player_y)), 4) #player marker
    # three green lines: the middle one is where the player looks,
    # the other two show the left and right edges of the field of view.
    # (-sin, +cos) turns an angle into a direction to move in.
    pygame.draw.line(win, (green), (player_x, player_y),
                     (player_x - math.sin(player_angle) * 50, player_y + math.cos(player_angle) * 50), 3)
    pygame.draw.line(win, (green), (player_x, player_y), (player_x - math.sin(player_angle - HALF_FOV) * 50,
                                                              player_y + math.cos(player_angle - HALF_FOV) * 50), 3)
    pygame.draw.line(win, (green), (player_x, player_y), (player_x - math.sin(player_angle + HALF_FOV) * 50,
                                                              player_y + math.cos(player_angle + HALF_FOV) * 50), 3)

# ray functions for determining depth
# Idea: for every ray, walk forward from the player one pixel at a time until we hit a wall.
# The distance we walked tells us how far away the wall is, and that decides how tall
# (and how bright) to draw it in the 3D view.
def cast_rays():
    start_angle = player_angle - HALF_FOV  # first ray starts at the left edge of the view

    for ray in range(CASTED_RAYS):
        # step along the ray, 1 pixel further each time
        for depth in range(MAX_DEPTH):
            # the point on the ray that is 'depth' pixels away from the player
            target_x = player_x - math.sin(start_angle) * depth
            target_y = player_y + math.cos(start_angle) * depth
            # which tile is that point in?
            col = int(target_x / TILE_SIZE)
            row = int(target_y / TILE_SIZE)

            square = row * MAP_SIZE + col
            (target_y / TILE_SIZE) * MAP_SIZE + target_x / TILE_SIZE  # leftover from the template, does nothing
            if MAP[square] == '#':
                # hit a wall! light it up white on the minimap (the flashlight reveals it)
                pygame.draw.rect(win, (white), (col * TILE_SIZE,
                                                    row * TILE_SIZE,
                                                    TILE_SIZE - 2,
                                                    TILE_SIZE - 2))
                # draw the ray itself on the minimap as a grey beam of light
                pygame.draw.line(win, (grey), (player_x, player_y), (target_x, target_y))

                # wall brightness: max 50 up close, fading toward 0 the further away it is.
                # This low max value is what makes it feel dark, like a weak flashlight.
                color = 50 / (1 + depth * depth * 0.0001)

                # fix the "fisheye" effect: rays at the edges travel further than the middle
                # ray to reach the same flat wall, so we shorten them based on their angle
                depth *= math.cos(player_angle - start_angle)

                # the closer the wall, the taller it looks (+0.0001 avoids dividing by zero)
                # 350 * TILE_SIZE keeps walls the same size no matter how big the map is
                # (it's the original 21000 when tiles were 60 pixels)
                wall_height = (350 * TILE_SIZE) / (depth + 0.0001)

                # meant to cap the wall height at the screen height, but '==' only compares
                # and does nothing - it should be '=' to actually work
                if wall_height > SCREEN_HEIGHT: wall_height == SCREEN_HEIGHT

                # draw one vertical slice of wall in the 3D view (right half of the window),
                # centered vertically on the screen
                pygame.draw.rect(win, (color, color, color),
                                 (SCREEN_HEIGHT + ray * SCALE, (SCREEN_HEIGHT / 2) - wall_height / 2, SCALE,
                                  wall_height))

                break  # this ray is done, move on to the next one

        start_angle += STEP_ANGLE  # turn a little to the right for the next ray


forward = True  # remembers if the last move was forward or backward (used for wall collision)

# main game loop - runs once per frame, forever
while True:
    # close the program when the window's X button is clicked
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)

    # collision: find which tile the player is standing in
    col = int(player_x / TILE_SIZE)
    row = int(player_y / TILE_SIZE)

    square = row * MAP_SIZE + col
    (player_y / TILE_SIZE) * MAP_SIZE + player_x / TILE_SIZE  # leftover from the template, does nothing
    # if the player walked into a wall, push them back the way they came
    if MAP[square] == '#':
        if forward == True:
            player_x -= -math.sin(player_angle) * 5
            player_y -= math.cos(player_angle) * 5
        else:
            player_x += -math.sin(player_angle) * 5
            player_y += math.cos(player_angle) * 5

    # clear the screen by painting over last frame
    pygame.draw.rect(win, (black), (0, 0, SCREEN_HEIGHT, SCREEN_HEIGHT)) #grid on minimap

    pygame.draw.rect(win, (dark_green), (480, SCREEN_HEIGHT / 2, SCREEN_HEIGHT, SCREEN_HEIGHT)) # floor color (bottom half of 3D view)
    pygame.draw.rect(win, (black), (480, -SCREEN_HEIGHT / 2, SCREEN_HEIGHT, SCREEN_HEIGHT)) # roof color (top half of 3D view)

    draw_map()   # draw the minimap
    cast_rays()  # shoot the rays and draw the walls
    keys = pygame.key.get_pressed()
# movement
    # left/right arrows turn the player
    if keys[pygame.K_LEFT]: player_angle -= 0.1
    if keys[pygame.K_RIGHT]: player_angle += 0.1
    # up/down arrows move 5 pixels forward/backward in the direction the player faces
    if keys[pygame.K_UP]:
        forward = True
        player_x += -math.sin(player_angle) * speed
        player_y += math.cos(player_angle) * speed
    if keys[pygame.K_DOWN]:
        forward = False
        player_x -= -math.sin(player_angle) * speed
        player_y -= math.cos(player_angle) * speed

    clock.tick(FPS)  # wait so the game runs at max 30 frames per second

    # show the current FPS in the top-left corner
    fps = str(int(clock.get_fps()))
    font = pygame.font.SysFont('Monospace', 30)
    textsurface = font.render(fps, False, (white))
    win.blit(textsurface, (0, 0))
    pygame.display.flip()  # show everything we drew this frame on screen
