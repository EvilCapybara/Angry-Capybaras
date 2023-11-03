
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
from uroven import Level
from character import Capybara, Pelican
from polygon import Polygon
from pymunk.vec2d import Vec2d
from typing import List, Optional

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 675
SCREEN_TITLE = 'Angry Capybaras Game'

PlAYER_SCALING = 1.3
ENEMY_SCALING = 0.5
SLING_SCALING = 0.75
CURSOR_SCALING = 0.2

sling_x, sling_y = 300, 200

arcade.open_window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
arcade.start_render()

pm.pygame_util.positive_y_is_up = True


background = arcade.load_texture('resources/backgrounds/winter_forest.png')

sling = arcade.load_texture('resources/sling.png')

# stars = arcade.load_texture(pass) # star1, star2, star3
# happy_pelican = arcade.load_texture(pass)
# pause_button, replay_button, next_button = arcade.load_texture(pass) # buttons


running = True

space = pm.Space()
space.gravity = 0.0, -700.0

capybaras: List[Capybara] = []
pelicans: List[Pelican] = []

balls = []
polys = []
beams: List[Polygon] = []
columns: List[Polygon] = []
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
time_since_release = 0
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

counter_of_trajectory_points = 0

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

#space.add(static_line1)   # space.add(static_lines)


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
                                            width=image_player_capybara.width, height=image_player_capybara.height,
                                            texture=image_player_capybara)

        # 2nd rope
        arcade.draw_line(start_x=sling_x, start_y=sling_y, end_x=sling_nest_bigger[0], end_y=sling_nest_bigger[1],
                         color=arcade.color.BLACK, line_width=5)

    else:
        mouse_distance += 10
        sling_nest_regular = (unit_x * mouse_distance + sling_x, unit_y * mouse_distance + sling_y)

        arcade.draw_line(start_x=sling2_x, start_y=sling2_y, end_x=sling_nest_regular[0], end_y=sling_nest_regular[1],
                         color=arcade.color.BLACK, line_width=5)

        arcade.draw_lrwh_rectangle_textured(bottom_left_x=x_capybara,
                                            bottom_left_y=y_capybara - image_player_capybara.height,
                                            width=image_player_capybara.width,
                                            height=image_player_capybara.height,
                                            texture=image_player_capybara)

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
            self.time_since_release = time.time() * 1000
            xo = 154
            yo = 156

            if self.mouse_distance > rope_length:
                self.mouse_distance = rope_length
                if x_mouse < sling_x + 5:
                    player_capybara = Capybara(distance=mouse_distance, angle=angle, x=xo, y=yo, space=space)
                    capybaras.append(player_capybara)

                else:
                    player_capybara = Capybara(distance=-mouse_distance, angle=angle, x=xo, y=yo, space=space)
                    capybaras.append(player_capybara)

            if level.number_of_capybaras == 0:
                t2 = time.time()


def draw_level_cleared():
    global game_state, score, bonus_score_once
    arcade.draw_text(text='LEVEL CLEARED', start_x=SCREEN_WIDTH / 2, start_y=SCREEN_HEIGHT / 2,
                                  color=arcade.color.DARK_BLUE, font_name='arial', font_size=10)

    if level.number_of_capybaras >= 0 and len(pelicans) == 0:
        if bonus_score_once:
            score += level.number_of_capybaras * 10000

        bonus_score_once = False
        game_state = 4


def post_solve_capybara_pelican(arbiter: pm.Arbiter, space: pm.Space, _):
    # collision between capybara and pelican
    global score
    a, b = arbiter.shapes
    capybara_body = a.body
    pelican_body = b.body
    p = capybara_body.position
    p1 = pelican_body.position

    r = 30

    arcade.draw_circle_outline(center_x=p[0], center_y=p[1], radius=r, color=arcade.color.BLACK, border_width=4)
    arcade.draw_circle_outline(center_x=p1[0], center_y=p1[1], radius=r, color=arcade.color.RED, border_width=4)

    pelicans_to_remove = []

    for pelican in pelicans:
        if pelican_body == pelican_body:
            pelican.life -= 20

            pelicans_to_remove.append(pelican)
            score += 10000

    for pelican in pelicans_to_remove:
        space.remove(pelican.shape, pelican.body)
        pelicans.remove(pelican)


def post_solve_pelican_wood(arbiter: pm.Arbiter, space: pm.Space, _):
    global score
    pelicans_to_remove = []
    if arbiter.total_impulse.length > 700:
        pelican_shape, wood_shape = arbiter.shapes
        for pelican in pelicans:
            if pelican_shape == pelican_shape:
                pelican.life -= 20
                score += 10000

                if pelican.life <= 0:
                    pelicans_to_remove.append(pelican)


    for pelican in pelicans_to_remove:
        space.remove(pelican.shape, pelican.body)
        pelicans.remove(pelican)


