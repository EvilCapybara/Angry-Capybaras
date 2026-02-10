'''
Angry Capybaras Game
'''


import arcade
from arcade import gui
import pymunk as pm
from pymunk.vec2d import Vec2d
from pyglet.math import Vec2
import math
import os.path

import gui_objects
from objects import Capybara, Enemy, Floor, Box, Sling
from level import Level
import settings
from settings import Settings

PLAYER_IMAGE_SIZE = 128
PLAYER_SCALING = 1.0
PLAYER_SPRITE_SIZE = int(PLAYER_IMAGE_SIZE * PLAYER_SCALING)
# SCREEN_WIDTH = SPRITE_SIZE * 15
# SCREEN_HEIGHT = SPRITE_SIZE * 10

SCREEN_WIDTH, SCREEN_HEIGHT = arcade.get_display_size()[0] - 66, arcade.get_display_size()[1] - 234
# print(arcade.get_display_size())
# print(SCREEN_WIDTH, SCREEN_HEIGHT)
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

# PLAYER_NUMBER = 3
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
# menu_view: arcade.View | None = None



class MainMenu(arcade.View):
    """Class that manages the 'menu' view."""
    def __init__(self, window: arcade.application.Window):
        super().__init__()
        self.window = window

        # Set the path to start with this program
        file_path = os.path.dirname(os.path.abspath(__file__))
        os.chdir(file_path)

        self.background_music = arcade.Sound('resources/music_and_sounds/main_theme_intro.mp3')
        # self.music_player = self.background_music.play(loop=True)
        if settings.Settings().background_exists:
            self.background = arcade.load_texture('resources/backgrounds/capybara_with_knife_background.png')
        else:
            self.background = settings.create_color_texture(SCREEN_WIDTH, SCREEN_HEIGHT, arcade.color.PURPLE_TAUPE)
        self.main_menu_manager = gui.UIManager()
        self.main_menu_manager.enable()

        # Create the buttons
        start_button = gui_objects.StartButton(source_view=self.window)
        self.settings_button = gui_objects.SettingsButton(source_view=self.window)
        quit_button = gui_objects.QuitButton()

        # if

        self.main_menu_button_box = arcade.gui.UIBoxLayout(x=0.5 * (SCREEN_WIDTH - start_button.width),
                                            y=SCREEN_HEIGHT // 2 - 50,
                                            children=(start_button, self.settings_button, quit_button),
                                            space_between=20)

        self.main_menu_manager.add(self.main_menu_button_box)

    def on_draw(self):
        """Draw the menu"""
        self.clear()
        # self.music_player = self.background_music.play(loop=False)

        arcade.draw_lrwh_rectangle_textured(0, 0, self.window.width, self.window.height,
                                            self.background)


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

        self.main_menu_manager.draw()

    # def on_mouse_press(self, x, y, button, modifiers):
    #     """Use a mouse press to advance to the 'game' view."""
    #     if button == arcade.MOUSE_BUTTON_LEFT:




class SettingsMenu(arcade.View):
    """Class to manage the game settings"""
    def __init__(self, window: arcade.application.Window):
        super().__init__()
        self.window = window

        self.settings_manager = gui.UIManager()
        self.settings_manager.enable()


        # Create the buttons
        remove_background_button = gui_objects.RemoveBackgroundButton()
        back_button = gui_objects.BackButton(source_view=self.window)
        self.settings_menu_button_box = arcade.gui.UIBoxLayout(x=0.5 * (SCREEN_WIDTH - remove_background_button.width),
                                                          y=SCREEN_HEIGHT // 2 - 50,
                                                          children=(remove_background_button, back_button),
                                                          space_between=20)

        self.settings_manager.add(self.settings_menu_button_box)

    def on_draw(self):
        """Draw the settings menu overview"""
        self.clear()
        arcade.draw_xywh_rectangle_filled(0, 0, self.window.width, self.window.height,
                                          arcade.color.PURPLE_TAUPE)
        self.settings_manager.draw()

    # def on_mouse_press(self, x, y, button, modifiers):
    #     """Use a mouse press to advance to the 'game' view."""


# class GameView(arcade.View) - дальше по очереди:
#     """ Main Window """

class YouWin(arcade.View):
    """Class to manage the win view"""
    def __init__(self, won_level):
        super().__init__()
        self.won_level = won_level
        if settings.Settings().background_exists:
            self.background = arcade.load_texture('resources/backgrounds/kissing_capybara_background.png')
        else:
            self.background = settings.create_color_texture(SCREEN_WIDTH, SCREEN_HEIGHT, arcade.color.ANTIQUE_BRASS)

    def on_draw(self):
        """Draw the game overview"""
        self.clear()
        arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, self.background)
        arcade.draw_text(
            'Вы выиграли!',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 300,
            arcade.color.BLACK,
            font_size=30,
            anchor_x="center"
        )

        arcade.draw_text(
            'Капибобры показали свою ярость!',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 200,
            arcade.color.BLACK,
            font_size=30,
            anchor_x="center"
        )

        arcade.draw_text(
            'кликни, если хочешь побить рекорд',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 230,
            arcade.color.BLACK,
            font_size=15,
            anchor_x="center"
        )

    def on_mouse_press(self, x, y, button, modifiers):
        """Use a mouse press to advance to the 'game' view."""
        if button == arcade.MOUSE_BUTTON_LEFT:
            game_view = Level(level_number=self.won_level + 1)
            self.window.show_view(game_view)


class GameOver(arcade.View):
    """Class to manage the gameover view"""
    def __init__(self, failed_level):
        super().__init__()
        self.failed_level = failed_level
        if settings.Settings().background_exists:
            self.background = arcade.load_texture('resources/backgrounds/dead_capybara_background.png')
        else:
            self.background = settings.create_color_texture(SCREEN_WIDTH, SCREEN_HEIGHT, arcade.color.OLD_SILVER)

    def on_draw(self):
        """Draw the game overview"""
        self.clear()
        arcade.draw_lrwh_rectangle_textured(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, self.background)
        arcade.draw_text(
            'Вы проиграли!',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 100,
            arcade.color.BLACK,
            font_size=30,
            anchor_x="center"
        )

        arcade.draw_text(
            'Пеликан заклевал капибару....',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2,
            arcade.color.BLACK,
            font_size=30,
            anchor_x="center"
        )

        arcade.draw_text(
            'кликни, чтобы попробовать снова',
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 270,
            arcade.color.BLACK,
            font_size=15,
            anchor_x="center"
        )

    def on_mouse_press(self, x, y, button, modifiers):
        """Use a mouse press to advance to the 'game' view."""
        if button == arcade.MOUSE_BUTTON_LEFT:
            game_view = Level(level_number=self.failed_level)
            self.window.show_view(game_view)

def main():
    """ Main function """
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    menu_view = MainMenu(window=window)
    window.show_view(menu_view)
    settings = Settings()
    arcade.run()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        raise
