import pygame
import sys
import random
import points_obj
from pygame.locals import *
import speech_recognition as sr
import os
import cv2
import time
import numpy as np
import threading

recognizer = sr.Recognizer()
microphone = sr.Microphone()
# Инициализация Pygame
pygame.init()

# Настройки окна
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Игра с Яной")

# Цвета
GRAY = (200, 200, 200)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 0)
BROWN = (139, 69, 19)
GREEN = (50, 205, 50)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)
BUTTON_COLOR = (100, 150, 255)
LIGHT_BLUE = (173, 216, 230)
LIGHT_BROWN = (160, 82, 45)
PINK = (255, 192, 203)

# Шрифт
font = pygame.font.SysFont("Arial", 24)
button_font = pygame.font.SysFont("Arial", 30)
small_font = pygame.font.SysFont("Arial", 18)
clock = pygame.time.Clock()


def load_image(name, size):
    try:
        image = pygame.image.load(name)
        return pygame.transform.scale(image, size)
    except:
        # Заглушка если изображение не найдено
        surf = pygame.Surface(size)
        surf.fill(
            (
                random.randint(100, 200),
                random.randint(100, 200),
                random.randint(100, 200),
            )
        )
        return surf


# Загрузка изображений
YANA_IMG = load_image("yana.png", (200, 200))
SUN_IMG = load_image("sun.png", (200, 200))
HOUSE_IMG = load_image("house.png", (200, 200))
FLOWER_IMG = load_image("flower.png", (200, 200))
HOME_IMG = load_image("home.png", (60, 60))  # маленькое изображение дома
SQURE_IMG = load_image("squre.png", (200, 200))
CIRCLE_IMG = load_image("circle.png", (200, 200))

RED_IMG = load_image("red.png", (100, 344))
GREEN_IMG = load_image("green.png", (100, 288))
BLUE_IMG = load_image("blue.png", (100, 260))
YELLOW_IMG = load_image("yellow.png", (100, 300))
SP_IMG = [RED_IMG, GREEN_IMG, BLUE_IMG, YELLOW_IMG]


# Размеры изображений
PEOPLE_SIZE = (150, 150)
ITEMS_SIZE = (100, 100)

# Загрузка изображений людей
BABY_IMG = load_image("baby.png", PEOPLE_SIZE)
DOCTOR_IMG = load_image("doctor.png", PEOPLE_SIZE)
OLD_MAN_IMG = load_image("old_man.png", PEOPLE_SIZE)
TEACHER_IMG = load_image("teacher.png", PEOPLE_SIZE)
FIREMAN_IMG = load_image("fireman.png", PEOPLE_SIZE)

# Загрузка изображений предметов
RATTLE_IMG = load_image("rattle.png", ITEMS_SIZE)
CAR_IMG = load_image("car.png", ITEMS_SIZE)
DOLL_IMG = load_image("doll.png", ITEMS_SIZE)
SYRINGE_IMG = load_image("syringe.png", ITEMS_SIZE)
SCOPE_IMG = load_image("scope.png", ITEMS_SIZE)
CASE_IMG = load_image("case.png", ITEMS_SIZE)
CANE_IMG = load_image("cane.png", ITEMS_SIZE)
GLASSES_IMG = load_image("glasses.png", ITEMS_SIZE)
ARMCHAIR_IMG = load_image("armchair.png", ITEMS_SIZE)
HELMET_IMG = load_image("helmet.png", ITEMS_SIZE)
BOARD_IMG = load_image("board.png", ITEMS_SIZE)
FIRE_IMG = load_image("fire.png", ITEMS_SIZE)
FIRE_EXTINGUISHER_IMG = load_image("fire_extinguisher.png", ITEMS_SIZE)
ROBE_IMG = load_image("robe.png", ITEMS_SIZE)
PILLS_IMG = load_image("pills.png", ITEMS_SIZE)
HEART_IMG = load_image("heart.png", ITEMS_SIZE)
BOOK_IMG = load_image("book.png", ITEMS_SIZE)
DESK_IMG = load_image("desk.png", ITEMS_SIZE)
FAMILY_PHOTO = load_image("family.png", (500, 350))
# Звуки
applause_sound = pygame.mixer.Sound("applause.wav")

GRIEF_IMG = load_image("grief.png", (300, 300))  # плачущий ребенок
JOY_IMG = load_image("joy.png", (300, 300))  # смеющийся человек
FEAR_IMG = load_image("fear.png", (300, 300))  # испуганный человек
LOVE_IMG = load_image("love.png", (300, 300))
# Переменные
current_round = 0
drawing = False
points_left = []
points_right = []
middle_line_x = WIDTH // 2


class Shape:
    def __init__(self, shape_type, color, x, y, size=50):
        self.shape_type = shape_type  # 'circle', 'square', 'triangle'
        self.color = color
        self.x = x
        self.y = y
        self.size = size
        self.selected = False
        self.original_pos = (x, y)

    def draw(self, surface):
        if self.shape_type == "circle":
            pygame.draw.circle(surface, self.color, (self.x, self.y), self.size)
            if self.selected:
                pygame.draw.circle(surface, BLACK, (self.x, self.y), self.size + 5, 2)
        elif self.shape_type == "square":
            rect = pygame.Rect(
                self.x - self.size, self.y - self.size, self.size * 2, self.size * 2
            )
            pygame.draw.rect(surface, self.color, rect)
            if self.selected:
                self.size += 5
                rect = pygame.Rect(
                    self.x - self.size, self.y - self.size, self.size * 2, self.size * 2
                )
                pygame.draw.rect(surface, BLACK, rect, 2)
                self.size -= 5
        elif self.shape_type == "triangle":
            points = [
                (self.x, self.y - self.size),
                (self.x - self.size, self.y + self.size),
                (self.x + self.size, self.y + self.size),
            ]
            pygame.draw.polygon(surface, self.color, points)

            if self.selected:
                self.size += 5
                points = [
                    (self.x, self.y - self.size),
                    (self.x - self.size - 5, self.y + self.size),
                    (self.x + self.size, self.y + self.size),
                ]
                pygame.draw.polygon(surface, BLACK, points, 2)
                self.size -= 5

    def is_clicked(self, pos):
        if self.shape_type == "circle":
            distance = ((pos[0] - self.x) ** 2 + (pos[1] - self.y) ** 2) ** 0.5
            return distance <= self.size
        elif self.shape_type == "square":
            return (
                self.x - self.size <= pos[0] <= self.x + self.size
                and self.y - self.size <= pos[1] <= self.y + self.size
            )
        elif self.shape_type == "triangle":
            # Простая проверка для треугольника
            return (
                abs(pos[0] - self.x) <= self.size
                and self.y - self.size <= pos[1] <= self.y + self.size
            )


def draw_text(text, y):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        txt = font.render(line, True, BLACK)
        screen.blit(txt, (20, y + i * 30))


def reset_drawing():
    global points_left, points_right, drawing
    points_left.clear()
    points_right.clear()
    drawing = False


def play_applause():
    applause_sound.play()


def show_balloons():
    balloons = []
    for _ in range(20):
        x = random.randint(0, WIDTH)
        y = random.randint(-HEIGHT, -50)
        balloon = SP_IMG[random.randint(0, 3)]
        balloons.append([x, y, balloon])

    clock = pygame.time.Clock()
    running = True
    while running:
        screen.fill(WHITE)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for b in balloons:
                    dist = (
                        (mx - b[0] + b[2].get_width()) ** 2
                        + (my - b[1] + b[2].get_height() / 2) ** 2
                    ) ** 0.5
                    if dist < 40:
                        balloons.remove(b)
                        break

        # Движение шаров
        for b in balloons:
            b[1] += 3
            screen.blit(b[2], (b[0], b[1]))

        pygame.display.flip()
        clock.tick(60)

        if not balloons:
            pygame.time.wait(2000)
            running = False


