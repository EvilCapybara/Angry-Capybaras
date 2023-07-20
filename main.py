
'''
Angry Capybaras Game
'''

import os
import sys
import math
import arcade
import pygame
import time
import pymunk as pm
import pymunk.pygame_util
from level import Level
from character import Capybara
from pymunk.vec2d import Vec2d

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 675
SCREEN_TITLE = 'Angry Capybaras Game'

PlAYER_SCALING = 1.3
SLING_SCALING = 0.75

sling_x, sling_y = 300, 200
x_capybara, y_capybara = 400, 300

arcade.open_window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
arcade.start_render()

pm.pygame_util.positive_y_is_up = True

background = arcade.load_texture('resources/backgrounds/winter_forest.png')
arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, background)

player_capybara = arcade.load_texture('resources/player_sprites/christmas_capybara.png', flipped_horizontally=True)
arcade.draw_texture_rectangle(x_capybara, y_capybara, player_capybara.size[0] * PlAYER_SCALING,
                              player_capybara.size[1] * PlAYER_SCALING, player_capybara)

sling = arcade.load_texture('resources/sling.png')
arcade.draw_texture_rectangle(sling_x, sling_y, sling.size[0] * SLING_SCALING, sling.size[1] * SLING_SCALING, sling)

arcade.finish_render()
arcade.run()


running = True

space = pm.Space()
space.gravity = 0.0, -700.0

pelicans = []
capybaras = []
balls = []
polys = []
beams = []
columns = []
poly_points = []
ball_number = 0
polys_dict = {}
mouse_distance = 0
rope_length = 90
angle = 0
x_mouse = 0
y_mouse = 0

count = 0
left_mouse_pressed = False
w_pressed = False
s_pressed = False
n_pressed = False
escape_pressed = False
t1 = 0
tick_to_next_circle = 10

RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)

sling_x, sling_y = 300, 200
sling2_x, sling2_y = (sling_x - 20) * SLING_SCALING, sling_y

score = 0

game_state = 0

capybara_path = []

counter = 0

restart_counter = False
bonus_score_once = True
#
# bold_font = pygame.font.SysFont('arial', 20, bold=True)
# bold_font2 = pygame.font.SysFont('arial', 30, bold=True)
# bold_font3 = pygame.font.SysFont('arial', 50, bold=True)

wall = False

# Static Floor
static_body_floor = pm.Body(body_type=pm.Body.STATIC)
static_line1 = pm.Segment(body=static_body_floor, a=(0.0, 60.0), b=(1200.0, 60.0), radius=1.0)      # static_lines
static_line2 = pm.Segment(body=static_body_floor, a=(1200.0, 060.0), b=(1200.0, 800.0), radius=1.0) # static_lines1

static_lines = list()
static_lines.append(static_line1)
static_lines.append(static_line2)
for line in static_lines:
    line.elasticity = 0.95
    line.friction = 1
    line.collision_type = 3

space.add(static_line1)   # space.add(static_lines)


def positive_axis_y(hit_box_coords: tuple) -> tuple:
    return Vec2d(int(hit_box_coords[0]), int(-hit_box_coords[1] + 600))


def endpoints_to_vector(p0: tuple, p1: tuple) -> Vec2d:
    a = p1[0] - p0[0]
    b = p1[1] - p0[1]

    return Vec2d(a, b)


def normalize_vector(vector: Vec2d) -> tuple:
    h = math.sqrt(pow(vector.x, 2) + pow(vector.y, 2))

    if h == 0:
        h = 1e-15

    unit_x = vector.x / h
    unit_y = vector.y / h

    return unit_x, unit_y


def length_of_vector(vector: Vec2d) -> float:
    return vector.__abs__()


