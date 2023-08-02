from character import Pelican

from polygon import Polygon


class Level:
    def __init__(self, pelicans: list, columns: list, beams, space):

        self.pelicans = pelicans
        self.columns = columns
        self.beams = beams
        self.space = space
        self.number = 0
        self.number_of_capybaras = 4

        # lower limit
        self.one_star = 30000
        self.two_stars = 40000
        self.three_stars = 60000
        self.bool_space = False

    def build_0(self):

        # level 0
        pelican1 = Pelican(980, 100, self.space)
        pelican2 = Pelican(985, 182, self.space)

        self.pelicans.append(pelican1)
        self.pelicans.append(pelican2)

        # create beam and column
        p = (950, 80)
        self.columns.append(Polygon(pos=p, width=20, height=85, space=self.space))

        p = (1010, 80)
        self.columns.append(Polygon(pos=p, width=20, height=85, space=self.space))

        p = (980, 150)
        self.columns.append(Polygon(pos=p, width=85, height=20, space=self.space))

        p = (950, 200)
        self.columns.append(Polygon(pos=p, width=20, height=85, space=self.space))

        p = (1010, 200)
        self.columns.append(Polygon(pos=p, width=20, height=85, space=self.space))

        p = (980, 240)
        self.columns.append(Polygon(pos=p, width=85, height=20, space=self.space))

        self.number_of_capybaras = 4
        if self.bool_space:
            self.number_of_capybaras = 8

        self.one_star = 30000
        self.two_stars = 40000
        self.three_stars = 60000
        self.bool_space = False

    def build_1(self):
        # level 1 - добавить свое
        pelican1 = Pelican(980, 100, self.space)
        pelican2 = Pelican(985, 182, self.space)

        self.pelicans.append(pelican1)
        self.pelicans.append(pelican2)

        # create beam and column
        p = (950, 80)
        self.columns.append(Polygon(pos=p, width=20, height=85, space=self.space))

        self.number_of_capybaras = 4
        if self.bool_space:
            self.number_of_capybaras = 8

    def load_level(self):
        try:
            build_name = 'build_' + str(self.number)
            getattr(self, build_name)()

        except AttributeError:
            print('Pepets...')
            # self.number = 0
            # build_name = getattr(self, build_name)()   # ??????
