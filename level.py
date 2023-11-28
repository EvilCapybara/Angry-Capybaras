import arcade
import math
import pymunk as pm
from pymunk.vec2d import Vec2d
from pyglet.math import Vec2

# from final_angry_capybaras import GameOver, YouWin
from objects import Capybara, Enemy, Floor, Box, Sling, Trail

PLAYER_COLLISION_TYPE = 1
ENEMY_COLLISION_TYPE = 2
BOX_COLLISION_TYPE = 3
FLOOR_COLLISION_TYPE = 4

WALL_FRICTION = 0.6
TILE_SCALING = 1

BOX_MASS = 20
BOX_FRICTION = 0.6

PLAYER_MASS = 25
PLAYER_FRICTION = 0.9
PLAYER_ELASTICITY = 0.4

ENEMY_MASS = 0.1
ENEMY_FRICTION = 0.9
ENEMY_SCALING = 0.7

PLAYER_IMAGE_SIZE = 128
PLAYER_SCALING = 1.0
PLAYER_SPRITE_SIZE = int(PLAYER_IMAGE_SIZE * PLAYER_SCALING)
# SCREEN_WIDTH = SPRITE_SIZE * 15
# SCREEN_HEIGHT = SPRITE_SIZE * 10

SCREEN_WIDTH, SCREEN_HEIGHT = arcade.get_display_size()[0] - 66, arcade.get_display_size()[1] - 234
SCREEN_TITLE = "Angry Capybaras"
MAX_VIEWPORT_WIDTH = 1200
MAX_VIEWPORT_HEIGHT = 675

FLOOR_SCALING = 1.0

PLAYER_START_X = 250
PLAYER_START_Y = 250

# Physics force used to move the player. Higher number, faster accelerating.
PLAYER_JUMP_FORCE = 100
MOVEMENT_SPEED = 5

GRAVITY = (0, -0.25)
OPP_GRAVITY = (0, 0.25)
DAMPING = 0.7

# PLAYER_NUMBER = 3
PLAYER_DAMPING = 0.01
PLAYER_GRAVITY = 0, -900
PLAYER_MAX_VELOCITY = 2000

ENEMY_DAMPING = 0.01
ENEMY_MAX_VELOCITY = 500
MAX_ROPE_LENGTH = 250


