'''
Angry Capybaras Game
'''


import arcade
import pymunk as pm
from pymunk.vec2d import Vec2d
from pyglet.math import Vec2
from arcade.pymunk_physics_engine import PymunkPhysicsEngine
import math
import os.path  # ???

import objects
from objects import Capybara, Enemy, Floor, Box, Sling


PLAYER_IMAGE_SIZE = 128
PLAYER_SCALING = 1.0
PLAYER_SPRITE_SIZE = int(PLAYER_IMAGE_SIZE * PLAYER_SCALING)
# SCREEN_WIDTH = SPRITE_SIZE * 15
# SCREEN_HEIGHT = SPRITE_SIZE * 10

SCREEN_WIDTH, SCREEN_HEIGHT = arcade.get_display_size()[0] - 66, arcade.get_display_size()[1] - 234
SCREEN_TITLE = "Angry Capybaras"

ENEMY_SCALING = 0.7
FLOOR_SCALING = 1.0
TILE_SCALING = 1

PLAYER_START_X = 250
PLAYER_START_Y = 250
PLAYER_COLLISION_TYPE = 1
ENEMY_COLLISION_TYPE = 2
BOX_COLLISION_TYPE = 3
FLOOR_COLLISION_TYPE = 4

# Physics force used to move the player. Higher number, faster accelerating.
PLAYER_JUMP_FORCE = 100
MOVEMENT_SPEED = 5

GRAVITY = (0, -0.25)
OPP_GRAVITY = (0, 0.25)
DAMPING = 0.7
WALL_FRICTION = 0.6
BOX_FRICTION = 0.6
BOX_MASS = 20

PLAYER_NUMBER = 3
PLAYER_DAMPING = 0.01
PLAYER_MASS = 25
PLAYER_FRICTION = 0.9
PLAYER_ELASTICITY = 0.4
PLAYER_GRAVITY = 0, -900
PLAYER_MAX_VELOCITY = 2000

ENEMY_DAMPING = 0.01
ENEMY_MASS = 0.1
ENEMY_FRICTION = 0.9
ENEMY_MAX_VELOCITY = 500

MAX_ROPE_LENGTH = 250


class MainMenu(arcade.View):
    """Class that manages the 'menu' view."""

    def __init__(self):
        super().__init__()

        file_path = os.path.dirname(os.path.abspath(__file__))  # мб это в класс MainMenu
        os.chdir(file_path)

        self.menu_background = arcade.load_texture('resources/backgrounds/capybara_with_knife_background.png')

    def on_draw(self):
        """Draw the menu"""
        self.clear()
        arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, self.menu_background)
        arcade.draw_text(
            'Добро пожаловать в балдежный мир карбюраторов!',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 100,
            arcade.color.WHITE,
            font_size=30,
            anchor_x="center"
        )

        arcade.draw_text(
            'Покажи противным пеликанам, кто тут главная карбонара!',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2,
            arcade.color.WHITE,
            font_size=30,
            anchor_x="center"
        )

        arcade.draw_text(
            'кликни, чтобы начать',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 300,
            arcade.color.WHITE,
            font_size=15,
            anchor_x="center"
        )

    def on_mouse_press(self, x, y, button, modifiers):
        """Use a mouse press to advance to the 'game' view."""
        if button == arcade.MOUSE_BUTTON_MIDDLE:
            game_view = GameView()
            self.window.show_view(game_view)


