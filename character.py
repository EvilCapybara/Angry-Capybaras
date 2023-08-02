import pymunk
import pymunk as pm
from pymunk.vec2d import Vec2d


class Capybara:

    def __init__(self, distance: float, angle: float, x: float, y: float, space):
        #self.life = 20
        #self.friction = 1

        mass = 5
        radius = 20
        inertia = pm.moment_for_circle(mass=mass, inner_radius=0, outer_radius=radius, offset=(0, 0))
        body = pm.Body(mass=mass, moment=inertia)

        body.position = x, y

        power = distance * 53
        impulse = power * Vec2d(1, 0)

        angle = -angle
        body.apply_impulse_at_local_point(impulse=impulse.rotated(angle_radians=angle), )

        shape = pm.Circle(body=body, radius=radius, offset=(0, 0))

        shape.elasticity = 0.95

        shape.collision_type = 0

        space.add(body, shape)
        self.body = body
        self.shape = shape


class Pelican:
    def get_body(self) -> pymunk.Body:
        return self.body

    def __init__(self, x: float, y: float, space):
        self.life = 20
        mass = 5
        self.radius = 14

        inertia = pm.moment_for_circle(mass=mass, inner_radius=0, outer_radius=self.radius, offset=(0, 0))
        body = pm.Body(mass=mass, moment=inertia)

        shape = pm.Circle(body=body, radius=self.radius, offset=(0, 0))
        shape.elasticity = 0.95
        shape.friction = 1

        shape.collision_type = 1

        space.add(body, shape)
        self.body = body
        self.shape = shape