class GameView(arcade.View):
    """ Main Window """

    def __init__(self):
        """ Init """
        super().__init__()

        self.in_drag = False
        self.right_place = False
        self.cur_player_sprite = None
        self.sling = None
        self.in_air = None
        self.draw_sling = None
        self.player_moment = None
        self.player_sprite = None
        self.player_dictionary = None
        self.cur_capybara_shape = None

        self.background: arcade.Texture | None = None
        self.one_star: int = 0
        self.two_star: int = 0
        self.three_star: int = 0
        self.player_number: int = 0
        self.enemy_number: int = 0
        self.box_number = 0

        self.scene: arcade.Scene | None = None
        self.rope_shape_list: arcade.ShapeElementList | None = None
        self.rope_shape: arcade.Shape | None = None
        self.radius_exceeded = False

        # Track the current state of what key is pressed
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False
        self.jump_pressed = False
        self.player_was_launched = False

        self.physics_engine: arcade.PymunkPhysicsEngine | None = None
        self.level_number = 1
        self.player_counter = 0
        self.enemy_counter = 0
        self.score = 0
        self.reset_score = True
        self.camera: arcade.Camera | None = None
        self.gui_camera: arcade.Camera | None = None
        self.window.set_viewport(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT)

        self.jump_sound = arcade.load_sound(':resources:sounds/jump3.wav')
        self.game_over_sound = arcade.load_sound(':resources:sounds/lose5.wav')
        self.game_over_sound_player = None
        self.pelican_sound = arcade.load_sound('resources/music_and_sounds/pelican_sound.mp3')
        arcade.load_font('resources/font.ttf')
        # self.explosion: arcade.AnimatedTimeBasedSprite | None = None
        # self.explosion_last_frame: int = 0
        self.background_music: arcade.Sound | None = None

        self.window.set_mouse_visible(True)

        self.space = pm.Space()
        self.space.gravity = GRAVITY
        # self.force = (0, 0)

    def setup(self):
        """ Set up everything """

        # self.cur_level = Level(level_number=1)

        # Create the sprite lists

        # self.background = arcade.load_texture('resources/backgrounds/winter_forest.png')
        # self.camera = arcade.Camera(viewport_width=self.window.width, viewport_height=self.window.height)
        # self.gui_camera = arcade.Camera(viewport_width=self.window.width, viewport_height=self.window.height)
        # self.score = 0
        # self.one_star = 5000
        # self.two_star = 8000
        # self.three_star = 13000

        # self.rope_shape_list = arcade.ShapeElementList()
        # self.scene = arcade.Scene()
        # self.scene.add_sprite_list('Sling')
        # self.scene.add_sprite_list_after('Player', 'Sling')
        # self.scene.add_sprite_list('Enemy', use_spatial_hash=False)
        # self.scene.add_sprite_list('Floor', use_spatial_hash=False)
        # self.scene.add_sprite_list('Box', use_spatial_hash=False)
        # self.scene.add_sprite_list('Explosions', use_spatial_hash=False)

        # Set up the floor
        # texture = arcade.load_texture("resources/physics_assets/PNG/Metal elements/elementMetal012.png")
        # floor_image_size = texture.size
        # floor_level = floor_image_size[1]
        # for x in range(0, SCREEN_WIDTH + 1, floor_image_size[0]):
        #     body_floor = pm.Body(body_type=pm.Body.STATIC)
        #     body_floor.position = x, floor_image_size[1] // 2
        #     shape_floor = pm.Poly.create_box(body=body_floor, size=(140, 70))
        #     shape_floor.friction = WALL_FRICTION
        #     shape_floor.collision_type = FLOOR_COLLISION_TYPE
        #     self.space.add(body_floor, shape_floor)
        #     floor = Floor("resources/physics_assets/PNG/Metal elements/elementMetal012.png", shape_floor)
        #     shape_floor.data = floor
        #     self.scene.add_sprite('Floor', floor)
        #
        # # Set up the sling
        # texture = arcade.load_texture("resources/level_sprites/sling_idle.png")
        # center_x = SCREEN_WIDTH // 8
        # center_y = floor_level + texture.height // 2
        # sling_x, sling_y = int(center_x), int(center_y)
        # self.sling = Sling(center_x=sling_x, center_y=sling_y)
        # self.scene.add_sprite('Sling', self.sling)
        #
        # # Set up the player
        # texture = arcade.load_texture('resources/player_sprites/christmas_capybara.png')
        # player_image_size = texture.size
        # self.player_moment = pm.moment_for_box(mass=PLAYER_MASS, size=player_image_size)
        # self.player_dictionary = dict()
        # for i in range(1, self.player_number + 1):
        #     self.body = pm.Body(mass=PLAYER_MASS, moment=self.player_moment)
        #     self.body.position = 70 * i + texture.width // 2, floor_level + texture.height // 2
        #     self.shape = pm.Poly.create_box(body=self.body, size=player_image_size)
        #     self.shape.friction = PLAYER_FRICTION
        #     self.shape.elasticity = PLAYER_ELASTICITY
        #     self.shape.collision_type = PLAYER_COLLISION_TYPE
        #     self.player_sprite = Capybara(self.shape)
        #     self.player_dictionary[i] = self.shape
        #     # self.player_sprite.in_sling = False
        #     self.shape.data = self.player_sprite
        #     self.scene.add_sprite('Player', self.player_sprite)
        #
        # self.cur_capybara_shape = self.player_dictionary[self.player_number]
        # self.cur_capybara_shape.body.position = self.sling.sling_nest
        # self.cur_player_sprite: Capybara = self.cur_capybara_shape.data
        # self.cur_player_sprite.in_sling = True
        #
        # # Set up the box constructions
        # texture = arcade.load_texture("resources/level_sprites/box/wood_idle.png")
        # box_image_size = texture.size
        # box_size = (int(box_image_size[0] * TILE_SCALING), int(box_image_size[1] * TILE_SCALING))
        # moment = pm.moment_for_box(mass=BOX_MASS, size=box_size)
        # # for y in range(floor_level + box_size[1] // 2, floor_level + 200, box_size[1]):
        # body_box = pm.Body(mass=BOX_MASS, moment=moment)
        # # body_box.position = SCREEN_WIDTH // 2, y
        # body_box.position = SCREEN_WIDTH // 2, floor_level + box_size[1] // 2
        # shape_box = pm.Poly.create_box(body=body_box, size=(70, 70))
        # shape_box.friction = BOX_FRICTION
        # shape_box.elasticity = 0.9
        # shape_box.collision_type = BOX_COLLISION_TYPE
        # self.space.add(body_box, shape_box)
        # box = Box('wood', shape_box, self.scene.get_sprite_list('Explosions'))
        # shape_box.data = box
        # self.scene.add_sprite('Box', box)
        #
        # # Set up the enemy
        # texture = arcade.load_texture("resources/enemy_sprites/pelican_sitting.png")
        # enemy_size = (int(texture.size[0] * ENEMY_SCALING), int(texture.size[1] * ENEMY_SCALING))
        # moment = pm.moment_for_box(mass=ENEMY_MASS, size=enemy_size)
        # body_enemy = pm.Body(mass=ENEMY_MASS, moment=moment)
        # body_enemy.position = SCREEN_WIDTH // 4 + 150, floor_level + enemy_size[1] // 2
        # shape_enemy = pm.Poly.create_box(body=body_enemy, size=enemy_size)
        # shape_enemy.friction = ENEMY_FRICTION
        # shape_enemy.elasticity = 0.4
        # shape_enemy.collision_type = ENEMY_COLLISION_TYPE
        # self.space.add(body_enemy, shape_enemy)
        # self.enemy = Enemy(shape_enemy, self.scene.get_sprite_list('Explosions'))
        # shape_enemy.data = self.enemy
        # self.scene.add_sprite('Enemy', self.enemy)
        #
        # def player_box_collision_handler(arbiter: pm.Arbiter, space: pm.Space, data):
        #     """ Called for player/box collision """
        #     player_shape, box_shape = arbiter.shapes
        #     player: Capybara = player_shape.data
        #     player.health = 0
        #     box: Box = box_shape.data
        #     initial_box_health = box.health
        #     box.manage_damage_textures(initial_health=initial_box_health, damage=player.damage)
        #     if box.full_destruction:
        #         # view: GameView = data["self"]
        #         # view.explosion = arcade.load_animated_gif('resources/level_sprites/explosion.gif')
        #         # view.explosion.set_position(box.center_x, box.center_y)
        #         self.space.remove(box_shape, box_shape.body)
        #         self.score += 3000
        #
        # def player_enemy_collision_handler(arbiter: pm.Arbiter, space: pm.Space, data):
        #     """ Called for player/enemy collision """
        #     player_shape, enemy_shape = arbiter.shapes
        #     player: Capybara = player_shape.data
        #     player.health = 0
        #     enemy: Enemy = enemy_shape.data
        #     initial_enemy_health = enemy.health
        #     enemy.manage_damage_textures(initial_health=initial_enemy_health, damage=player.damage)
        #     if enemy.full_destruction:
        #         # view: GameView = data["self"]
        #         # view.explosion = arcade.load_animated_gif('resources/level_sprites/explosion.gif')
        #         # view.explosion.set_position(enemy.center_x, enemy.center_y)
        #         self.space.remove(enemy_shape, enemy_shape.body)
        #         self.score += 5000
        #
        #
        # def box_floor_collision_handler(arbiter: pm.Arbiter, space: pm.Space, data):
        #     """ Called for box/floor collision """
        #     box_shape, floor_shape = arbiter.shapes
        #     box: Box = box_shape.data
        #     floor: Floor = floor_shape.data
        #     body: pm.Body = box.pymunk_shape.body
        #     if box.pymunk_shape.body.kinetic_energy < 10.0:
        #         return
        #     # box.impact()
        #     # box.was_hit = True
        #
        #
        # player_box_collision = self.space.add_collision_handler(PLAYER_COLLISION_TYPE, BOX_COLLISION_TYPE)
        # player_box_collision.post_solve = player_box_collision_handler
        # player_box_collision.data["self"] = self
        #
        # player_enemy_collision = self.space.add_collision_handler(PLAYER_COLLISION_TYPE, ENEMY_COLLISION_TYPE)
        # player_enemy_collision.post_solve = player_enemy_collision_handler
        # player_enemy_collision.data["self"] = self
        #
        # box_floor_collision = self.space.add_collision_handler(BOX_COLLISION_TYPE, FLOOR_COLLISION_TYPE)
        # box_floor_collision.post_solve = box_floor_collision_handler
        # box_floor_collision.data["self"] = self

    # def on_show_view(self):
    #     self.setup()

    def on_mouse_drag(self, x: int, y: int, dx, dy, buttons: int, modifiers: int):
        if buttons == arcade.MOUSE_BUTTON_LEFT:
            if self.cur_capybara_shape.body not in self.space.bodies:
                self.space.gravity = GRAVITY
                self.space.add(self.cur_capybara_shape.body, self.cur_capybara_shape)
            if self.cur_capybara_shape.point_query(p=(x, y)).distance < 0 or self.radius_exceeded:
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
                    self.initial_direct = (mouse_pos - our_pos)
                    # direct is normalized vector
                    direct, self.distance = self.initial_direct.normalized_and_length()
                    power = self.player_moment * self.distance // 14000
                    self.impulse = (-direct.x * power, -direct.y * power)
                    self.in_drag = True
                    self.sling.dragged = True
                    self.radius_exceeded = self.checking_radius(x, y)
                    if not self.radius_exceeded:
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
            level = Level(1)
            self.window.show_view(level)
        if button == arcade.MOUSE_BUTTON_MIDDLE:
            print(x, y)

    def on_mouse_scroll(self, x: int, y: int, scroll_x: int, scroll_y: int):
        if scroll_y < 0:  # колесико вниз
            self.zoom_in()  # отдаляется
        elif scroll_y > 0:  # колесико наверх
            self.zoom_out()  # приближается

    def zoom_in(self):
        left, right, bottom, top = self.window.get_viewport()
        if right > arcade.get_display_size()[0] and top > arcade.get_display_size()[1]:
            self.window.set_viewport(left * 0.9, right * 0.9, bottom * 0.9, top * 0.9)

    def zoom_out(self):
        left, right, bottom, top = self.window.get_viewport()
        self.window.set_viewport(left * 1.1, right * 1.1, bottom * 1.1, top * 1.1)

    def checking_radius(self, x, y):
        return True if self.distance > MAX_ROPE_LENGTH else False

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
        if screen_center_x < 0 or screen_center_x > SCREEN_WIDTH * 0.25:
            screen_center_x = 0
        if screen_center_y < 0 or screen_center_y > SCREEN_HEIGHT:
            screen_center_y = 0
        player_centered = Vec2(screen_center_x, screen_center_y)

        self.camera.move_to(vector=player_centered, speed=0.2)

    def on_update(self, delta_time):
        """ Movement and game logic """

        for _ in range(9):
            self.space.step(1 / 10)

        self.space.step(1 / 10)

        if self.cur_player_sprite.in_air:
            self.trail = Trail(followed_sprite=self.cur_player_sprite)
            self.scene.add_sprite('Trail', self.trail)
            self.trail.update_animation(delta_time)

        self.scene.update_animation(delta_time, ['Player', 'Enemy', 'Box', 'Sling'])

        # if self.explosion is not None:
        #     self.explosion.update_animation(delta_time)
        #     if self.explosion.cur_frame_idx < self.explosion_last_frame:
        #         self.explosion = None
        #     self.explosion_last_frame = self.explosion.cur_frame_idx if self.explosion else 0

        if self.sling.dragged:
            if self.radius_exceeded:
                self.cur_capybara_shape.body.position = self.sling.sling_nest + self.initial_direct.normalized() * MAX_ROPE_LENGTH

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
                if self.player_counter < self.player_number:
                    if self.enemy_counter < self.enemy_number:
                        self.cur_capybara_shape = self.player_dictionary[self.player_number - self.player_counter]
                        self.cur_capybara_shape.body.position = self.sling.sling_nest
                        self.cur_player_sprite: Capybara = self.cur_capybara_shape.data
                        self.cur_player_sprite.in_sling = True
                    else:
                        import final_angry_capybaras
                        game_view = final_angry_capybaras.YouWin(won_level=self.level_number)
                        self.window.show_view(game_view)
                else:
                    if self.enemy_counter == self.enemy_number:
                        game_view = Level(level_number=2)
                        self.window.show_view(game_view)
                    else:
                        import final_angry_capybaras
                        game_view = final_angry_capybaras.GameOver(failed_level=self.level_number)
                        self.window.show_view(game_view)

        # self.center_camera_to_player()

    def on_draw(self):
        """ Draw everything """
        self.clear()

        if self.camera:
            self.camera.use()
        current_x0, current_width, current_y0, current_height = self.window.get_viewport()
        arcade.draw_lrwh_rectangle_textured(current_x0, current_y0, current_width, current_height, self.background)
        self.scene.draw()
        self.scene['Player'].draw()
        # if self.explosion is not None:
        #     self.explosion.draw()
            # self.rope_shape_list.draw()

        self.sling.draw_sling(self.cur_capybara_shape)

        self.gui_camera.use()
        score_text = f"Score: {self.score}"
        text_object = arcade.Text(text=score_text,
                                  start_x=1327,
                                  start_y=670,
                                  color=arcade.csscolor.BLACK,
                                  font_size=30, font_name='christmas hugs', bold=True, anchor_x='right')
        text_object.draw()