def sling_action():
    # to change pos of sling or catapult
    global mouse_distance
    global rope_length
    global angle
    global x_mouse
    global y_mouse
    global x_capybara
    global y_capybara

    # fix capy to the sling rope
    v = endpoints_to_vector((sling_x, sling_y), (x_mouse, y_mouse))

    unit_x, unit_y = normalize_vector(v) # unit_x = uv1, unit_y = uv2

    mouse_distance = length_of_vector(v)

    pu = (unit_x * rope_length + sling_x, unit_y * rope_length + sling_y)

    bigger_rope = 102

    x_capybara = x_mouse #- 20
    y_capybara = y_mouse #- 20

    if mouse_distance > rope_length:
        pux, puy = pu

        pux -= 20
        puy -= 20

        pu1 = pux, puy
        # arcade.draw_lrwh_rectangle_textured(bottom_left_x=pux, bottom_left_y=puy,
        #                                     width=player_capybara.width, height=player_capybara.height,
        #                                     texture=player_capybara)

        sling_nest_bigger = (unit_x * bigger_rope + sling_x, unit_y * bigger_rope + sling_y)

        # 1st rope
        arcade.draw_line(start_x=sling2_x, start_y=sling2_y, end_x=sling_nest_bigger[0], end_y=sling_nest_bigger[1],
                         color=arcade.color.BLACK, line_width=5)

        arcade.draw_lrwh_rectangle_textured(bottom_left_x=pux, bottom_left_y=puy,
                                            width=player_capybara.width, height=player_capybara.height,
                                            texture=player_capybara)

        # 2nd rope
        arcade.draw_line(start_x=sling_x, start_y=sling_y, end_x=sling_nest_bigger[0], end_y=sling_nest_bigger[1],
                         color=arcade.color.BLACK, line_width=5)

    else:
        mouse_distance += 10
        sling_nest_regular = (unit_x * mouse_distance + sling_x, unit_y * mouse_distance + sling_y)

        arcade.draw_line(start_x=sling2_x, start_y=sling2_y, end_x=sling_nest_regular[0], end_y=sling_nest_regular[1],
                         color=arcade.color.BLACK, line_width=5)

        arcade.draw_lrwh_rectangle_textured(bottom_left_x=x_capybara, bottom_left_y=y_capybara - player_capybara.height,
                                            width=player_capybara.width, height=player_capybara.height,
                                            texture=player_capybara)

        arcade.draw_line(start_x=sling_x, start_y=sling_y, end_x=sling_nest_regular[0], end_y=sling_nest_regular[1],
                         color=arcade.color.BLACK, line_width=5)

    # angle of impulse
    dy = y_mouse - sling_y
    dx = x_mouse - sling_x

    if dx == 0:
        dx = 1e-15

    angle = math.atan(float(dy) / dx)


def on_key_press(self, key):  # исходник обработчика событий в видео №12
    """Called whenever a key is pressed. """

    if key == arcade.key.W:
        # toggle wall
        if self.wall:
            space.remove(static_line2)
            self.wall = False
        else:
            space.add(static_line2)
            self.wall = True

    elif key == arcade.key.S:
        space.gravity = (0.0, -10.0)
        level.bool_space = True

    elif key == arcade.key.N:
        space.gravity = (0.0, -700.0)
        level.bool_space = False

    elif key == arcade.key.ESCAPE:
        self.running = False

    # quit button позже надо будет оформить через game view (в доках пример flat text button)
    #     if event.type == pygame.QUIT:
    #         running = False


def on_mouse_press(self, x, y, button):

    # Called when the user presses a mouse button

    if button == arcade.MOUSE_BUTTON_LEFT and 0 < x < SCREEN_WIDTH and 0 < y < SCREEN_HEIGHT:
        self.left_mouse_pressed = True


def on_mouse_release(self, x, y, button):
    """Called when the user releases a mouse. """

    if button == arcade.MOUSE_BUTTON_LEFT and 0 < x < SCREEN_WIDTH and 0 < y < SCREEN_HEIGHT:
        # release capybara from here
        self.left_mouse_pressed = False
        if level.number_of_capybaras > 0:
            level.number_of_capybaras -= 1
            self.t1 = time.time() * 1000
            xo = 154
            yo = 156

            if self.mouse_distance > rope_length:
                self.mouse_distance = rope_length
                if x_mouse < sling_x + 5:
                    capybara = Capybara(distance=mouse_distance, angle=angle, x=xo, y=yo, space=space)
                    capybaras.append(capybara)

                else:
                    capybara = Capybara(distance=-mouse_distance, angle=angle, x=xo, y=yo, space=space)
                    capybaras.append(capybara)

            if level.number_of_capybaras == 0:
                t2 = time.time()


level = Level(pelicans, columns, beams, space)
level.number = 0
level.load_level()

while running:  # main loop

    # input handling - переместился в обработчик кнопок

    x_mouse, y_mouse = pygame.mouse.get_pos()  # придумать аналог для arcade (как вариант - создать спрайт курсора/
    # пальца, и оттуда уже получать его координаты, либо же создать главный класс, наследующийся от window, и там уже
    # делать on_mouse_motion)








