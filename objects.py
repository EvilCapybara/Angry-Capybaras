import arcade
import pymunk as pm
# from final_angry_capybaras import ENEMY_SCALING
ENEMY_SCALING = 0.8


def load_texture_pair(filename):
    return [arcade.load_texture(filename), arcade.load_texture(filename, flipped_horizontally=True)]


class FragileObject(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.type =
        self.health = 10000
        self.full_destruction = False

    def do_damage(self, damage):
        self.health -= damage
        return self.health

    def manage_damage_textures(self, initial_health, damage):
        current_health = self.do_damage(damage=damage)
        if current_health < (0.9 * initial_health):
            self.break_object()
            self.full_destruction = True

            if current_health < (0.3 * initial_health):
                self.break_object()
                self.full_destruction = True
            elif current_health < (0.6 * initial_health):
                self.texture = self.box_big_damage_texture
            elif current_health < (0.9 * initial_health):
                self.texture = self.box_small_damage_texture

    def break_object(self):
        self.kill()


class Capybara(arcade.Sprite):
    def __init__(self, pymunk_shape):
        super().__init__(center_x=pymunk_shape.body.position.x, center_y=pymunk_shape.body.position.y)
        self.width = 95
        self.height = 80
        self.pymunk_shape = pymunk_shape
        self.in_sling = False
        self.in_air = False
        self.health = 10
        self.damage = 0

        main_path = 'resources/player_sprites/'
        self.player_normal_texture = arcade.load_texture(f'{main_path}christmas_capybara.png')
        self.player_dead_texture = arcade.load_texture(f'{main_path}christmas_capybara_isDead.png')
        self.texture = self.player_normal_texture

    def update_animation(self, delta_time: float = 1 / 60):
        self.damage = 0.5 * self.pymunk_shape.body.kinetic_energy
        self.texture = self.player_normal_texture
        if self.health == 0:
            self.texture = self.player_dead_texture


class Enemy(FragileObject):
    def __init__(self, pymunk_shape):
        super().__init__()
        self.center_x = pymunk_shape.body.position.x
        self.center_y = pymunk_shape.body.position.y
        self.scale = ENEMY_SCALING
        self.pymunk_shape = pymunk_shape

        main_path = 'resources/enemy_sprites/'
        self.enemy_normal_texture_pair = load_texture_pair(f'{main_path}pelican_sitting.png')
        self.enemy_normal_texture_left, self.enemy_normal_texture_right = self.enemy_normal_texture_pair
        self.texture = self.enemy_normal_texture_left

        self.cur_texture = -1
        self.should_update_walk = 0

    def update_animation(self, delta_time: float = 1 / 60):
        if self.should_update_walk == 0:
            self.cur_texture += 1
            if self.cur_texture > 1:
                self.cur_texture = 0
            self.texture = self.enemy_normal_texture_pair[self.cur_texture]
            self.should_update_walk = 100
        self.should_update_walk -= 1



class Floor(arcade.Sprite):
    def __init__(self, filename, pymunk_shape):
        super().__init__(filename, center_x=pymunk_shape.body.position.x, center_y=pymunk_shape.body.position.y)
        self.width = 140
        self.height = 70
        self.pymunk_shape = pymunk_shape
        self.damage = 10


class Box(FragileObject):
    def __init__(self, pymunk_shape):
        super().__init__()
        self.width = 70
        self.height = 70
        self.pymunk_shape = pymunk_shape
        center_x = pymunk_shape.body.position.x
        center_y = pymunk_shape.body.position.y

        main_path = 'resources/level_sprites/'
        self.box_normal_texture = arcade.load_texture(f'{main_path}elementWood010.png')
        self.box_small_damage_texture = arcade.load_texture(f'{main_path}elementWood013.png')
        self.box_big_damage_texture = arcade.load_texture(f'{main_path}elementWood045.png')
        self.texture = self.box_normal_texture

    # def update_animation(self, delta_time: float = 1 / 60):
    #     self.texture = self.box_normal_texture


class Sling(arcade.Sprite):
    def __init__(self, center_x, center_y):
        super().__init__()
        self.center_x = center_x
        self.center_y = center_y
        self.sling_nest = center_x + 55, center_y + 75

        self.x = 0
        self.y = 0

        self.dragged = False

        main_path = 'resources/level_sprites/'
        self.sling_idle_texture = arcade.load_texture(f'{main_path}sling_idle.png')
        self.launch_texture = arcade.load_texture(f'{main_path}sling_without_rope.png')

    def set_drag(self, x, y):
        self.x = x
        self.y = y
        self.dragged = True

    def cancel_drag(self):
        self.dragged = False

    def update_animation(self, delta_time: float = 1 / 60):
        self.texture = self.sling_idle_texture
        if self.dragged:
            self.texture = self.launch_texture

    def draw_sling(self):
        if self.dragged:
            point_list = ((self.center_x, self.center_y + 60),
                          (self.x, self.y),
                          (self.center_x + 40, self.center_y + 60))
            arcade.draw_line_strip(point_list, color=(70, 40, 25), line_width=4)

