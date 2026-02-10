import arcade
from PIL import Image

def create_color_texture(width, height, color):
    # Создание изображения с заданным цветом
    img = Image.new(mode="RGB", size=(width, height), color=color)

    # Конвертация PIL изображения в данные, подходящие для текстуры
    texture = arcade.Texture(name="CustomColorTexture", image=img)

    return texture

class Settings():
    def __new__(cls):
        if not hasattr(cls, 'instance'):
            cls.instance = super(Settings, cls).__new__(cls)
        return cls.instance

    def __init__(self):
        if not hasattr(self, 'background_exists'):
            self.background_exists = True
            self.info = None
            self.sound_on = True
            self.music = True
            self.volume = None






