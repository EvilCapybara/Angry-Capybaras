import pymunk as pm
from pymunk.vec2d import Vec2d

import typing

import arcade
import math


def load_texture_rotated_pair(filename):
    return [arcade.load_texture(filename), arcade.load_texture(filename, )]


class Polygon:

    def __init__(self, pos, width, height, space, mass=5.0):
        moment = 1000
        body = pm.Body(mass=mass, moment=moment)
        body.position = Vec2d(pos[0], pos[1])

        shape = pm.Poly.create_box(body=body, size=(width, height))

        shape.color = arcade.color.GREEN
        shape.friction = 0.5
        shape.collision_type = 2

        space.add(body, shape)
        self.body = body
        self.shape = shape

        # wood_images = arcade.load_textures('resources/physics_asset/Spritesheet/spritesheet_wood.png',
        #                                    image_location_list=((710, 710, 70, 220), (710, 640, 70, 70))
        #                                    )
        self.wood_beam_image = arcade.load_texture('resources/physics_asset/Wood elements/elementWood019.png')

    def positive_axis_y(self, hit_box_coords: tuple) -> tuple:
        return Vec2d(int(hit_box_coords[0]), int(-hit_box_coords[1] + 600))

    def draw_poly(self, element):

        poly = self.shape
        hit_box_coords = poly.get_vertices()

        hit_box_coords.append(hit_box_coords[0])

        hit_box_coords = map(self.positive_axis_y, hit_box_coords)

        hit_box_coords = list(hit_box_coords)

        color = arcade.color.RED
        arcade.draw_line_strip(point_list=hit_box_coords, color=color)

        if element == 'beam':
            p = poly.body.position
            p = self.positive_axis_y(p)

            angle_degrees = math.degrees(poly.body.angle) + 180  # ??? maybe 90

            offset = Vec2d(self.wood_beam_image.width, self.wood_beam_image.height) / 2

            np = p = p - offset

            wood_beam_sprite = arcade.Sprite(center_x=np.x, center_y=np.y, angle=angle_degrees)

        if element == 'column':
            p = poly.body.position
            p = self.positive_axis_y(p)

            angle_degrees = math.degrees(poly.body.angle) + 180  # ??? maybe 0

            offset = Vec2d(self.wood_beam_image.width, self.wood_beam_image.height) / 2

            np = p = p - offset

            wood_beam_sprite = arcade.Sprite(center_x=np.x, center_y=np.y, angle=angle_degrees)