class GameView(arcade.View):
    """ Main Window """

    def __init__(self):
        """ Init """
        super().__init__()

        self.in_drag = False
        self.right_place = False

        self.background: arcade.Texture | None = None

        self.scene: arcade.Scene | None = None
        self.rope_shape_list: arcade.ShapeElementList | None = None
        self.rope_shape: arcade.Shape | None = None

        # Track the current state of what key is pressed
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False
        self.jump_pressed = False
        self.player_was_launched = False

        self.physics_engine: arcade.PymunkPhysicsEngine | None = None
        self.level = 0
        self.player_counter = 0
        self.score = None  # или 0 или вообще убрать, если в сетапе такое же значение (0)
        self.reset_score = True
        self.camera: arcade.Camera | None = None

        self.jump_sound = arcade.load_sound(':resources:sounds/jump3.wav')
        self.game_over_sound = arcade.load_sound(':resources:sounds/lose5.wav')
        self.game_over_sound_player = None
        self.pelican_sound = arcade.load_sound('resources/sounds/pelican_sound.mp3')
        # self.explosion: arcade.AnimatedTimeBasedSprite | None = None
        # self.explosion_last_frame: int = 0

        self.window.set_mouse_visible(True)

        self.space = pm.Space()
        self.space.gravity = GRAVITY
        # self.force = (0, 0)

    def setup(self):
        """ Set up everything """
        # Create the sprite lists

        self.background = arcade.load_texture('resources/backgrounds/winter_forest.png')
        self.camera = arcade.Camera(viewport_width=self.window.width, viewport_height=self.window.height)
        self.score = 0

        self.rope_shape_list = arcade.ShapeElementList()
        self.scene = arcade.Scene()
        self.scene.add_sprite_list('Sling')
        self.scene.add_sprite_list_after('Player', 'Sling')
        self.scene.add_sprite_list('Enemy', use_spatial_hash=False)
        self.scene.add_sprite_list('Floor', use_spatial_hash=False)
        self.scene.add_sprite_list('Box', use_spatial_hash=False)
        self.scene.add_sprite_list('Explosions', use_spatial_hash=False)

        # Set up the floor
        texture = arcade.load_texture("resources/physics_assets/PNG/Metal elements/elementMetal012.png")
        floor_image_size = texture.size
        floor_level = floor_image_size[1]
        for x in range(0, SCREEN_WIDTH + 1, floor_image_size[0]):
            body_floor = pm.Body(body_type=pm.Body.STATIC)
            body_floor.position = x, floor_image_size[1] // 2
            shape_floor = pm.Poly.create_box(body=body_floor, size=(140, 70))
            shape_floor.friction = WALL_FRICTION
            shape_floor.collision_type = FLOOR_COLLISION_TYPE
            self.space.add(body_floor, shape_floor)
            floor = Floor("resources/physics_assets/PNG/Metal elements/elementMetal012.png", shape_floor)
            shape_floor.data = floor
            self.scene.add_sprite('Floor', floor)

        # Set up the sling
        texture = arcade.load_texture("resources/level_sprites/sling_idle.png")
        center_x = SCREEN_WIDTH // 8
        center_y = floor_level + texture.height // 2
        sling_x, sling_y = int(center_x), int(center_y)
        self.sling = Sling(center_x=sling_x, center_y=sling_y)
        self.scene.add_sprite('Sling', self.sling)

        # Set up the player
        texture = arcade.load_texture('resources/player_sprites/christmas_capybara.png')
        player_image_size = texture.size
        self.player_moment = pm.moment_for_box(mass=PLAYER_MASS, size=player_image_size)
        self.player_dictionary = dict()
        for i in range(1, PLAYER_NUMBER + 1):
            self.body = pm.Body(mass=PLAYER_MASS, moment=self.player_moment)
            self.body.position = 70 * i + texture.width // 2, floor_level + texture.height // 2
            self.shape = pm.Poly.create_box(body=self.body, size=player_image_size)
            self.shape.friction = PLAYER_FRICTION
            self.shape.elasticity = PLAYER_ELASTICITY
            self.shape.collision_type = PLAYER_COLLISION_TYPE
            self.player_sprite = Capybara(self.shape)
            self.player_dictionary[i] = self.shape
            # self.player_sprite.in_sling = False
            self.shape.data = self.player_sprite
            self.scene.add_sprite('Player', self.player_sprite)

        self.cur_capybara_shape = self.player_dictionary[PLAYER_NUMBER]
        self.cur_capybara_shape.body.position = self.sling.sling_nest
        self.cur_player_sprite: Capybara = self.cur_capybara_shape.data
        self.cur_player_sprite.in_sling = True

        # Set up the box constructions
        texture = arcade.load_texture("resources/level_sprites/box/wood_idle.png")
        box_image_size = texture.size
        box_size = (int(box_image_size[0] * TILE_SCALING), int(box_image_size[1] * TILE_SCALING))
        moment = pm.moment_for_box(mass=BOX_MASS, size=box_size)
        # for y in range(floor_level + box_size[1] // 2, floor_level + 200, box_size[1]):
        body_box = pm.Body(mass=BOX_MASS, moment=moment)
        # body_box.position = SCREEN_WIDTH // 2, y
        body_box.position = SCREEN_WIDTH // 2, floor_level + box_size[1] // 2
        shape_box = pm.Poly.create_box(body=body_box, size=(70, 70))
        shape_box.friction = BOX_FRICTION
        shape_box.elasticity = 0.9
        shape_box.collision_type = BOX_COLLISION_TYPE
        self.space.add(body_box, shape_box)
        box = Box('wood', shape_box, self.scene.get_sprite_list('Explosions'))
        shape_box.data = box
        self.scene.add_sprite('Box', box)

        # Set up the enemy
        texture = arcade.load_texture("resources/enemy_sprites/pelican_sitting.png")
        enemy_size = (int(texture.size[0] * ENEMY_SCALING), int(texture.size[1] * ENEMY_SCALING))
        moment = pm.moment_for_box(mass=ENEMY_MASS, size=enemy_size)
        body_enemy = pm.Body(mass=ENEMY_MASS, moment=moment)
        body_enemy.position = SCREEN_WIDTH // 4 + 150, floor_level + enemy_size[1] // 2
        shape_enemy = pm.Poly.create_box(body=body_enemy, size=enemy_size)
        shape_enemy.friction = ENEMY_FRICTION
        shape_enemy.elasticity = 0.4
        shape_enemy.collision_type = ENEMY_COLLISION_TYPE
        self.space.add(body_enemy, shape_enemy)
        self.enemy = Enemy(shape_enemy, self.scene.get_sprite_list('Explosions'))
        shape_enemy.data = self.enemy
        self.scene.add_sprite('Enemy', self.enemy)

        def player_box_collision_handler(arbiter: pm.Arbiter, space: pm.Space, data):
            """ Called for player/box collision """
            player_shape, box_shape = arbiter.shapes
            player: Capybara = player_shape.data
            player.health = 0
            box: Box = box_shape.data
            initial_box_health = box.health
            box.manage_damage_textures(initial_health=initial_box_health, damage=player.damage)
            if box.full_destruction:
                # view: GameView = data["self"]
                # view.explosion = arcade.load_animated_gif('resources/level_sprites/explosion.gif')
                # view.explosion.set_position(box.center_x, box.center_y)
                self.space.remove(box_shape, box_shape.body)

        def player_enemy_collision_handler(arbiter: pm.Arbiter, space: pm.Space, data):
            """ Called for player/enemy collision """
            player_shape, enemy_shape = arbiter.shapes
            player: Capybara = player_shape.data
            player.health = 0
            enemy: Enemy = enemy_shape.data
            initial_enemy_health = enemy.health
            enemy.manage_damage_textures(initial_health=initial_enemy_health, damage=player.damage)
            if enemy.full_destruction:
                # view: GameView = data["self"]
                # view.explosion = arcade.load_animated_gif('resources/level_sprites/explosion.gif')
                # view.explosion.set_position(enemy.center_x, enemy.center_y)
                self.space.remove(enemy_shape, enemy_shape.body)


        def box_floor_collision_handler(arbiter: pm.Arbiter, space: pm.Space, data):
            """ Called for box/floor collision """
            box_shape, floor_shape = arbiter.shapes
            box: Box = box_shape.data
            floor: Floor = floor_shape.data
            body: pm.Body = box.pymunk_shape.body
            if box.pymunk_shape.body.kinetic_energy < 10.0:
                return
            # box.impact()
            # box.was_hit = True


        player_box_collision = self.space.add_collision_handler(PLAYER_COLLISION_TYPE, BOX_COLLISION_TYPE)
        player_box_collision.post_solve = player_box_collision_handler
        player_box_collision.data["self"] = self

        player_enemy_collision = self.space.add_collision_handler(PLAYER_COLLISION_TYPE, ENEMY_COLLISION_TYPE)
        player_enemy_collision.post_solve = player_enemy_collision_handler
        player_enemy_collision.data["self"] = self

        box_floor_collision = self.space.add_collision_handler(BOX_COLLISION_TYPE, FLOOR_COLLISION_TYPE)
        box_floor_collision.post_solve = box_floor_collision_handler
        box_floor_collision.data["self"] = self


    def on_show_view(self):
        self.setup()

    def on_mouse_drag(self, x: int, y: int, dx, dy, buttons: int, modifiers: int):
        if buttons == arcade.MOUSE_BUTTON_LEFT:
            if self.cur_capybara_shape.body not in self.space.bodies:
                self.space.gravity = GRAVITY
                self.space.add(self.cur_capybara_shape.body, self.cur_capybara_shape)
            if self.cur_capybara_shape.point_query(p=(x, y)).distance < 0:
                self.right_place = True
                self.sling.set_drag(x, y)
                if self.cur_player_sprite.in_sling:
                    # print(f'Позиция спрайта {self.player_sprite.position}')
                    # print(f'Позиция шейпа {self.cur_capybara_shape.body.position}')
                    mouse_pos = Vec2d(x, y)
                    # our_pos = pm.Vec2d(self.cur_capybara_shape.body.position.x,
                    #                    self.cur_capybara_shape.body.position.y)
                    our_pos = Vec2d(self.sling.sling_nest[0], self.sling.sling_nest[1])
                    # initial direct is non-normalized vector
                    initial_direct = (mouse_pos - our_pos)
                    # direct is normalized vector
                    direct, distance = initial_direct.normalized_and_length()
                    if distance > MAX_ROPE_LENGTH:
                        self.cur_capybara_shape.body.position = self.sling.sling_nest
                    # power is non-directed value of capybara's inertia
                    else:
                        power = self.player_moment * distance // 14000
                        self.impulse = (-direct.x * power, -direct.y * power)
                        self.in_drag = True
                        self.sling.dragged = True
                        self.cur_capybara_shape.body.position = x, y
            else:
                self.sling.cancel_drag()
                self.right_place = False
            self.space.remove(self.cur_capybara_shape.body, self.cur_capybara_shape)

    def on_mouse_release(self, x: int, y: int, button: int, modifiers: int):
        if button == arcade.MOUSE_BUTTON_LEFT and self.right_place:
            self.sling.cancel_drag()
            if self.in_drag:
                self.space.gravity = GRAVITY
                self.space.add(self.cur_capybara_shape.body, self.cur_capybara_shape)
                self.cur_capybara_shape.body.activate()
                opposing_gravity = OPP_GRAVITY
                self.cur_capybara_shape.body.apply_force_at_local_point(OPP_GRAVITY)
            self.in_drag = False
            self.cur_player_sprite.in_sling = False
            self.cur_player_sprite.in_air = True
            self.sling.dragged = False
            self.player_counter += 1
            self.cur_capybara_shape.body.apply_impulse_at_local_point(impulse=self.impulse)

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int):
        if button == arcade.MOUSE_BUTTON_RIGHT:
            game_view = GameView()
            self.window.show_view(game_view)
        if button == arcade.MOUSE_BUTTON_MIDDLE:
            print(x, y)

    def endpoints_to_vector(self, sling_x: int, sling_y: int, x_mouse: int, y_mouse: int) -> Vec2d:
        a = sling_x - x_mouse
        b = sling_y - y_mouse

        return Vec2d(a, b)

    def calculating_impulse(self, vector: Vec2d) -> tuple[float, float]:
        if vector[0] == 0:
            angle = math.atan(vector[1] / (1e-15))
        else:
            angle = math.atan(vector[1] / vector[0])

        return vector.__abs__(), angle

    def center_camera_to_player(self):
        screen_center_x = self.player_sprite.center_x - (self.camera.viewport_width / 2)
        screen_center_y = self.player_sprite.center_y - (self.camera.viewport_height / 2)

        # Don't let camera travel past 0
        if screen_center_x < 0:
            screen_center_x = 0
        if screen_center_y < 0:
            screen_center_y = 0
        player_centered = Vec2(screen_center_x, screen_center_y)

        self.camera.move_to(vector=player_centered, speed=0.2)



    def on_update(self, delta_time):
        """ Movement and game logic """

        for _ in range(9):
            self.space.step(1 / 10)

        self.space.step(1 / 10)

        self.scene.update_animation(delta_time, ['Player', 'Enemy', 'Box', 'Sling'])


        # if self.explosion is not None:
        #     self.explosion.update_animation(delta_time)
        #     if self.explosion.cur_frame_idx < self.explosion_last_frame:
        #         self.explosion = None
        #     self.explosion_last_frame = self.explosion.cur_frame_idx if self.explosion else 0

        for player in self.scene['Player']:
            player: Capybara = player
            player.center_x = player.pymunk_shape.body.position.x
            player.center_y = player.pymunk_shape.body.position.y
            # self.cur_player_sprite.angle = math.degrees(self.cur_capybara_shape.body.angle)

        for box in self.scene['Box']:
            box: Box = box
            box.center_x = box.pymunk_shape.body.position.x
            box.center_y = box.pymunk_shape.body.position.y

        # next player
        if self.cur_player_sprite.in_air:
            threshold_velocity = 1.0
            if self.cur_capybara_shape.body.velocity.get_length_sqrd() < threshold_velocity:
                if self.player_counter < PLAYER_NUMBER:
                    self.cur_capybara_shape = self.player_dictionary[PLAYER_NUMBER - self.player_counter]
                    self.cur_capybara_shape.body.position = self.sling.sling_nest
                    self.cur_player_sprite: Capybara = self.cur_capybara_shape.data
                    self.cur_player_sprite.in_sling = True
                else:
                    game_view = GameView()
                    self.window.show_view(game_view)

        self.center_camera_to_player()

    def on_draw(self):
        """ Draw everything """
        self.clear()

        self.camera.use()
        arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, self.background)

        self.scene.draw()
        self.scene['Player'].draw()
        # if self.explosion is not None:
        #     self.explosion.draw()
        self.rope_shape_list.draw()

        self.sling.draw_sling()


def main():
    """ Main function """
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    menu_view = MainMenu()
    window.show_view(menu_view)
    arcade.run()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        raise
