'''
Angry Capybaras Game
'''


import arcade
from arcade.pymunk_physics_engine import PymunkPhysicsEngine
import math
import os.path  # ???
from typing import List, Optional

SPRITE_SCALING_PLAYER = 0.5
MOVEMENT_SPEED = 5
SPRITE_IMAGE_SIZE = 128
SPRITE_SIZE = int(SPRITE_IMAGE_SIZE * SPRITE_SCALING_PLAYER)
# SCREEN_WIDTH = SPRITE_SIZE * 15
# SCREEN_HEIGHT = SPRITE_SIZE * 10

SCREEN_WIDTH, SCREEN_HEIGHT = arcade.get_display_size()[0] - 66, arcade.get_display_size()[1] - 234
SCREEN_TITLE = "Angry Capybaras"

CAPYBARA_SCALING = 1.0
PELICAN_SCALING = 0.7
TILE_SCALING = 1.0

PLAYER_START_X = 250
PLAYER_START_Y = 250

# Physics force used to move the player. Higher number, faster accelerating.
PLAYER_JUMP_FORCE = 100

GRAVITY = (0, -3000)
DAMPING = 0.7
PLAYER_DAMPING = 0.01
PLAYER_MASS = 0.01
PLAYER_FRICTION = 0.6
WALL_FRICTION = 0.6

PLAYER_MAX_VELOCITY = 2000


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

    def on_mouse_press(self, _x, _y, _button, _modifiers):
        """Use a mouse press to advance to the 'game' view."""
        game_view = GameView()
        self.window.show_view(game_view)


