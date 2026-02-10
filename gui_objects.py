import arcade

import main
from main import SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE
from level import Level
import settings

from arcade import gui





class StartButton(arcade.gui.UIFlatButton):
    def __init__(self, source_view: arcade.application.Window):
        super().__init__(text="Start Game", width=200)
        self.source_view = source_view

    def on_click(self, event: arcade.gui.UIOnClickEvent):
        game_view = Level(level_number=1)
        self.source_view.show_view(game_view)


class SettingsButton(arcade.gui.UIFlatButton):
    def __init__(self, source_view: arcade.application.Window):
        super().__init__(text="Settings", width=200)
        self.source_view = source_view

    def on_click(self, event: arcade.gui.UIOnClickEvent):
        """ Settings menu opens """
        settings_view = final_angry_capybaras.SettingsMenu(window=self.source_view)
        self.source_view.show_view(settings_view)


class RemoveBackgroundButton(arcade.gui.UIFlatButton):
    def __init__(self):
        super().__init__(text="Remove background", width=200)

    def on_click(self, event: arcade.gui.UIOnClickEvent):
        """ Removes background from all views and levels """
        settings.Settings().background_exists = not settings.Settings().background_exists
        self.purple_background = settings.create_color_texture(SCREEN_WIDTH, SCREEN_HEIGHT, arcade.color.PURPLE_TAUPE)


class BackButton(arcade.gui.UIFlatButton):
    def __init__(self, source_view: arcade.application.Window):
        super().__init__(text='back', width=200)
        self.source_view = source_view

    def on_click(self, event: arcade.gui.UIOnClickEvent):
        ''' Returns back '''
        menu_view = final_angry_capybaras.MainMenu(window=self.source_view)
        self.source_view.show_view(menu_view)



class QuitButton(arcade.gui.UIFlatButton):
    def __init__(self):
        super().__init__(text="Quit", width=200)

    def on_click(self, event: arcade.gui.UIOnClickEvent):
        arcade.exit()