class Level(GameView):
    def __init__(self, level_number: int):
        super().__init__()
        self.level_number = level_number

    def setup(self):

        self.background_music = arcade.Sound('resources/music_and_sounds/main_theme_kakibara.mp3')
        # self.music_player = self.background_music.play(loop=True)

        self.camera = arcade.Camera(viewport_width=self.window.width, viewport_height=self.window.height)
        self.gui_camera = arcade.Camera(viewport_width=self.window.width, viewport_height=self.window.height)
        self.score = 0

        self.rope_shape_list = arcade.ShapeElementList()
        self.scene = arcade.Scene()
        self.scene.add_sprite_list('Sling')
        self.scene.add_sprite_list_after('Player', 'Sling')
        self.scene.add_sprite_list('Enemy', use_spatial_hash=False)
        self.scene.add_sprite_list('Floor', use_spatial_hash=False)
        self.scene.add_sprite_list('Box', use_spatial_hash=False)
        self.scene.add_sprite_list('Explosions', use_spatial_hash=False)
        self.scene.add_sprite_list('Trail')

        if self.level_number == 1:
            self.background = arcade.load_texture('resources/backgrounds/winter_forest.png')
            self.player_texture = arcade.load_texture('resources/player_sprites/christmas_capybara.png')
            self.one_star = 5000
            self.two_star = 8000
            self.three_star = 13000
            self.player_number = 3
            self.enemy_number = 1
            self.box_number = 3

        elif self.level_number == 2:
            self.background = arcade.load_texture('resources/backgrounds/easter_field.png')
            self.player_texture = arcade.load_texture('resources/player_sprites/easter_capybara.png')
            self.one_star = 5000
            self.two_star = 6000
            self.three_star = 8000
            self.player_number = 2
            self.enemy_number = 1
            self.box_number = 3

        # Set up the floor
        texture = arcade.load_texture("resources/physics_assets/PNG/Metal elements/elementMetal012.png")
        floor_image_size = texture.size
        floor_level = floor_image_size[1]
        for x in range(0, self.window.width + 1, floor_image_size[0]):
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
        center_x = self.window.width // 8
        center_y = floor_level + texture.height // 2
        sling_x, sling_y = int(center_x), int(center_y)
        self.sling = Sling(center_x=sling_x, center_y=sling_y)
        self.scene.add_sprite('Sling', self.sling)

        # Set up the player
        player_image_size = self.player_texture.size
        self.player_moment = pm.moment_for_box(mass=PLAYER_MASS, size=player_image_size)
        self.player_dictionary = dict()
        for i in range(1, self.player_number + 1):
            self.body = pm.Body(mass=PLAYER_MASS, moment=self.player_moment)
            self.body.position = 70 * i + texture.width // 2, floor_level + self.player_texture.height // 2
            self.shape = pm.Poly.create_box(body=self.body, size=player_image_size)
            self.shape.friction = PLAYER_FRICTION
            self.shape.elasticity = PLAYER_ELASTICITY
            self.shape.collision_type = PLAYER_COLLISION_TYPE
            self.player_sprite = Capybara(self.level_number, self.shape)
            self.player_dictionary[i] = self.shape
            # self.player_sprite.in_sling = False
            self.shape.data = self.player_sprite
            self.scene.add_sprite('Player', self.player_sprite)

        self.cur_capybara_shape = self.player_dictionary[self.player_number]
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
        body_box.position = self.window.width // 2, floor_level + box_size[1] // 2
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
        body_enemy.position = self.window.width // 4 + 150, floor_level + enemy_size[1] // 2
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
                self.score += 3000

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
                self.enemy_counter += 1
                self.score += 5000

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