class GameView(arcade.View):
    """ Main Window """

    def __init__(self):
        """ Init """
        super().__init__()

        self.background = None

        self.tile_map = None
        self.scene: arcade.Scene = None

        # Track the current state of what key is pressed
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False
        self.jump_pressed = False

        self.physics_engine = None
        self.level = 0
        self.score = None  # или 0
        self.reset_score = True
        self.camera = None

        self.jump_sound = arcade.load_sound(':resources:sounds/jump3.wav')
        self.game_over_sound = arcade.load_sound(':resources:sounds/lose5.wav')
        self.game_over_sound_player = None
        self.pelican_sound = arcade.load_sound('resources/sounds/pelican_sound.mp3')

        self.window.set_mouse_visible(True)

    def setup(self):
        """ Set up everything """
        # Create the sprite lists

        self.background = arcade.load_texture('resources/backgrounds/winter_forest.png')
        self.camera = arcade.Camera(self.window.width, self.window.height)

        self.scene = arcade.Scene()
        self.scene.add_sprite_list('Player')
        self.scene.add_sprite_list('Floor', use_spatial_hash=True)
        self.scene.add_sprite_list('Constructions', use_spatial_hash=True)

        # Set up the player
        self.player_sprite = arcade.Sprite(
            "C:/Users/dasha/PycharmProjects/AngryCapybaras/resources/player_sprites/christmas_capybara.png",
            scale=CAPYBARA_SCALING, flipped_horizontally=True)
        self.player_sprite.center_x = PLAYER_START_X
        self.player_sprite.center_y = PLAYER_START_Y
        self.scene.add_sprite('Player', self.player_sprite)

        # Set up the walls
        for x in range(0, SCREEN_WIDTH + 1, SPRITE_SIZE):
            wall = arcade.Sprite(":resources:images/tiles/grassCenter.png",
                                 scale=SPRITE_SCALING_PLAYER)
            wall.center_x = x
            wall.center_y = 0
            self.scene.add_sprite('Floor', wall)

            wall = arcade.Sprite(":resources:images/tiles/grassCenter.png",
                                 scale=SPRITE_SCALING_PLAYER)
            wall.center_x = x
            wall.center_y = SCREEN_HEIGHT - 200
            self.scene.add_sprite('Floor', wall)

        self.wall_list = arcade.SpriteList()
        # Set up the walls
        for y in range(SPRITE_SIZE, SCREEN_HEIGHT, SPRITE_SIZE):
            wall = arcade.Sprite(":resources:images/tiles/grassCenter.png",
                                 scale=SPRITE_SCALING_PLAYER)
            wall.center_x = 0
            wall.center_y = y
            self.scene.add_sprite('Floor', wall)

            wall = arcade.Sprite(":resources:images/tiles/grassCenter.png",
                                 scale=SPRITE_SCALING_PLAYER)
            wall.center_x = SCREEN_WIDTH
            wall.center_y = y
            self.scene.add_sprite('Floor', wall)

        # Create the physics engine
        self.physics_engine = PymunkPhysicsEngine(damping=DAMPING,
                                                  gravity=GRAVITY)

        def rock_hit_handler(sprite_a, sprite_b, arbiter, space, data):
            """ Called for bullet/rock collision """
            bullet_shape = arbiter.shapes[0]
            bullet_sprite = self.physics_engine.get_sprite_for_shape(bullet_shape)
            bullet_sprite.remove_from_sprite_lists()
            print("Rock")

        def wall_hit_handler(sprite_a, sprite_b, arbiter, space, data):
            """ Called for bullet/rock collision """
            bullet_shape = arbiter.shapes[0]
            bullet_sprite = self.physics_engine.get_sprite_for_shape(bullet_shape)
            bullet_sprite.remove_from_sprite_lists()
            print("Wall")

        self.physics_engine.add_collision_handler("bullet", "rock", post_handler=rock_hit_handler)
        self.physics_engine.add_collision_handler("bullet", "wall", post_handler=wall_hit_handler)

        # Add the player.
        # For the player, we set the damping to a lower value, which increases
        # the damping rate. This prevents the character from traveling too far
        # after the player lets off the movement keys.
        # Setting the moment to PymunkPhysicsEngine.MOMENT_INF prevents it from
        # rotating.
        # Friction normally goes between 0 (no friction) and 1.0 (high friction)
        # Friction is between two objects in contact. It is important to remember
        # in top-down games that friction moving along the 'floor' is controlled
        # by damping.
        self.physics_engine.add_sprite(self.player_sprite,
                                       friction=PLAYER_FRICTION,
                                       mass=PLAYER_MASS,
                                       moment_of_inertia=PymunkPhysicsEngine.MOMENT_INF,
                                       damping=PLAYER_DAMPING,
                                       collision_type="player",
                                       max_velocity=PLAYER_MAX_VELOCITY)

        # Create the walls.
        # By setting the body type to PymunkPhysicsEngine.STATIC the walls can't
        # move.
        # Movable objects that respond to forces are PymunkPhysicsEngine.DYNAMIC
        # PymunkPhysicsEngine.KINEMATIC objects will move, but are assumed to be
        # repositioned by code and don't respond to physics forces.
        # Dynamic is default.
        self.physics_engine.add_sprite_list(self.scene.get_sprite_list('Floor'),
                                            friction=WALL_FRICTION,
                                            collision_type="wall",
                                            body_type=PymunkPhysicsEngine.STATIC)

    def on_show_view(self):
        self.setup()

    def on_key_press(self, key, modifiers):
        """Called whenever a key is pressed. """

        if key == arcade.key.UP:
            self.up_pressed = True
        elif key == arcade.key.DOWN:
            self.down_pressed = True
        elif key == arcade.key.LEFT:
            self.left_pressed = True
        elif key == arcade.key.RIGHT:
            self.right_pressed = True
        elif key == arcade.key.J:
            force = (PLAYER_JUMP_FORCE, PLAYER_JUMP_FORCE)
            self.physics_engine.apply_impulse(self.player_sprite, force)
            # self.jump_pressed = True

    def on_key_release(self, key, modifiers):
        """Called when the user releases a key. """

        if key == arcade.key.UP:
            self.up_pressed = False
        elif key == arcade.key.DOWN:
            self.down_pressed = False
        elif key == arcade.key.LEFT:
            self.left_pressed = False
        elif key == arcade.key.RIGHT:
            self.right_pressed = False

    def center_camera_to_player(self):
        screen_center_x = self.player_sprite.center_x - (self.camera.viewport_width / 2)
        screen_center_y = self.player_sprite.center_y - (self.camera.viewport_height / 2)

        if screen_center_x < 0:
            screen_center_x = 0
        if screen_center_y < 0:
            screen_center_y = 0
        player_centered = screen_center_x, screen_center_y

        self.camera.move_to(player_centered, 0.2)

    def on_update(self, delta_time):
        """ Movement and game logic """

        # Calculate speed based on the keys pressed
        self.player_sprite.change_x = 0
        self.player_sprite.change_y = 0

        if self.up_pressed and not self.down_pressed:
            force = (0, PLAYER_JUMP_FORCE)
            self.physics_engine.apply_force(self.player_sprite, force)
        elif self.down_pressed and not self.up_pressed:
            force = (0, -PLAYER_JUMP_FORCE)
            self.physics_engine.apply_force(self.player_sprite, force)
        if self.left_pressed and not self.right_pressed:
            self.player_sprite.change_x = -MOVEMENT_SPEED
            force = (-PLAYER_JUMP_FORCE, 0)
            self.physics_engine.apply_force(self.player_sprite, force)
        elif self.right_pressed and not self.left_pressed:
            force = (PLAYER_JUMP_FORCE, 0)
            self.physics_engine.apply_force(self.player_sprite, force)

        # --- Move items in the physics engine
        for _ in range(9):
            self.physics_engine.step(delta_time / 10, False)

        self.physics_engine.step(delta_time / 10, True)

    def on_draw(self):
        """ Draw everything """
        self.clear()

        self.camera.use()
        arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, self.background)

        self.scene.draw()


def main():
    """ Main function """
    # window = GameView(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    # window.setup()
    # arcade.run()

    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    menu_view = MainMenu()
    window.show_view(menu_view)
    arcade.run()


if __name__ == "__main__":
    main()
