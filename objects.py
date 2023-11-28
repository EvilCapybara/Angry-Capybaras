import arcade
import pymunk as pm

# from final_angry_capybaras import ENEMY_SCALING
ENEMY_SCALING = 0.8


def load_texture_pair(filename):
    return [arcade.load_texture(filename), arcade.load_texture(filename, flipped_horizontally=True)]


class FragileObject(arcade.Sprite):
    def __init__(self, name_folder: str, name_file: str, object_type: str,
                 explosion_sprite_list: arcade.SpriteList | None = None):
        super().__init__()
        self.health = 3000
        self.full_destruction = False
        self.explosion: arcade.AnimatedTimeBasedSprite | None = None
        self.explosion_last_frame: int = 0
        self.name_folder = name_folder
        self.name_file = name_file
        self.object_type = object_type
        self.explosion_sprite_list = explosion_sprite_list

        main_path = f'resources/{name_folder}/{name_file}'

        if name_folder == 'enemy_sprites':
            if object_type == 'sitting':
                self.idle_texture_pair = load_texture_pair(f'{main_path}_{object_type}.png')

            # В проекте
            # elif object_type == 'flying':
            #     flying_texture_pair = load_texture_pair(f'{main_path}_{object_type}')
            #     self.flying_texture_left, self.flying_texture_right = flying_texture_pair
            self.dead_texture = arcade.load_texture(f'{main_path}_isDead.png')
            self.cur_texture = -1
            self.should_update_walk = 0

        if name_folder == 'level_sprites':
            if name_file == 'box':  # задаток, если будут еще хрупкие объекты, но не конструкции
                if object_type == 'wood':
                    self.idle_texture = arcade.load_texture(f'{main_path}/{object_type}_idle.png')
                    self.small_damage_texture = arcade.load_texture(f'{main_path}/{object_type}_small_damage.png')
                    self.big_damage_texture = arcade.load_texture(f'{main_path}/{object_type}_big_damage.png')
            self.texture = self.idle_texture

    def do_damage(self, damage: float):
        self.health -= damage
        return self.health

    def manage_damage_textures(self, initial_health: float, damage: float):
        current_health = self.do_damage(damage=damage)

        if self.name_folder == 'enemy_sprites':
            if current_health < (0.9 * initial_health):
                self.break_object()
                self.full_destruction = True

        elif self.name_folder == 'level_sprites':
            if self.name_file == 'box':
                if self.object_type == 'wood':
                    if current_health < (0.3 * initial_health):
                        self.break_object()
                        self.full_destruction = True
                    elif current_health < (0.6 * initial_health):
                        self.texture = self.big_damage_texture
                    elif current_health < (0.9 * initial_health):
                        self.texture = self.small_damage_texture

    def break_object(self):
        self.alpha = 0
        self.explosion = arcade.load_animated_gif('resources/level_sprites/explosion.gif')
        self.explosion.set_position(self.center_x, self.center_y)
        self.explosion_sprite_list.append(self.explosion)

    def update_animation(self, delta_time: float = 1 / 60):
        if self.explosion is not None:
            self.explosion.update_animation(delta_time)
            if self.explosion.cur_frame_idx < self.explosion_last_frame:
                self.explosion.kill()
                self.kill()
            self.explosion_last_frame = self.explosion.cur_frame_idx if self.explosion else 0
        super().update_animation(delta_time)


class Capybara(arcade.Sprite):
    def __init__(self, level_number: int, pymunk_shape: pm.Shape):
        super().__init__(center_x=pymunk_shape.body.position.x, center_y=pymunk_shape.body.position.y)
        self.width = 95
        self.height = 80
        self.level_number = level_number
        self.pymunk_shape = pymunk_shape
        self.in_sling = False
        self.in_air = False
        self.health = 10
        self.damage = 0

        main_path = 'resources/player_sprites/'
        if self.level_number == 1:
            self.player_normal_texture = arcade.load_texture(f'{main_path}christmas_capybara.png')
            self.player_dead_texture = arcade.load_texture(f'{main_path}christmas_capybara_isDead.png')
        elif self.level_number == 2:
            self.player_normal_texture = arcade.load_texture(f'{main_path}easter_capybara.png')
            self.player_dead_texture = arcade.load_texture(f'{main_path}easter_capybara_isDead.png')
        self.texture = self.player_normal_texture

    def update_animation(self, delta_time: float = 1 / 60):
        self.damage = 0.5 * self.pymunk_shape.body.kinetic_energy
        self.texture = self.player_normal_texture
        if self.health == 0:
            self.texture = self.player_dead_texture


class Enemy(FragileObject):
    def __init__(self, pymunk_shape: pm.Shape, explosion_sprite_list: arcade.SpriteList):
        super().__init__('enemy_sprites', 'pelican', 'sitting', explosion_sprite_list)
        self.center_x = pymunk_shape.body.position.x
        self.center_y = pymunk_shape.body.position.y
        self.scale = ENEMY_SCALING
        self.pymunk_shape = pymunk_shape

    def update_animation(self, delta_time: float = 1 / 60):
        if self.should_update_walk == 0:
            self.cur_texture += 1
            if self.cur_texture > 1:
                self.cur_texture = 0
            self.texture = self.idle_texture_pair[self.cur_texture]
            self.should_update_walk = 100
        self.should_update_walk -= 1
        super().update_animation(delta_time)


class Floor(arcade.Sprite):
    def __init__(self, filename: str, pymunk_shape: pm.Shape):
        super().__init__(filename, center_x=pymunk_shape.body.position.x, center_y=pymunk_shape.body.position.y)
        self.width = 140
        self.height = 70
        self.pymunk_shape = pymunk_shape
        self.damage = 10


class Box(FragileObject):
    def __init__(self, material: str, pymunk_shape: pm.Shape, explosion_sprite_list: arcade.SpriteList):
        super().__init__('level_sprites', 'box', material, explosion_sprite_list)
        self.width = 70
        self.height = 70
        self.pymunk_shape = pymunk_shape
        self.center_x = pymunk_shape.body.position.x
        self.center_y = pymunk_shape.body.position.y

    def update_animation(self, delta_time: float = 1 / 60):
        self.texture = self.idle_texture
        super().update_animation(delta_time)


class Sling(arcade.Sprite):
    def __init__(self, center_x: float, center_y: float):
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

    def set_drag(self, x: float, y: float):
        self.x = x
        self.y = y
        self.dragged = True

    def cancel_drag(self):
        self.dragged = False

    def update_animation(self, delta_time: float = 1 / 60):
        self.texture = self.sling_idle_texture
        if self.dragged:
            self.texture = self.launch_texture

    def draw_sling(self, launching_object):
        if self.dragged:
            point_list = ((self.center_x, self.center_y + 60),
                          (launching_object.body.position.x, launching_object.body.position.y),
                          (self.center_x + 40, self.center_y + 60))
            arcade.draw_line_strip(point_list, color=(70, 40, 25), line_width=4)


class Trail(arcade.SpriteCircle):
    def __init__(self, followed_sprite):
        super().__init__(radius=5, color=arcade.csscolor.WHITE)
        self.followed_sprite = followed_sprite

    def update_animation(self, delta_time: float = 1 / 60):
        self.center_x = self.followed_sprite.center_x
        self.center_y = self.followed_sprite.center_y