def game_loop(image):
    global current_round, drawing
    reset_drawing()
    clock = pygame.time.Clock()
    running = True
    is_drawing = False  # Текущее состояние рисования

    while running:
        screen.fill(WHITE)

        # Отображение Яны
        screen.blit(YANA_IMG, (WIDTH - 180, 0))

        # Центральная линия
        pygame.draw.line(screen, BLACK, (middle_line_x, 0), (middle_line_x, HEIGHT), 2)

        # Объект для обводки
        img_rect = image.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(image, img_rect.topleft)

        # Рисование линий
        for point in points_left:
            pygame.draw.circle(screen, RED, point, 2)
        for point in points_right:
            pygame.draw.circle(screen, RED, point, 2)

        # Кнопка "Готово"
        button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 100, 200, 50)
        pygame.draw.rect(screen, BUTTON_COLOR, button_rect)
        txt = button_font.render("Готово", True, WHITE)
        txt_rect = txt.get_rect(center=button_rect.center)
        screen.blit(txt, txt_rect)

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if button_rect.collidepoint(pos):
                    running = False  # Завершение раунда
                else:
                    is_drawing = True
            elif event.type == pygame.MOUSEBUTTONUP:
                is_drawing = False

        # Плавное рисование при удержании мыши
        if is_drawing:
            pos = pygame.mouse.get_pos()
            x, y = pos

            # Ограничение области рисования вокруг изображения
            distance_to_center = ((x - WIDTH // 2) ** 2 + (y - HEIGHT // 2) ** 2) ** 0.5
            if distance_to_center < 400:
                mirrored_point = (middle_line_x * 2 - x, y)

                if x < middle_line_x:  # Левая сторона
                    points_left.append((x, y))
                    points_right.append(mirrored_point)
                else:  # Правая сторона
                    points_right.append((x, y))
                    points_left.append(mirrored_point)

                # Однократное рисование круга
                pygame.draw.circle(screen, RED, (x, y), 2)
                pygame.draw.circle(screen, RED, mirrored_point, 2)

        pygame.display.flip()
        clock.tick(60)


def calculate_accuracy(points, number):
    """Вычисляет процент правильности по точкам."""
    kol = 0
    for i in points:
        for j in points_obj.points()[number]:
            if distance(i, j) < 7:
                kol += 1
                break
    try:
        return round(kol / len(points) * 100, 1)
    except:
        return 0


def distance(p1, p2):
    """Расстояние между двумя точками."""
    return ((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2) ** 0.5


def shapes_game():
    global current_round

    # Начальные фигуры
    shapes_order = [
        [("circle", RED), ("triangle", BLUE), ("square", GREEN)],
        [("circle", RED), ("triangle", BLUE), ("square", GREEN), ("triangle", BLACK)],
        [
            ("circle", RED),
            ("triangle", BLUE),
            ("square", GREEN),
            ("triangle", BLACK),
            ("square", ORANGE),
        ],
    ]

    current_shapes = []
    selected_shapes = []
    round_completed = False
    message = ""

    for round_num in range(3):
        # Создаем фигуры для текущего раунда
        current_shapes = []
        correct_order = shapes_order[round_num]

        # Верхний ряд - правильный порядок
        for i, (shape_type, color) in enumerate(correct_order):
            x = WIDTH // (len(correct_order) + 1) * (i + 1)
            current_shapes.append(Shape(shape_type, color, x, 150))

        # Нижний ряд - перемешанный порядок
        shuffled_order = correct_order.copy()
        random.shuffle(shuffled_order)

        # Проверяем условия для черного треугольника и оранжевого квадрата
        if round_num >= 1:
            # Черный треугольник не рядом с синим
            blue_index = next(i for i, (t, c) in enumerate(shuffled_order) if c == BLUE)
            black_index = next(
                i for i, (t, c) in enumerate(shuffled_order) if c == BLACK
            )
            if abs(blue_index - black_index) == 1:
                # Меняем местами с другим элементом
                swap_with = (black_index + 1) % len(shuffled_order)
                shuffled_order[black_index], shuffled_order[swap_with] = (
                    shuffled_order[swap_with],
                    shuffled_order[black_index],
                )

        if round_num >= 2:
            # Оранжевый квадрат не рядом с зеленым квадратом
            green_index = next(
                i for i, (t, c) in enumerate(shuffled_order) if c == GREEN
            )
            orange_index = next(
                i for i, (t, c) in enumerate(shuffled_order) if c == ORANGE
            )
            if abs(green_index - orange_index) == 1:
                # Меняем местами с другим элементом
                swap_with = (orange_index + 1) % len(shuffled_order)
                shuffled_order[orange_index], shuffled_order[swap_with] = (
                    shuffled_order[swap_with],
                    shuffled_order[orange_index],
                )

        for i, (shape_type, color) in enumerate(shuffled_order):
            x = WIDTH // (len(shuffled_order) + 1) * (i + 1)
            current_shapes.append(Shape(shape_type, color, x, 450))

        selected_shapes = []
        round_completed = False

        # Сообщение с инструкцией
        if round_num == 0:
            message = "Наведи порядок в фигурках!\nСоедини их в правильном порядке."

        clock = pygame.time.Clock()
        running = True

        while running and not round_completed:
            screen.fill(WHITE)

            # Рисуем все фигуры
            for shape in current_shapes:
                shape.draw(screen)

            # Рисуем линии между выбранными фигурами
            for i in range(len(selected_shapes)):
                if len(selected_shapes[i]) == 2:
                    pygame.draw.line(
                        screen,
                        BLACK,
                        (selected_shapes[i][0].x, selected_shapes[i][0].y),
                        (selected_shapes[i][1].x, selected_shapes[i][1].y),
                        2,
                    )

            # Отображаем сообщение
            # draw_text(message, 20)

            # Отображаем Яну
            screen.blit(YANA_IMG, (WIDTH - 200, HEIGHT - 200))

            # Проверка правильности порядка
            if (
                len(selected_shapes) == len(correct_order)
                and len(selected_shapes[-1]) == 2
            ):
                correct = False
                for i in selected_shapes:
                    if i[0].shape_type == i[1].shape_type and i[0].color == i[1].color:
                        correct = True
                    else:
                        correct = False
                        break

                if correct:
                    for shape in current_shapes:
                        shape.draw(screen)
                    round_completed = True
                    for i in range(len(selected_shapes)):
                        if len(selected_shapes[i]) == 2:
                            pygame.draw.line(
                                screen,
                                BLACK,
                                (selected_shapes[i][0].x, selected_shapes[i][0].y),
                                (selected_shapes[i][1].x, selected_shapes[i][1].y),
                                2,
                            )
                    pygame.display.flip()
                    message = "Молодец! Все правильно!\nЯна благодарит тебя!"
                    pygame.time.wait(1000)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    for shape in current_shapes:
                        if shape.is_clicked(pos):
                            shape.selected = not shape.selected
                            if shape.selected and shape not in selected_shapes:
                                if (
                                    len(selected_shapes) == 0
                                    or len(selected_shapes[-1]) == 2
                                ):
                                    selected_shapes.append([shape])
                                else:
                                    selected_shapes[-1].append(shape)
                            elif not shape.selected:
                                for i in selected_shapes:
                                    if shape == i[0] or shape == i[1]:
                                        if shape == i[0] and len(i) > 1:
                                            i[1].selected = False
                                        else:
                                            i[0].selected = False
                                        selected_shapes.remove(i)
                                        break
            pygame.display.flip()
            clock.tick(60)

        # Показываем сообщение о завершении раунда
        screen.fill(WHITE)
        draw_text(message, HEIGHT // 2 - 50)
        screen.blit(YANA_IMG, (WIDTH - 200, HEIGHT - 200))
        pygame.display.flip()
        pygame.time.wait(2000)


class PersonItemGame:
    def __init__(self):
        self.rounds = [
            {  # Первый раунд
                "people": ["Малыш", "Врач", "Пожилой человек"],
                "people_imgs": [BABY_IMG, DOCTOR_IMG, OLD_MAN_IMG],
                "items": [
                    "Погремушка",
                    "Машинка",
                    "Кукла",
                    "Шприц",
                    "Светоскоп",
                    "Чемоданчик",
                    "Трость",
                    "Очки",
                    "Кресло",
                ],
                "items_imgs": [
                    RATTLE_IMG,
                    CAR_IMG,
                    DOLL_IMG,
                    SYRINGE_IMG,
                    SCOPE_IMG,
                    CASE_IMG,
                    CANE_IMG,
                    GLASSES_IMG,
                    ARMCHAIR_IMG,
                ],
                "correct_pairs": {
                    "Малыш": ["Погремушка", "Машинка", "Кукла"],
                    "Врач": ["Шприц", "Светоскоп", "Чемоданчик"],
                    "Пожилой человек": ["Трость", "Очки", "Кресло"],
                },
            },
            {  # Второй раунд
                "people": ["Учитель", "Пожарный", "Врач"],
                "people_imgs": [TEACHER_IMG, FIREMAN_IMG, DOCTOR_IMG],
                "items": [
                    "Доска",
                    "Книга",
                    "Парта",
                    "Каска",
                    "Огнетушитель",
                    "Огонь",
                    "Халат",
                    "Таблетки",
                    "Сердце",
                ],
                "items_imgs": [
                    BOARD_IMG,
                    BOOK_IMG,
                    DESK_IMG,
                    HELMET_IMG,
                    FIRE_EXTINGUISHER_IMG,
                    FIRE_IMG,
                    ROBE_IMG,
                    PILLS_IMG,
                    HEART_IMG,
                ],
                "correct_pairs": {
                    "Учитель": ["Доска", "Книга", "Парта"],
                    "Пожарный": ["Каска", "Огнетушитель", "Огонь"],
                    "Врач": ["Халат", "Таблетки", "Сердце"],
                },
            },
        ]
        self.current_round = 0
        self.lines = []
        self.selected_person = None
        self.selected_item = None
        self.completed = False
        self.message = ""
        self.setup_round()

    def setup_round(self):
        """Подготовка текущего раунда"""
        self.people_rects = []
        self.items_rects = []
        self.people_pos = []
        self.items_pos = []

        # Позиции людей
        people_count = len(self.rounds[self.current_round]["people"])
        for i in range(people_count):
            x = WIDTH // (people_count + 1) * (i + 1)
            y = 150
            self.people_pos.append((x, y))

        # Позиции предметов (3x3 сетка)
        for i in range(9):
            col = i % 3
            row = i // 3
            x = 200 + col * 150
            y = 350 + row * 100
            self.items_pos.append((x, y))

    def draw_round(self, screen):
        screen.fill(WHITE)

        # Отображение сообщения
        if self.message:
            draw_text(self.message, 20)

        # Отображение людей
        people_imgs = self.rounds[self.current_round]["people_imgs"]
        for i, (img, pos) in enumerate(zip(people_imgs, self.people_pos)):
            x, y = pos
            screen.blit(img, (x - PEOPLE_SIZE[0] // 2, y - PEOPLE_SIZE[1] // 2))

            # Выделение если выбран
            if self.selected_person == self.rounds[self.current_round]["people"][i]:
                pygame.draw.rect(
                    screen,
                    GREEN,
                    (
                        x - PEOPLE_SIZE[0] // 2 - 5,
                        y - PEOPLE_SIZE[1] // 2 - 5,
                        PEOPLE_SIZE[0] + 10,
                        PEOPLE_SIZE[1] + 10,
                    ),
                    3,
                )

        # Отображение предметов
        items_imgs = self.rounds[self.current_round]["items_imgs"]
        for i, (img, pos) in enumerate(zip(items_imgs, self.items_pos)):
            x, y = pos
            screen.blit(img, (x - ITEMS_SIZE[0] // 2, y - ITEMS_SIZE[1] // 2))

            # Выделение если выбран
            if self.selected_item == self.rounds[self.current_round]["items"][i]:
                pygame.draw.rect(
                    screen,
                    BLUE,
                    (
                        x - ITEMS_SIZE[0] // 2 - 5,
                        y - ITEMS_SIZE[1] // 2 - 5,
                        ITEMS_SIZE[0] + 10,
                        ITEMS_SIZE[1] + 10,
                    ),
                    3,
                )

        # Рисование линий
        for line in self.lines:
            pygame.draw.line(screen, BLACK, line[2][0], line[2][1], 3)

        # Кнопка "Проверить"
        if len(self.lines) == sum(
            len(v) for v in self.rounds[self.current_round]["correct_pairs"].values()
        ):
            button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 100, 200, 50)
            pygame.draw.rect(screen, BUTTON_COLOR, button_rect)
            txt = button_font.render("Проверить", True, WHITE)
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT - 90))
            return button_rect

        return None

    def handle_click(self, pos):
        # Проверка клика по людям
        for i, (person, img_pos) in enumerate(
            zip(self.rounds[self.current_round]["people"], self.people_pos)
        ):
            x, y = img_pos
            person_rect = pygame.Rect(
                x - PEOPLE_SIZE[0] // 2,
                y - PEOPLE_SIZE[1] // 2,
                PEOPLE_SIZE[0],
                PEOPLE_SIZE[1],
            )
            if person_rect.collidepoint(pos):
                if self.selected_person == person:
                    self.selected_person = None
                else:
                    self.selected_person = person

        # Проверка клика по предметам
        items = self.rounds[self.current_round]["items"]
        for i, (item, img_pos) in enumerate(zip(items, self.items_pos)):
            x, y = img_pos
            item_rect = pygame.Rect(
                x - ITEMS_SIZE[0] // 2,
                y - ITEMS_SIZE[1] // 2,
                ITEMS_SIZE[0],
                ITEMS_SIZE[1],
            )
            if item_rect.collidepoint(pos):
                if self.selected_item == item:
                    self.selected_item = None
                else:
                    self.selected_item = item

        # Если выбраны и человек и предмет - создаем соединение
        if self.selected_person and self.selected_item:
            # Проверяем, что предмет принадлежит человеку
            # if self.selected_item in self.rounds[self.current_round]["correct_pairs"][self.selected_person]:
            # Находим координаты центров изображений
            person_idx = self.rounds[self.current_round]["people"].index(
                self.selected_person
            )
            px, py = self.people_pos[person_idx]

            item_idx = items.index(self.selected_item)
            ix, iy = self.items_pos[item_idx]
            if (
                self.selected_person,
                self.selected_item,
                [(px, py), (ix, iy)],
            ) in self.lines:
                self.lines.remove(
                    (self.selected_person, self.selected_item, [(px, py), (ix, iy)])
                )
            else:
                # Добавляем соединение
                self.lines.append(
                    (self.selected_person, self.selected_item, [(px, py), (ix, iy)])
                )

            # Удаляем предмет из списка доступных
            # items.pop(item_idx)
            # self.rounds[self.current_round]["items_imgs"].pop(item_idx)
            # self.items_pos.pop(item_idx)

            self.selected_person = None
            self.selected_item = None

    def check_connections(self):
        # Проверяем все ли соединения правильные
        correct = True
        for line in self.lines:
            person, item, _ = line
            if item not in self.rounds[self.current_round]["correct_pairs"][person]:
                correct = False
                break

        if correct:
            self.message = "Отлично! Все правильно!"
            self.completed = True
            return True
        else:
            self.message = "Есть ошибки, попробуй еще раз!"
            self.reset_connections()
            return False

    def reset_connections(self):
        """Сброс всех соединений"""
        self.lines = []
        self.selected_person = None
        self.selected_item = None
        # Восстанавливаем предметы
        if self.current_round == 0:
            self.rounds[0]["items"] = [
                "Погремушка",
                "Машинка",
                "Кукла",
                "Шприц",
                "Светоскоп",
                "Чемоданчик",
                "Трость",
                "Очки",
                "Кресло",
            ]
            self.rounds[0]["items_imgs"] = [
                RATTLE_IMG,
                CAR_IMG,
                DOLL_IMG,
                SYRINGE_IMG,
                SCOPE_IMG,
                CASE_IMG,
                CANE_IMG,
                GLASSES_IMG,
                ARMCHAIR_IMG,
            ]
        else:
            self.rounds[1]["items"] = [
                "Доска",
                "Книга",
                "Парта",
                "Каска",
                "Огнетушитель",
                "Огонь",
                "Халат",
                "Таблетки",
                "Сердце",
            ]
            self.rounds[1]["items_imgs"] = [
                BOARD_IMG,
                BOOK_IMG,
                DESK_IMG,
                HELMET_IMG,
                FIRE_EXTINGUISHER_IMG,
                FIRE_IMG,
                ROBE_IMG,
                PILLS_IMG,
                HEART_IMG,
            ]
        self.setup_round()

    def next_round(self):
        self.current_round += 1
        if self.current_round < len(self.rounds):
            self.lines = []
            self.selected_person = None
            self.selected_item = None
            self.completed = False
            self.message = ""
            self.setup_round()
            return True
        return False


def draw_text(text, y):
    txt = font.render(text, True, BLACK)
    screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, y))


def person_item_game_loop():
    clock = pygame.time.Clock()
    game = PersonItemGame()
    running = True

    while running:
        button_rect = game.draw_round(screen)

        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == MOUSEBUTTONDOWN:
                if button_rect and button_rect.collidepoint(event.pos):
                    if game.check_connections():
                        if not game.next_round():
                            running = False
                else:
                    game.handle_click(event.pos)

        pygame.display.flip()
        clock.tick(60)



class EmotionsGame:
    def __init__(self):
        self.emotions = [
            {
                "name": "Горе",
                "image": GRIEF_IMG,
                "text": "Это горе, теперь скажи ты что это",
            },
            {
                "name": "Радость",
                "image": JOY_IMG,
                "text": "Это радость, теперь скажи ты что это",
            },
            {
                "name": "Страх",
                "image": FEAR_IMG,
                "text": "Это страх, теперь скажи ты что это",
            },
            {
                "name": "Любовь",
                "image": LOVE_IMG,
                "text": "Это любовь, теперь скажи ты что это",
            },
        ]
        self.current_emotion = 0
        self.waiting_for_answer = False
        self.recognizing_speech = False
        self.answer_time = 0
        self.final_round = False
        self.selected_emotion = None
        self.emotion_rects = []
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.voice_answer = ""
        self.show_success = False
        self.success_time = 0
        self.show_error = False
        self.error_time = 0
        self.final_message = ""
        self.skip_button = pygame.Rect(50, HEIGHT - 100, 200, 50)
        self.final_round_attempt = 0
        self.max_final_attempts = 3
        self.final_round_listening = False

        # Настройка микрофона
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def start_speech_recognition(self):
        """Начинает процесс распознавания речи в отдельном потоке"""
        self.recognizing_speech = True
        self.voice_answer = ""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=3)
            try:
                self.voice_answer = self.recognizer.recognize_google(
                    audio, language="ru-RU"
                ).lower()
            except (sr.UnknownValueError, sr.RequestError):
                self.voice_answer = ""
        except Exception as e:
            print(f"Ошибка распознавания: {e}")
            self.voice_answer = ""
        finally:
            self.recognizing_speech = False

    def check_answer(self, recognized_text):
        """Проверяет правильность ответа"""
        correct_emotion = self.emotions[self.current_emotion]["name"].lower()
        return correct_emotion in recognized_text

    def draw(self, screen):
        screen.fill(WHITE)

        # Отображение Яны
        screen.blit(YANA_IMG, (WIDTH - 200, HEIGHT - 200))

        if not self.final_round:
            # Обычный раунд с одной эмоцией
            emotion = self.emotions[self.current_emotion]

            # Отображение изображения эмоции
            img_rect = emotion["image"].get_rect(center=(WIDTH // 2 - 100, HEIGHT // 2))
            screen.blit(emotion["image"], img_rect)

            # Отображение названия эмоции
            text = font.render(emotion["name"], True, BLACK)
            screen.blit(text, (WIDTH // 2 + 100, HEIGHT // 2 - 15))

            # Отображение текста Яны
            yana_text = font.render(emotion["text"], True, BLACK)
            screen.blit(yana_text, (50, 50))

            # Если ждем ответа
            if self.waiting_for_answer:
                if self.recognizing_speech:
                    prompt = font.render("Слушаю...", True, BLUE)
                else:
                    prompt = font.render(
                        "Говорите сейчас или нажмите кнопку", True, BLUE
                    )
                screen.blit(prompt, (50, 100))

                # Кнопка "Пропустить"
                pygame.draw.rect(screen, ORANGE, self.skip_button)
                skip_text = font.render("Пропустить", True, WHITE)
                screen.blit(
                    skip_text, (self.skip_button.x + 50, self.skip_button.y + 15)
                )

            # Сообщение об успехе
            if self.show_success:
                success_text = font.render("Молодец! Правильно!", True, GREEN)
                screen.blit(success_text, (50, 150))

            # Сообщение об ошибке
            if self.show_error:
                error_text = font.render("Попробуйте еще раз", True, RED)
                screen.blit(error_text, (50, 150))
        else:
            # Финальный раунд
            img_rect = JOY_IMG.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
            screen.blit(JOY_IMG, img_rect)

            # Вопрос
            yana_text = font.render(
                "Какая это эмоция? Скажите правильный ответ:", True, BLACK
            )
            screen.blit(yana_text, (WIDTH // 2 - yana_text.get_width() // 2, 50))

            # Индикатор состояния распознавания
            if self.final_round_listening:
                status_text = font.render("Слушаю...", True, BLUE)
                screen.blit(
                    status_text,
                    (WIDTH // 2 - status_text.get_width() // 2, HEIGHT // 2 + 30),
                )

            # Варианты ответов
            options_bg = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 + 60, 400, 60)
            pygame.draw.rect(screen, (240, 240, 240), options_bg, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), options_bg, 2, border_radius=10)

            options_text = font.render(
                "Варианты: Горе, Радость, Страх, Любовь", True, BLACK
            )
            screen.blit(
                options_text,
                (WIDTH // 2 - options_text.get_width() // 2, HEIGHT // 2 + 80),
            )

            # Результат
            if self.final_message:
                result_y = HEIGHT // 2 + 130
                color = GREEN if "Молодец" in self.final_message else RED
                result_text = font.render(self.final_message, True, color)
                screen.blit(
                    result_text, (WIDTH // 2 - result_text.get_width() // 2, result_y)
                )

                if "Молодец" in self.final_message:
                    next_text = font.render("Игра завершена!", True, BLUE)
                    screen.blit(
                        next_text,
                        (WIDTH // 2 - next_text.get_width() // 2, result_y + 40),
                    )

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            if not self.final_round:
                if self.waiting_for_answer and self.skip_button.collidepoint(event.pos):
                    self.next_emotion()
            else:
                pass  # В финальном раунде только голосовой ввод

        return False

    def update(self):
        # Обработка обычных раундов
        if not self.final_round:
            if (
                self.waiting_for_answer
                and not self.recognizing_speech
                and not self.voice_answer
            ):
                # Начинаем распознавание, если еще не начали
                self.start_speech_recognition()

            if self.voice_answer:
                # Проверяем ответ
                if self.check_answer(self.voice_answer):
                    self.show_success = True
                    self.success_time = pygame.time.get_ticks()
                    self.waiting_for_answer = False
                    self.voice_answer = ""
                else:
                    self.show_error = True
                    self.error_time = pygame.time.get_ticks()
                    self.voice_answer = ""

            # Автоматический переход после успеха
            if self.show_success and pygame.time.get_ticks() - self.success_time > 2000:
                self.show_success = False
                self.next_emotion()

            # Скрываем сообщение об ошибке через 2 секунды
            if self.show_error and pygame.time.get_ticks() - self.error_time > 2000:
                self.show_error = False
                if not self.recognizing_speech:
                    self.start_speech_recognition()

        # Обработка финального раунда
        else:
            if not self.final_message or "Неправильно" in self.final_message:
                if not self.recognizing_speech and not self.final_round_listening:
                    # Запускаем распознавание с задержкой после ошибки
                    if "Неправильно" in self.final_message:
                        if pygame.time.get_ticks() - self.error_time > 2000:
                            self.final_round_listening = True
                            self.final_message = ""
                    else:
                        self.final_round_listening = True

                if (
                    self.final_round_listening
                    and not self.recognizing_speech
                    and not self.voice_answer
                ):
                    self.start_speech_recognition()

                if self.voice_answer:
                    self.final_round_listening = False
                    if "радость" in self.voice_answer.lower():
                        self.final_message = "Молодец! Это действительно радость!"
                        self.show_success = True
                        self.success_time = pygame.time.get_ticks()
                    else:
                        self.final_round_attempt += 1
                        if self.final_round_attempt >= self.max_final_attempts:
                            self.final_message = (
                                "Правильный ответ: Радость. Давайте продолжим!"
                            )
                        else:
                            self.final_message = f"Неправильно! Попытка {self.final_round_attempt}/{self.max_final_attempts}. Попробуйте еще раз."
                        self.show_error = True
                        self.error_time = pygame.time.get_ticks()
                        self.voice_answer = ""

    def next_emotion(self):
        self.current_emotion += 1
        if self.current_emotion >= len(self.emotions):
            self.final_round = True
        else:
            self.waiting_for_answer = True
            self.voice_answer = ""

    def run(self):
        clock = pygame.time.Clock()
        running = True

        # Начинаем первый раунд
        self.waiting_for_answer = True

        while running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                else:
                    self.handle_event(event)

            self.update()
            self.draw(screen)
            pygame.display.flip()
            clock.tick(60)

            # Завершаем игру после финального раунда
            if (
                self.final_round
                and self.final_message
                and "Молодец" in self.final_message
            ):
                pygame.time.wait(3000)
                running = False

        return True


class WaterGlassGame:
    def __init__(self):
        self.current_round = 0
        self.water_levels = [0, 0, 0]  # Уровни воды в стаканах
        self.max_levels = [400, 200, 150]  # Максимальные уровни для каждого раунда
        self.pouring = False
        self.target_levels = []  # Целевые уровни для каждого стакана
        self.message = ""
        self.success = False
        self.glass_positions = []
        self.tap_position = (100, 100)
        self.water_stream = []
        self.filling_speed = 2
        self.round_started = False
        self.selected_glass = -1  # Индекс выбранного стакана (-1 - не выбран)
        self.setup_round()

    def setup_round(self):
        self.water_levels = [0, 0, 0]
        self.pouring = False
        self.success = False
        self.water_stream = []
        self.round_started = False
        self.selected_glass = -1

        if self.current_round == 0:
            # Первый раунд - 1 стакан, нужно заполнить до линии
            self.target_levels = [300]
            self.glass_positions = [(WIDTH // 2, 400)]
            self.message = (
                "Налей воды так, чтобы она не пролилась, край обозначен линией"
            )
        elif self.current_round == 1:
            # Второй раунд - 2 стакана, по половинке в каждый
            self.target_levels = [200, 200]
            self.glass_positions = [(WIDTH // 3, 400), (2 * WIDTH // 3, 400)]
            self.message = "Налей в каждый стакан только по половинке воды"
        elif self.current_round == 2:
            # Третий раунд - 3 стакана с разным уровнем
            self.target_levels = [350, 250, 150]
            self.glass_positions = [
                (WIDTH // 4, 400),
                (WIDTH // 2, 400),
                (3 * WIDTH // 4, 400),
            ]
            self.message = "В первый стакан налей больше воды, во второй - средне, в третий - меньше"

    def draw(self, screen):
        screen.fill(WHITE)

        # Отображение Яны
        screen.blit(YANA_IMG, (WIDTH - 200, HEIGHT - 200))

        # Отображение сообщения
        draw_text(self.message, 20)

        # Рисуем кран
        pygame.draw.rect(
            screen,
            (100, 100, 100),
            (self.tap_position[0] - 20, self.tap_position[1], 40, 50),
        )
        pygame.draw.rect(
            screen,
            (150, 150, 150),
            (self.tap_position[0] - 10, self.tap_position[1] + 50, 20, 30),
        )

        # Рисуем поток воды
        if self.pouring and self.selected_glass >= 0:
            glass_x, glass_y = self.glass_positions[self.selected_glass]
            stream_end = (glass_x, glass_y - self.water_levels[self.selected_glass])

            if len(self.water_stream) < 20:
                self.water_stream.append(
                    (self.tap_position[0], self.tap_position[1] + 80)
                )

            # Обновляем последнюю точку потока, чтобы она следовала за стаканом
            if len(self.water_stream) > 0:
                self.water_stream[-1] = (glass_x, self.tap_position[1] + 80)

            for i in range(1, len(self.water_stream)):
                pygame.draw.line(
                    screen, BLUE, self.water_stream[i - 1], self.water_stream[i], 3
                )

        # Рисуем стаканы
        for i, (x, y) in enumerate(self.glass_positions):
            # Вода в стакане
            pygame.draw.rect(
                screen,
                (173, 216, 230),
                (x - 50, y - self.water_levels[i], 100, self.water_levels[i]),
            )
            # Контур стакана
            pygame.draw.rect(screen, BLACK, (x - 50, y - 400, 100, 400), 2)

            # Выделение выбранного стакана
            if i == self.selected_glass:
                pygame.draw.rect(screen, GREEN, (x - 55, y - 405, 110, 410), 3)

            # Линия-ориентир (только в первом раунде)
            if self.current_round == 0 and i == 0:
                pygame.draw.line(
                    screen,
                    RED,
                    (x - 50, y - self.target_levels[0]),
                    (x + 50, y - self.target_levels[0]),
                    2,
                )

        # Сообщение об успехе
        if self.success:
            success_text = font.render("Молодец! Ты сделал все правильно!", True, GREEN)
            screen.blit(success_text, (WIDTH // 2 - success_text.get_width() // 2, 50))

        # Кнопка "Далее" после успешного выполнения
        if self.success:
            button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 100, 200, 50)
            pygame.draw.rect(screen, BUTTON_COLOR, button_rect)
            txt = button_font.render("Далее", True, WHITE)
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT - 90))
            return button_rect

        return None

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            # Начало раунда при первом клике
            if not self.round_started:
                self.round_started = True
                self.message = ""

            # Проверяем, кликнули ли по стакану
            for i, (x, y) in enumerate(self.glass_positions):
                glass_rect = pygame.Rect(x - 50, y - 400, 100, 400)
                if glass_rect.collidepoint(event.pos):
                    self.selected_glass = i
                    self.pouring = True
                    self.water_stream = []
                    break

        elif event.type == MOUSEBUTTONUP:
            # Остановка наливания
            self.pouring = False
            self.water_stream = []

            # Проверяем результат только если был выбран стакан
            if self.selected_glass >= 0:
                self.check_result()

    def update(self):
        if self.pouring and self.selected_glass >= 0:
            # Наливаем воду только в выбранный стакан
            if (
                self.water_levels[self.selected_glass] < 400
            ):  # Максимальная высота стакана
                self.water_levels[self.selected_glass] += self.filling_speed

    def check_result(self):
        if self.current_round == 0:
            # Проверка для первого раунда - уровень в пределах 20 пикселей от цели
            if abs(self.water_levels[0] - self.target_levels[0]) < 40:
                self.success = True
            if self.water_levels[0]>self.target_levels[0]+50:
                self.success = False
                self.water_levels[0] = 0
        elif self.current_round == 1:
            # Проверка для второго раунда - оба стакана примерно наполовину
            correct = True
            for i in range(2):
                if abs(self.water_levels[i] - self.target_levels[i]) > 30:
                    correct = False
                if self.water_levels[i]>self.target_levels[i]+40:
                    self.water_levels[i] = 0
                    correct = False
            self.success = correct
        elif self.current_round == 2:
            # Проверка для третьего раунда - правильное соотношение уровней
            if (
                self.water_levels[0] > self.water_levels[1] > self.water_levels[2]
                and self.water_levels[0] > 200
                and abs(self.water_levels[1] - 200) < 30
                and 0 < self.water_levels[2] < 200
            ):
                self.success = True
            if self.water_levels[1]>240:
                self.water_levels[1] = 0
            if self.water_levels[2]>220:
                self.water_levels[2] = 0


    def next_round(self):
        self.current_round += 1
        if self.current_round < 3:
            self.setup_round()
            return True
        return False

    def run(self):
        clock = pygame.time.Clock()
        running = True

        while running:
            button_rect = self.draw(screen)

            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                elif event.type == MOUSEBUTTONDOWN:
                    if button_rect and button_rect.collidepoint(event.pos):
                        if not self.next_round():
                            running = False
                    else:
                        self.handle_event(event)
                elif event.type == MOUSEBUTTONUP:
                    self.handle_event(event)

            self.update()
            pygame.display.flip()
            clock.tick(60)

        return True


class VideoPlayer:
    def __init__(self):
        self.cap = None
        self.current_frame = None
        self.playing = False
        self.loop_count = 0
        self.target_loops = 0
        self.thread = None

    def load_video(self, filename):
        """Загружает видеофайл"""
        if self.cap:
            self.cap.release()

        if not os.path.exists(filename):
            print(f"Видеофайл {filename} не найден!")
            return False

        self.cap = cv2.VideoCapture(filename)
        if not self.cap.isOpened():
            print(f"Не удалось открыть видео {filename}")
            return False

        return True

    def play_video(self, loops=1):
        """Воспроизводит видео указанное количество раз"""
        if not self.cap:
            return False

        self.playing = True
        self.loop_count = 0
        self.target_loops = loops

        # Запускаем поток для воспроизведения видео
        if self.thread and self.thread.is_alive():
            self.playing = False
            time.sleep(0.1)

        self.thread = threading.Thread(target=self._play_loop)
        self.thread.daemon = True
        self.thread.start()
        return True

    def _play_loop(self):
        """Воспроизведение видео в отдельном потоке"""
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 30  # Значение по умолчанию

        frame_delay = 1.0 / fps

        while self.playing and self.loop_count < self.target_loops:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Перематываем в начало

            ret, frame = self.cap.read()
            while self.playing and ret and self.loop_count < self.target_loops:
                # Конвертируем кадр из BGR (OpenCV) в RGB (Pygame)
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_rgb = np.rot90(frame_rgb)  # Поворачиваем на 90 градусов
                self.current_frame = pygame.surfarray.make_surface(frame_rgb)

                ret, frame = self.cap.read()
                time.sleep(frame_delay)

            self.loop_count += 1

        self.playing = False

    def stop(self):
        """Останавливает воспроизведение"""
        self.playing = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)

    def get_frame(self):
        """Возвращает текущий кадр"""
        return self.current_frame

    def is_playing(self):
        """Проверяет, воспроизводится ли видео"""
        return self.playing


class EmotionsGame2:
    def __init__(self):
        # Эмоции и соответствующие видеофайлы
        self.emotions = [
            {
                "name": "Гнев",
                "video": "anger.mp4",
                "text": "Это гнев, повтори за мной",
                "keywords": ["гнев", "злость", "сердит", "злой", "разозлился"],
            },
            {
                "name": "Печаль",
                "video": "sadness.mp4",
                "text": "Это печаль, повтори за мной",
                "keywords": ["печаль", "грусть", "грустно", "расстроен"],
            },
            {
                "name": "Страх",
                "video": "fear.mp4",
                "text": "Это страх, повтори за мной",
                "keywords": ["страх", "боюсь", "испуг", "пугаюсь", "страшно"],
            },
        ]

        # Проверка наличия видеофайлов
        for emotion in self.emotions:
            if not os.path.exists(emotion["video"]):
                print(f"Внимание: видеофайл {emotion['video']} не найден!")

        self.current_emotion = 0
        self.play_count = 0
        self.game_completed = False
        self.video_player = VideoPlayer()
        self.recognizing_speech = False
        self.voice_answer = ""
        self.recognition_thread = None
        self.recognition_result = None
        self.show_recognition_button = False

        # Размеры видео
        self.video_width, self.video_height = 400, 300
        self.video_rect = pygame.Rect(
            WIDTH // 2 - self.video_width // 2,
            HEIGHT // 2 - self.video_height // 2 - 50,
            self.video_width,
            self.video_height,
        )

        # Кнопки
        self.next_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 50)
        self.recognize_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 150, 200, 50)
        self.skip_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 220, 200, 50)

    def play_video(self):
        """Воспроизведение видеофайла текущей эмоции"""
        emotion = self.emotions[self.current_emotion]

        if not self.video_player.load_video(emotion["video"]):
            # Если видео не загрузилось, создаем заглушку
            return False

        return self.video_player.play_video(loops=1)

    def stop_video(self):
        """Останавливает воспроизведение видео"""
        self.video_player.stop()

    def start_speech_recognition(self):
        """Начинает процесс распознавания речи в отдельном потоке"""
        if self.recognition_thread and self.recognition_thread.is_alive():
            return

        self.recognizing_speech = True
        self.voice_answer = ""
        self.recognition_result = None

        def recognition_task():
            try:
                with microphone as source:
                    # Подсказка для пользователя
                    self.recognition_result = "Слушаю... Говорите сейчас"

                    # Слушаем аудио с таймаутом
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)

                    try:
                        # Распознаем речь на русском языке
                        text = recognizer.recognize_google(
                            audio, language="ru-RU"
                        ).lower()
                        self.recognition_result = text
                        self.voice_answer = text
                    except sr.UnknownValueError:
                        self.recognition_result = "Не удалось распознать речь"
                        self.voice_answer = ""
                    except sr.RequestError as e:
                        self.recognition_result = f"Ошибка сервиса: {e}"
                        self.voice_answer = ""
                    except sr.WaitTimeoutError:
                        self.recognition_result = "Время ожидания истекло"
                        self.voice_answer = ""

            except Exception as e:
                self.recognition_result = f"Ошибка: {str(e)}"
                self.voice_answer = ""
            finally:
                self.recognizing_speech = False

        self.recognition_thread = threading.Thread(target=recognition_task)
        self.recognition_thread.daemon = True
        self.recognition_thread.start()

    def check_answer(self, recognized_text):
        """Проверяет правильность ответа"""
        if not recognized_text:
            return False

        emotion = self.emotions[self.current_emotion]
        recognized_text = recognized_text.lower()

        # Проверяем наличие ключевых слов в распознанном тексте
        for keyword in emotion["keywords"]:
            if keyword in recognized_text:
                return True

        # Дополнительная проверка по названию эмоции
        emotion_name = emotion["name"].lower()
        return emotion_name in recognized_text

    def draw(self, screen):
        screen.fill(WHITE)

        # Отображение Яны
        screen.blit(YANA_IMG, (WIDTH - 200, HEIGHT - 200))

        if not self.game_completed:
            emotion = self.emotions[self.current_emotion]

            # Отображение видео или заглушки
            if self.video_player.is_playing():
                frame = self.video_player.get_frame()
                if frame:
                    # Масштабируем кадр под нужный размер
                    scaled_frame = pygame.transform.scale(
                        frame, (self.video_width, self.video_height)
                    )
                    screen.blit(scaled_frame, self.video_rect)
                else:
                    # Заглушка для видео
                    pygame.draw.rect(screen, (200, 200, 200), self.video_rect)
                    text = font.render(emotion["name"], True, BLACK)
                    screen.blit(
                        text,
                        (
                            self.video_rect.centerx - text.get_width() // 2,
                            self.video_rect.centery - text.get_height() // 2,
                        ),
                    )

            # Текст инструкции
            instruction_y = 30

            if self.play_count == 0:
                # Первый показ - Яна называет эмоцию
                instruction = font.render(emotion["text"], True, BLACK)
                screen.blit(
                    instruction,
                    (WIDTH // 2 - instruction.get_width() // 2, instruction_y),
                )

                # Кнопка для начала воспроизведения
                if not self.video_player.is_playing():
                    pygame.draw.rect(screen, GREEN, self.recognize_button)
                    start_text = font.render("Начать просмотр", True, WHITE)
                    screen.blit(
                        start_text,
                        (
                            self.recognize_button.centerx - start_text.get_width() // 2,
                            self.recognize_button.centery
                            - start_text.get_height() // 2,
                        ),
                    )

            elif self.play_count == 1:
                # После первого показа - инструкция для второго показа
                if not self.video_player.is_playing():
                    instruction = font.render(
                        "Смотри внимательно, сейчас покажем еще раз", True, BLACK
                    )
                    screen.blit(
                        instruction,
                        (WIDTH // 2 - instruction.get_width() // 2, instruction_y),
                    )

                    # Кнопка для второго показа
                    pygame.draw.rect(screen, BLUE, self.recognize_button)
                    second_text = font.render("Показать еще раз", True, WHITE)
                    screen.blit(
                        second_text,
                        (
                            self.recognize_button.centerx
                            - second_text.get_width() // 2,
                            self.recognize_button.centery
                            - second_text.get_height() // 2,
                        ),
                    )

            elif self.play_count == 2:
                # После второго показа - пользователь должен назвать
                instruction = font.render("Назови эту эмоцию", True, BLACK)
                screen.blit(
                    instruction,
                    (WIDTH // 2 - instruction.get_width() // 2, instruction_y),
                )

                # Подсказка с ключевыми словами
                hint_text = small_font.render(
                    f"Подсказка: {', '.join(emotion['keywords'])}",
                    True,
                    (100, 100, 100),
                )
                screen.blit(
                    hint_text,
                    (WIDTH // 2 - hint_text.get_width() // 2, instruction_y + 40),
                )

                # Статус распознавания речи
                if self.recognizing_speech:
                    status = font.render("Слушаю... говорите сейчас", True, BLUE)
                    screen.blit(
                        status,
                        (WIDTH // 2 - status.get_width() // 2, instruction_y + 70),
                    )

                    # Анимация прослушивания
                    dots = "." * (int(time.time() * 2) % 4)
                    listening_text = font.render(f"Прослушивание{dots}", True, BLUE)
                    screen.blit(
                        listening_text,
                        (
                            WIDTH // 2 - listening_text.get_width() // 2,
                            instruction_y + 100,
                        ),
                    )

                elif self.recognition_result and not self.voice_answer:
                    # Показываем результат распознавания
                    result_text = font.render(self.recognition_result, True, BLUE)
                    screen.blit(
                        result_text,
                        (WIDTH // 2 - result_text.get_width() // 2, instruction_y + 70),
                    )

                # Кнопка распознавания речи
                if not self.recognizing_speech and not self.voice_answer:
                    pygame.draw.rect(screen, BUTTON_COLOR, self.recognize_button)
                    recognize_text = font.render("Говорить", True, WHITE)
                    screen.blit(
                        recognize_text,
                        (
                            self.recognize_button.centerx
                            - recognize_text.get_width() // 2,
                            self.recognize_button.centery
                            - recognize_text.get_height() // 2,
                        ),
                    )

                # Результат распознавания
                if self.voice_answer:
                    color = GREEN if self.check_answer(self.voice_answer) else RED
                    result = font.render(
                        f"Вы сказали: {self.voice_answer}", True, color
                    )
                    screen.blit(
                        result,
                        (WIDTH // 2 - result.get_width() // 2, instruction_y + 70),
                    )

                    # Сообщение о правильности
                    if self.check_answer(self.voice_answer):
                        message = font.render("Правильно! Молодец!", True, GREEN)
                    else:
                        message = font.render("Попробуйте еще раз", True, RED)
                    screen.blit(
                        message,
                        (WIDTH // 2 - message.get_width() // 2, instruction_y + 100),
                    )

                # Кнопка "Далее" после ответа
                if self.voice_answer:
                    pygame.draw.rect(screen, BUTTON_COLOR, self.next_button)
                    next_text = font.render("Далее", True, WHITE)
                    screen.blit(
                        next_text,
                        (
                            self.next_button.centerx - next_text.get_width() // 2,
                            self.next_button.centery - next_text.get_height() // 2,
                        ),
                    )

                # Кнопка "Пропустить"
                if not self.voice_answer:
                    pygame.draw.rect(screen, ORANGE, self.skip_button)
                    skip_text = font.render("Пропустить", True, WHITE)
                    screen.blit(
                        skip_text,
                        (
                            self.skip_button.centerx - skip_text.get_width() // 2,
                            self.skip_button.centery - skip_text.get_height() // 2,
                        ),
                    )
        else:
            # Игра завершена
            congrats = font.render("Молодец! Ты отлично справился!", True, BLACK)
            screen.blit(
                congrats, (WIDTH // 2 - congrats.get_width() // 2, HEIGHT // 2 - 50)
            )

            # Анимация аплодисментов
            applause = font.render("Аплодисменты!", True, GREEN)
            screen.blit(
                applause, (WIDTH // 2 - applause.get_width() // 2, HEIGHT // 2 + 20)
            )

            # Инструкция для продолжения
            continue_text = font.render(
                "Нажмите любую кнопку для продолжения", True, BLUE
            )
            screen.blit(
                continue_text,
                (WIDTH // 2 - continue_text.get_width() // 2, HEIGHT // 2 + 80),
            )

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            if not self.game_completed:
                emotion = self.emotions[self.current_emotion]

                if self.play_count == 0 and not self.video_player.is_playing():
                    # Кнопка "Начать просмотр" для первого показа
                    if self.recognize_button.collidepoint(event.pos):
                        if self.play_video():
                            self.play_count = 1

                elif self.play_count == 1 and not self.video_player.is_playing():
                    # Кнопка "Показать еще раз" для второго показа
                    if self.recognize_button.collidepoint(event.pos):
                        if self.play_video():
                            self.play_count = 2

                elif self.play_count == 2:
                    # Кнопка "Говорить" для распознавания речи
                    if (
                        self.recognize_button.collidepoint(event.pos)
                        and not self.recognizing_speech
                        and not self.voice_answer
                    ):
                        self.start_speech_recognition()

                    # Кнопка "Пропустить"
                    if (
                        self.skip_button.collidepoint(event.pos)
                        and not self.voice_answer
                    ):
                        self.voice_answer = "пропущено"

                    # Кнопка "Далее" после ответа
                    if self.next_button.collidepoint(event.pos) and self.voice_answer:
                        self.next_emotion()

        elif event.type == KEYDOWN:
            if self.game_completed:
                return False
            elif (
                self.play_count == 2
                and not self.recognizing_speech
                and not self.voice_answer
            ):
                # Быстрая активация распознавания по пробелу
                if event.key == K_SPACE:
                    self.start_speech_recognition()

        return True

    def update(self):
        # Обновление состояния игры
        pass

    def next_emotion(self):
        self.stop_video()
        self.current_emotion += 1
        self.play_count = 0
        self.voice_answer = ""
        self.recognizing_speech = False
        self.recognition_result = None

        if self.current_emotion >= len(self.emotions):
            self.game_completed = True

    def run(self):
        clock = pygame.time.Clock()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                else:
                    if not self.handle_event(event):
                        running = False

            self.update()
            self.draw(screen)
            pygame.display.flip()
            clock.tick(60)

        self.stop_video()
        return True

class StopGame:
    def __init__(self):
        self.current_round = 0
        self.rounds = [self.round1, self.round2, self.round3]
        self.success = False
        self.fail = False
        self.message_lines = []
        self.round_started = False
        self.round_finished = False
        self.end = True
        # Загрузка изображений
        self.load_images()
        
    def load_images(self):
        """Загружает изображения персонажей"""
        try:
            
            # Альтернативно, можно загружать из файлов:
            self.boy_img = pygame.image.load('boy.png')
            self.woman_img = pygame.image.load('woman.png')
            self.grandma_img = pygame.image.load('grandma.png')
            
            # Масштабируем изображения если нужно
            self.boy_img = pygame.transform.scale(self.boy_img, (80, 110))
            self.woman_img = pygame.transform.scale(self.woman_img, (80, 110))
            self.grandma_img = pygame.transform.scale(self.grandma_img, (70, 90))
            
        except pygame.error as e:
            print(f"Ошибка загрузки изображений: {e}")
            print("Создаем простые фигуры вместо изображений")
            
            # Создаем простые фигуры как запасной вариант
            self.boy_img = pygame.Surface((40, 60), pygame.SRCALPHA)
            pygame.draw.rect(self.boy_img, RED, (5, 15, 30, 45))
            pygame.draw.circle(self.boy_img, (255, 200, 150), (20, 10), 8)
            
            self.woman_img = pygame.Surface((50, 75), pygame.SRCALPHA)
            pygame.draw.rect(self.woman_img, GREEN, (5, 15, 40, 55))
            pygame.draw.circle(self.woman_img, (255, 200, 150), (25, 10), 10)
            pygame.draw.rect(self.woman_img, YELLOW, (10, 70, 12, 18))
            pygame.draw.rect(self.woman_img, (255, 0, 255), (30, 70, 12, 18))
            
            self.grandma_img = pygame.Surface((45, 70), pygame.SRCALPHA)
            pygame.draw.rect(self.grandma_img, BLUE, (5, 15, 35, 50))
            pygame.draw.circle(self.grandma_img, (200, 150, 100), (22, 10), 9)
        
    def setup_round(self):
        self.success = False
        self.fail = False
        self.round_started = False
        self.round_finished = False
        self.message_lines = []
        
        if self.current_round == 0:
            self.message_lines = self.split_text("Маленький мальчик идет по доске. Нажми на экран, когда он будет подходить к концу, чтобы он не упал.")
            self.boy_x = 100
            self.boy_y = 340
            self.board_length = 600
            self.board_y = 450
            self.boy_speed = 2
            self.boy_width = 40
            self.boy_height = 60
            self.target_stop_min = self.board_length - 100
            self.target_stop_max = self.board_length - 20
            
        elif self.current_round == 1:
            self.message_lines = self.split_text("Проведи женщину с пакетами по лестнице. Нажми на экран, чтобы остановить ее перед обрывом.")
            self.woman_x = 100
            self.woman_y = 300  # Начальная позиция у подножия лестницы
            self.stairs_length = 500  # Длина лестницы
            self.platform_length = 100  # Длина плоской площадки перед обрывом
            self.total_length = self.stairs_length + self.platform_length  # Общая длина
            self.stairs_start_x = 50  # Начало лестницы
            self.stairs_start_y = 400  # Уровень земли
            self.stair_height = 10  # Высота ступеньки
            self.stair_width = 30  # Ширина ступеньки
            self.num_stairs = self.stairs_length // self.stair_width  # Количество ступенек
            self.woman_speed = 1.5
            self.woman_width = 50
            self.woman_height = 120
            # Зона успеха - на плоской площадке перед обрывом
            self.target_stop_min = self.stairs_length + 20
            self.target_stop_max = self.stairs_length + self.platform_length - 30
            
        elif self.current_round == 2:
            self.message_lines = self.split_text("Проведи бабушку через дорогу. Нажми на экран, когда загорится зеленый свет.")
            self.grandma_x = 100
            self.grandma_y = 380
            self.road_length = 600
            self.road_y = 450
            self.grandma_speed = 1
            self.grandma_width = 45
            self.grandma_height = 65
            self.traffic_light_state = "red"
            self.traffic_light_timer = 0
            self.traffic_light_change_time = random.randint(100, 200)
            self.grandma_moving = False
    
    def split_text(self, text, max_width=700):
        """Разделяет текст на строки, чтобы он помещался на экране"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_width = font.size(test_line)[0]
            
            if test_width <= max_width:
                current_line.append(word)
            else:
                lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
            
        return lines
    
    def round1(self):
        # Рисуем доску
        pygame.draw.rect(screen, BROWN, (50, self.board_y, self.board_length, 20))
        pygame.draw.rect(screen, BLACK, (50, self.board_y, self.board_length, 20), 2)
        
        # Рисуем зону успеха
        pygame.draw.rect(screen, (200, 255, 200, 100), (50 + self.target_stop_min, self.board_y - 10, 
                                                       self.target_stop_max - self.target_stop_min, 30), 1)
        
        # Рисуем обрыв
        pygame.draw.rect(screen, BLUE, (50 + self.board_length, self.board_y, 100, 20))
        
        # Рисуем мальчика
        screen.blit(self.boy_img, (self.boy_x, self.boy_y))
        
        # Двигаем мальчика
        if self.round_started and not self.round_finished:
            self.boy_x += self.boy_speed
            
        # Проверяем, не упал ли мальчик
        if self.boy_x > 50 + self.board_length:
            self.fail = True
            self.round_finished = True
            self.message_lines = self.split_text("Мальчик упал! Нажми 'Попробовать снова'.")
            
        # Проверяем успешную остановку
        if self.round_finished and self.success:
            self.message_lines = self.split_text("Отлично! Ты спас мальчика от падения.")
            
    def round2(self):
        # Рисуем землю перед лестницей
        pygame.draw.rect(screen, (34, 139, 34), (0, self.stairs_start_y, self.stairs_start_x, 50))
        
        # Рисуем лестницу с подъемом
        for i in range(self.num_stairs):
            stair_x = self.stairs_start_x + i * self.stair_width
            stair_y = self.stairs_start_y - i * self.stair_height
            pygame.draw.rect(screen, LIGHT_BROWN, (stair_x, stair_y, self.stair_width, self.stair_height))
            pygame.draw.rect(screen, BLACK, (stair_x, stair_y, self.stair_width, self.stair_height), 1)
        
        # Рисуем плоскую площадку после лестницы
        platform_x = self.stairs_start_x + self.stairs_length
        platform_y = self.stairs_start_y - (self.num_stairs - 1) * self.stair_height
        pygame.draw.rect(screen, BROWN, (platform_x, platform_y, self.platform_length, 20))
        pygame.draw.rect(screen, BLACK, (platform_x, platform_y, self.platform_length, 20), 1)
        
        # Рисуем обрыв после площадки
        cliff_x = platform_x + self.platform_length
        pygame.draw.rect(screen, BLUE, (cliff_x, platform_y, 100, 20))
        
        # Рисуем зону успеха на площадке
        pygame.draw.rect(screen, (200, 255, 200, 100), (platform_x + (self.target_stop_min - self.stairs_length), 
                                                       platform_y - 10, 
                                                       self.target_stop_max - self.target_stop_min, 30), 1)
        
        # Вычисляем позицию женщины на лестнице
        if self.woman_x < self.stairs_start_x + self.stairs_length:
            # Поднимаемся по лестнице
            stair_index = min(int((self.woman_x - self.stairs_start_x) / self.stair_width), self.num_stairs - 1)
            woman_y = self.stairs_start_y - stair_index * self.stair_height - self.woman_height + 10
        else:
            # На плоской площадке
            woman_y = platform_y - self.woman_height + 10
        
        # Рисуем женщину
        screen.blit(self.woman_img, (self.woman_x, woman_y))
        
        # Двигаем женщину
        if self.round_started and not self.round_finished:
            self.woman_x += self.woman_speed
            
        # Проверяем, не упала ли женщина
        if self.woman_x > platform_x + self.platform_length:
            self.fail = True
            self.round_finished = True
            self.message_lines = self.split_text("Женщина упала с обрыва! Нажми 'Попробовать снова'.")
            
        # Проверяем успешную остановку
        if self.round_finished and self.success:
            self.message_lines = self.split_text("Отлично! Ты остановил женщину вовремя перед обрывом!")
    
    def round3(self):
        # Рисуем дорогу
        pygame.draw.rect(screen, GRAY, (50, self.road_y, self.road_length, 50))
        
        # Рисуем зебру
        for i in range(0, self.road_length, 40):
            pygame.draw.rect(screen, WHITE, (50 + i, self.road_y, 20, 50))
        
        # Рисуем светофор с тремя сигналами
        pygame.draw.rect(screen, BLACK, (WIDTH - 100, 80, 40, 120))
        
        # Рисуем сигналы светофора
        if self.traffic_light_state == "red":
            pygame.draw.circle(screen, RED, (WIDTH - 80, 95), 12)
            pygame.draw.circle(screen, (50, 50, 50), (WIDTH - 80, 140), 12)
            pygame.draw.circle(screen, (50, 50, 50), (WIDTH - 80, 185), 12)
        elif self.traffic_light_state == "yellow":
            pygame.draw.circle(screen, (50, 50, 50), (WIDTH - 80, 95), 12)
            pygame.draw.circle(screen, YELLOW, (WIDTH - 80, 140), 12)
            pygame.draw.circle(screen, (50, 50, 50), (WIDTH - 80, 185), 12)
        else:  # green
            pygame.draw.circle(screen, (50, 50, 50), (WIDTH - 80, 95), 12)
            pygame.draw.circle(screen, (50, 50, 50), (WIDTH - 80, 140), 12)
            pygame.draw.circle(screen, GREEN, (WIDTH - 80, 185), 12)
        
        # Меняем состояние светофора
        if self.round_started and not self.round_finished:
            self.traffic_light_timer += 1
            if self.traffic_light_timer >= self.traffic_light_change_time:
                if self.traffic_light_state == "red":
                    self.traffic_light_state = "yellow"
                    self.traffic_light_change_time = 30
                elif self.traffic_light_state == "yellow":
                    if self.traffic_light_change_time == 30:
                        self.traffic_light_state = "green"
                        self.traffic_light_change_time = random.randint(600, 700)
                    else:
                        self.traffic_light_state = "red"
                        self.traffic_light_change_time = random.randint(100, 200)
                else:
                    self.traffic_light_state = "yellow"
                    self.traffic_light_change_time = 30
                
                self.traffic_light_timer = 0
        
        # Рисуем бабушку
        screen.blit(self.grandma_img, (self.grandma_x, self.grandma_y))
        
        # Двигаем бабушку только если начали движение и горит зеленый
        if self.round_started and not self.round_finished and self.grandma_moving and self.traffic_light_state == "green":
            self.grandma_x += self.grandma_speed
            
        # Проверяем, не дошла ли бабушка до конца
        if self.grandma_x > 50 + self.road_length:
            self.success = True
            self.round_finished = True
            self.message_lines = self.split_text("Бабушка успешно перешла дорогу!")
            
        # Проверяем, не начал ли движение на красный
        if self.round_started and not self.round_finished and self.grandma_moving and self.traffic_light_state != "green":
            self.fail = True
            self.round_finished = True
            self.message_lines = self.split_text("Бабушка пошла не на зеленый свет! Нажми 'Попробовать снова'.")
    
    def draw(self):
        screen.fill(WHITE)
        
        # Рисуем небо
        pygame.draw.rect(screen, (135, 206, 235), (0, 0, WIDTH, 300))
        
        # Рисуем текущий раунд
        self.rounds[self.current_round]()
        
        # Отображаем сообщение
        y_offset = 30
        for line in self.message_lines:
            message_text = font.render(line, True, BLACK)
            screen.blit(message_text, (WIDTH // 2 - message_text.get_width() // 2, y_offset))
            y_offset += 30
        
        # Отображаем номер раунда
        round_text = font.render(f"Раунд {self.current_round + 1}/3", True, BLACK)
        screen.blit(round_text, (20, 20))
        
        # Кнопка "Начать" или "Попробовать снова"
        if not self.round_started or (self.round_finished and self.fail):
            button_text = "Начать" if not self.round_finished else "Попробовать снова"
            button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 40)
            pygame.draw.rect(screen, GREEN, button_rect)
            start_text = font.render(button_text, True, WHITE)
            screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, HEIGHT - 70))
        
        # Кнопка "Следующий раунд" при успехе
        if self.round_finished and self.success and self.current_round < 2:
            button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 40)
            pygame.draw.rect(screen, BLUE, button_rect)
            next_text = font.render("Следующий раунд", True, WHITE)
            screen.blit(next_text, (WIDTH // 2 - next_text.get_width() // 2, HEIGHT - 70))
        
        # Кнопка "Завершить игру" после последнего раунда
        if self.round_finished and self.success and self.current_round == 2:
            button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 40)
            pygame.draw.rect(screen, BLUE, button_rect)
            finish_text = font.render("Завершить игру", True, WHITE)
            screen.blit(finish_text, (WIDTH // 2 - finish_text.get_width() // 2, HEIGHT - 70))
        
        # Если раунд завершен, показываем результат
        if self.round_finished:
            result_text = font.render("Успех!" if self.success else "Неудача!", 
                                    True, GREEN if self.success else RED)
            screen.blit(result_text, (WIDTH // 2 - result_text.get_width() // 2, 20))
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Нажатие на кнопку "Начать"/"Попробовать снова"
            if not self.round_started or (self.round_finished and self.fail):
                button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 40)
                if button_rect.collidepoint(event.pos):
                    self.setup_round()
                    self.round_started = True
                    return
            
            # Нажатие на кнопку "Следующий раунд"
            if self.round_finished and self.success and self.current_round < 2:
                button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 40)
                if button_rect.collidepoint(event.pos):
                    self.current_round += 1
                    self.setup_round()
                    return
            
            # Нажатие на кнопку "Завершить игру"
            if self.round_finished and self.success and self.current_round == 2:
                button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 40)
                if button_rect.collidepoint(event.pos):
                    self.end=False
            
            # Основное действие игры - нажатие для остановки
            if self.round_started and not self.round_finished:
                if self.current_round == 0:
                    if self.target_stop_min <= self.boy_x <= self.target_stop_max:
                        self.success = True
                    else:
                        self.fail = True
                    self.round_finished = True
                
                elif self.current_round == 1:
                    if self.target_stop_min <= self.woman_x <= self.target_stop_max:
                        self.success = True
                    else:
                        self.fail = True
                    self.round_finished = True
                
                elif self.current_round == 2:
                    if self.traffic_light_state == "green":
                        self.grandma_moving = True
                    else:
                        self.fail = True
                        self.round_finished = True
    
    def update(self):
        pass
    
    def run(self):
        self.setup_round()
        running = True
        
        while running and self.end:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_event(event)
            
            self.update()
            self.draw()
            pygame.display.flip()
            clock.tick(60)

class LineToHomeGame:
    def __init__(self):
        self.running = True
        self.current_state = "start"
        self.yana_position = [100, 300]
        self.home_position = [700, 300]
        self.line_points = []
        self.obstacles_cleared = True
        self.animation_timer = 0
        self.family_members = []
        self.gift_level = 0
        self.gift_unwrapped = False
        self.gift_box_img = pygame.Surface((100, 100))
        self.gift_box_img.fill(RED)
        pygame.draw.rect(self.gift_box_img, YELLOW, (10, 10, 80, 80), 3)
        
        # Загрузка семейного фото (заглушка если нет файла)
        self.family_photo = FAMILY_PHOTO if hasattr(FAMILY_PHOTO, 'get_width') else self.create_family_photo()
        
    def create_family_photo(self):
        """Создает заглушку для семейного фото"""
        surf = pygame.Surface((500, 350))
        surf.fill(LIGHT_BLUE)
        
        # Рисуем рамку фото
        pygame.draw.rect(surf, BROWN, (10, 10, 480, 330), 5)
        
        # Рисуем членов семьи
        pygame.draw.circle(surf, BLUE, (150, 150), 40)  # папа
        pygame.draw.circle(surf, PINK, (350, 150), 40)  # мама
        pygame.draw.circle(surf, YELLOW, (250, 250), 30)  # ребенок
        
        # Добавляем текст
        font = pygame.font.SysFont("Arial", 20)
        text = font.render("Семейное фото", True, BLACK)
        surf.blit(text, (200, 300))
        
        return surf
    
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                    pygame.quit()
                    sys.exit()
                
                if event.type == MOUSEBUTTONDOWN:
                    if self.current_state == "drawing_line":
                        self.line_points = [self.yana_position.copy()]
                    
                    elif self.current_state == "unpack_gift":
                        # Проверяем клик по подарку
                        gift_pos = [WIDTH//2, HEIGHT//2]
                        mouse_pos = pygame.mouse.get_pos()
                        
                        # Проверяем, кликнули ли на подарок
                        gift_rect = pygame.Rect(gift_pos[0]-60, gift_pos[1]-60, 120, 120)
                        if gift_rect.collidepoint(mouse_pos):
                            self.gift_level += 1
                            if self.gift_level > 3:
                                self.gift_level = 3
                                self.current_state = "game_complete"
                
                if event.type == MOUSEMOTION and event.buttons[0]:
                    if self.current_state == "drawing_line":
                        self.line_points.append(event.pos)
                        # Проверяем, достигли ли дома
                        if (abs(event.pos[0] - self.home_position[0]) < 50 and 
                            abs(event.pos[1] - self.home_position[1]) < 50):
                            self.current_state = "arrived_home"
                            self.animation_timer = 0
                
                if event.type == MOUSEBUTTONUP:
                    if self.current_state == "drawing_line" and len(self.line_points) > 1:
                        # Проверяем, достигли ли дома
                        last_point = self.line_points[-1]
                        if (abs(last_point[0] - self.home_position[0]) < 50 and 
                            abs(last_point[1] - self.home_position[1]) < 50):
                            self.current_state = "arrived_home"
                            self.animation_timer = 0
            
            self.update()
            self.draw()
            pygame.display.flip()
            clock.tick(60)
    
    def update(self):
        if self.current_state == "start":
            self.current_state = "yana_speaking"
        
        elif self.current_state == "yana_speaking":
            self.current_state = "drawing_line"
        
        elif self.current_state == "arrived_home":
            self.animation_timer += 1
            if self.animation_timer > 120:  # 2 секунды анимации
                self.current_state = "family_hug"
                self.animation_timer = 0
        
        elif self.current_state == "family_hug":
            self.animation_timer += 1
            if self.animation_timer > 180:
                self.current_state = "gift_time"
        
        elif self.current_state == "gift_time":
            self.animation_timer += 1
            if self.animation_timer > 120:
                self.current_state = "unpack_gift"
    
    def draw(self):
        screen.fill(WHITE)
        
        if self.current_state == "start":
            text = font.render("Довести линию до дома", True, BLACK)
            screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))
            
            start_text = font.render("Нажмите для начала", True, BLUE)
            screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, HEIGHT//2 + 50))
        
        elif self.current_state == "yana_speaking":
            # Рисуем Яну с изображением
            screen.blit(YANA_IMG, (self.yana_position[0] - 100, self.yana_position[1] - 100))
            
            text = font.render("Яна: препятствий не осталось, проведи меня пожалуйста", True, BLACK)
            screen.blit(text, (50, 100))
            
            # Рисуем дом с изображением
            screen.blit(HOUSE_IMG, (self.home_position[0] - 100, self.home_position[1] - 100))
        
        elif self.current_state == "drawing_line":
            # Рисуем Яну с изображением
            screen.blit(YANA_IMG, (self.yana_position[0] - 100, self.yana_position[1] - 100))
            
            # Рисуем дом с изображением
            screen.blit(HOUSE_IMG, (self.home_position[0] - 100, self.home_position[1] - 100))
            
            # Рисуем линию
            if len(self.line_points) > 1:
                pygame.draw.lines(screen, BLUE, False, self.line_points, 5)
                # Рисуем Яну в конце линии
        
        elif self.current_state == "arrived_home":
            # Анимация приближения к дому
            progress = min(1.0, self.animation_timer / 120.0)
            current_pos = [
                self.yana_position[0] + (self.home_position[0] - self.yana_position[0]) * progress,
                self.yana_position[1] + (self.home_position[1] - self.yana_position[1]) * progress
            ]
            
            # Рисуем Яну в текущей позиции
            screen.blit(YANA_IMG, (current_pos[0] - 100, current_pos[1] - 100))
            
            # Рисуем дом
            screen.blit(HOUSE_IMG, (self.home_position[0] - 100, self.home_position[1] - 100))
        
        elif self.current_state == "family_hug":
            # Рисуем семейное фото по центру
            screen.blit(self.family_photo, (WIDTH//2 - 250, HEIGHT//2 - 175))
            
            # Анимация объятий - увеличиваем фото
            hug_progress = min(1.0, self.animation_timer / 180.0)
            scale_factor = 1.0 + 0.2 * hug_progress
            
            # Текст "Семья"
            if self.animation_timer > 90:
                family_text = button_font.render("СЕМЬЯ", True, RED)
                screen.blit(family_text, (WIDTH//2 - family_text.get_width()//2, 50))
                
                # Яна говорит "Семья"
                if self.animation_timer > 120:
                    yana_text = font.render("Яна: Семья!", True, BLACK)
                    screen.blit(yana_text, (WIDTH//2 - yana_text.get_width()//2, HEIGHT - 100))
        
        elif self.current_state == "gift_time":
            # Яна говорит "Спасибо" и дарит подарок
            yana_text = font.render("Яна: Спасибо! Вот тебе подарок!", True, BLACK)
            screen.blit(yana_text, (WIDTH//2 - yana_text.get_width()//2, 100))
            
            # Рисуем подарок
            gift_pos = [WIDTH//2, HEIGHT//2]
            screen.blit(self.gift_box_img, (gift_pos[0]-50, gift_pos[1]-50))
            
            gift_text = small_font.render("🎁", True, BLACK)
            screen.blit(gift_text, (gift_pos[0]-10, gift_pos[1]-10))
        
        elif self.current_state == "unpack_gift":
            # Яна просит распаковать подарок
            yana_text = font.render("Яна: распакуй подарок 🎁", True, BLACK)
            screen.blit(yana_text, (WIDTH//2 - yana_text.get_width()//2, 100))
            
            # Рисуем подарок с возможностью распаковки
            gift_pos = [WIDTH//2, HEIGHT//2]
            
            if self.gift_level == 0:
                # Внешняя коробка
                pygame.draw.rect(screen, RED, (gift_pos[0]-60, gift_pos[1]-60, 120, 120))
                pygame.draw.rect(screen, YELLOW, (gift_pos[0]-50, gift_pos[1]-50, 100, 100), 3)
                instruction = small_font.render("Нажмите на подарок, чтобы открыть", True, BLACK)
                screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, gift_pos[1]+80))
            
            elif self.gift_level == 1:
                # Вторая коробка
                pygame.draw.rect(screen, BLUE, (gift_pos[0]-50, gift_pos[1]-50, 100, 100))
                pygame.draw.rect(screen, WHITE, (gift_pos[0]-40, gift_pos[1]-40, 80, 80), 3)
                instruction = small_font.render("Еще раз нажмите на подарок", True, BLACK)
                screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, gift_pos[1]+80))
            
            elif self.gift_level == 2:
                # Третья коробка
                pygame.draw.rect(screen, GREEN, (gift_pos[0]-40, gift_pos[1]-40, 80, 80))
                pygame.draw.rect(screen, ORANGE, (gift_pos[0]-30, gift_pos[1]-30, 60, 60), 3)
                instruction = small_font.render("Последний раз нажмите!", True, BLACK)
                screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, gift_pos[1]+80))
            
            else:
                # Финальный подарок
                pygame.draw.rect(screen, PINK, (gift_pos[0]-30, gift_pos[1]-30, 60, 60))
                final_text = font.render("УРА! 🎉", True, BLACK)
                screen.blit(final_text, (gift_pos[0]-40, gift_pos[1]-80))
        
        elif self.current_state == "game_complete":
            # Завершение игры
            screen.fill(LIGHT_BLUE)
            complete_text = button_font.render("Игра завершена! Спасибо за игру! 🎁", True, RED)
            screen.blit(complete_text, (WIDTH//2 - complete_text.get_width()//2, HEIGHT//2 - 50))
            
            # Показываем семейное фото
            screen.blit(self.family_photo, (WIDTH//2 - 250, HEIGHT//2 + 20))
            
            restart_text = font.render("Нажмите любую клавишу для выхода", True, BLACK)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT - 100))



# Основной цикл игры
def main():
    # Первая часть игры (ваш оригинальный код)
    # for i in range(4):
    #     screen.fill(WHITE)
    #     pygame.display.flip()
    #     pygame.time.wait(2000)

    #     if i == 0:
    #         game_loop(SQURE_IMG)
    #     elif i == 1:
    #         game_loop(CIRCLE_IMG)
    #     elif i == 2:
    #         game_loop(SUN_IMG)
    #     elif i == 3:
    #         game_loop(HOUSE_IMG)

    #     # Процент правильности
    #     accuracy = calculate_accuracy(points_left, i)
    #     screen.fill(WHITE)
    #     screen.blit(YANA_IMG, (WIDTH - 160, 0))
    #     draw_text(f"Ты выполнил {accuracy}% правильно!", 20)
    #     pygame.display.flip()
    #     pygame.time.wait(2000)

    #     # Сообщение поддержки
    #     screen.fill(WHITE)
    #     screen.blit(YANA_IMG, (WIDTH - 160, 0))
    #     pygame.display.flip()
    #     pygame.time.wait(2000)

    # # Вторая часть игры - с фигурками
    # shapes_game()

    # Третья часть - соединение людей и предметов
    person_item_game_loop()

    # Четвертая часть - игра с эмоциями
    emotions_game = EmotionsGame()
    if emotions_game.run():
        # Концовка с шариками и аплодисментами
        play_applause()
        show_balloons()

    water_game = WaterGlassGame()
    if water_game.run():
        # Концовка с шариками и аплодисментами
        play_applause()
        show_balloons()
    emotions_game = EmotionsGame2()
    emotions_game.run()
    stop_game = StopGame()
    stop_game.run()
    end_game = LineToHomeGame()
    end_game.run()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