space.add_collision_handler(0, 1).post_solve = post_solve_capybara_pelican
space.add_collision_handler(1, 2).post_solve = post_solve_pelican_wood


level = Level(pelicans, columns, beams, space)
level.number = 0
level.load_level()

while running:  # main loop

    # input handling - переместился в обработчик кнопок

    cursor = arcade.Sprite('resources/cursor_paw.png', CURSOR_SCALING)
    x_mouse, y_mouse = cursor.position  # придумать аналог для arcade (как вариант - создать спрайт курсора/
    # пальца, и оттуда уже получать его координаты, либо же создать главный класс, наследующийся от window, и там уже
    # делать on_mouse_motion)

    # draw background
    arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, background)
    # draw first part of sling
    arcade.draw_texture_rectangle(sling_x, sling_y, sling.size[0] * SLING_SCALING, sling.size[1] * SLING_SCALING, sling)
    # draw capybara in wait line
    for point in capybara_path:
        arcade.draw_point(point[0], point[1], arcade.color.WHITE, 1)

    # draw trail left behind the capybara
    if level.number_of_capybaras > 0:
        for i in range(level.number_of_capybaras - 1):
            x = 100 - 35 * i
            player_capybara = arcade.Sprite('resources/player_sprites/christmas_capybara.png', PlAYER_SCALING,
                                            center_x=x, center_y=508, flipped_horizontally=True)

    # draw sling behaviour
    if left_mouse_pressed and level.number_of_capybaras > 0:
        sling_action()
    else:
        if (time.time() * 1000 - time_since_release) > 300 and level.number_of_capybaras > 0:
            player_capybara = arcade.Sprite('resources/player_sprites/christmas_capybara.png', PlAYER_SCALING,
                                            center_x=130, center_y=426, flipped_horizontally=True)
        else:
            arcade.draw_line(sling_x, sling_y - 8, sling2_x, sling2_y - 7, arcade.color.BLACK, 5)

    capybara_to_remove = []
    pelicans_to_remove = []

    counter_of_trajectory_points += 1
    restart_counter_of_trajectory_points = False

    # draw capybaras
    for capybara in capybaras:
        if capybara.body.position[1] < 0:
            capybara_to_remove.append(capybara)

        x_capybara, y_capybara = capybara.body.position

        x_capybara -= 22
        y_capybara -= 20

        player_capybara = arcade.Sprite('resources/player_sprites/christmas_capybara.png', PlAYER_SCALING,
                                        center_x=x_capybara, center_y=y_capybara, flipped_horizontally=True)

        arcade.draw_circle_outline(capybara.body.position[0], capybara.body.position[1], capybara.radius,
                                   arcade.color.BLUE, 2)

        if counter_of_trajectory_points >= 3 and (time.time() - time_since_release) < 5:
            capybara_path.append(capybara.body.position)
            restart_counter_of_trajectory_points = True

    if restart_counter_of_trajectory_points:   # у автора не входит в цикл for, но звучит странно
        counter_of_trajectory_points = 0
        restart_counter_of_trajectory_points = False

    # remove capybaras and pelicans
    for capybara in capybara_to_remove:
        space.remove(capybara.shape, capybara.body)
        capybaras.remove(capybara)

    for pelican in pelicans_to_remove:
        space.remove(pelican.shape, pelican.body)
        pelicans.remove(pelican)

    # draw static line
    for line in static_lines:
        body = line.body
        pv1 = body.position + line.a.rotated(angle_radians=body.angle)  # p1
        pv2 = body.position + line.b.rotated(angle_radians=body.angle)  # p2

        arcade.draw_lines(point_list=[pv1, pv2], color=arcade.color.GRAY)

    # draw pelicans
    i = 0
    for pelican in pelicans:
        body = pelican.get_body()
        #pelican = pelican.shape
        if body.position[1] < 0:
            pelicans_to_remove.append(pelican)

        x_pelican, y_pelican = pelican.body.position
        angle_degree = math.degrees(body.angle)

        enemy_pelican = arcade.Sprite('resources/enemy_sprites/pelican_sitting.png', ENEMY_SCALING,
                                      center_x=x_pelican, center_y=y_pelican, angle=angle_degree)
        arcade.draw_circle_outline(pelican.body.position[0], pelican.body.position[1], pelican.radius,
                                   arcade.color.BLUE, 2)

    # draw columns and beams
    for column in columns:
        column.draw_poly(element='column')

    for beam in beams:
        beam.draw_poly(element='beam')

    # update physics
    dt = 0.01  # make two updates per frame - better stability
    for x in range(2):
        space.step(dt=dt)

    # draw second part of sling
    clock = pygame.time.Clock()
    clock.tick(50)

    # draw score
    score_on_display = arcade.draw_text(text=f'SCORE: {score}', start_x=SCREEN_WIDTH - 100, start_y=SCREEN_HEIGHT - 100,
                                  color=arcade.color.RED, font_name='arial', font_size=5)



    arcade.finish_render()
    arcade.run()


