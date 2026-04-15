from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import os
from PIL import Image

# ===== СОЗДАНИЕ ТЕКСТУР =====
textures_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd(),
                            'textures')
if not os.path.exists(textures_dir):
    os.makedirs(textures_dir)


# Функция создания текстуры
def create_texture(name, color1, color2):
    path = os.path.join(textures_dir, f'{name}.png')
    if not os.path.exists(path):
        img = Image.new('RGB', (64, 64))
        pixels = img.load()
        for i in range(64):
            for j in range(64):
                if (i // 8) % 2 == (j // 8) % 2:
                    pixels[i, j] = color1
                else:
                    pixels[i, j] = color2
        img.save(path)
    return path


# Создаем текстуры для разных блоков
grass_path = create_texture('grass', (0, 200, 0), (0, 150, 0))
dirt_path = create_texture('dirt', (139, 90, 43), (101, 67, 33))
stone_path = create_texture('stone', (160, 160, 160), (128, 128, 128))
wood_path = create_texture('wood', (139, 90, 43), (101, 67, 33))
leaves_path = create_texture('leaves', (34, 139, 34), (0, 100, 0))

# Загружаем текстуры
try:
    grass_texture = Texture(grass_path)
    dirt_texture = Texture(dirt_path)
    stone_texture = Texture(stone_path)
    wood_texture = Texture(wood_path)
    leaves_texture = Texture(leaves_path)
    print("Все текстуры загружены!")
except:
    grass_texture = dirt_texture = stone_texture = wood_texture = leaves_texture = None
    print("Ошибка загрузки текстур, буду использовать цвета")


# ===== ТИПЫ БЛОКОВ =====
class BlockType:
    GRASS = 0
    DIRT = 1
    STONE = 2
    WOOD = 3
    LEAVES = 4


block_names = {
    BlockType.GRASS: "Trava",
    BlockType.DIRT: "Zemlya",
    BlockType.STONE: "Kamen",
    BlockType.WOOD: "Derevo",
    BlockType.LEAVES: "Listva"
}

block_textures = {
    BlockType.GRASS: grass_texture,
    BlockType.DIRT: dirt_texture,
    BlockType.STONE: stone_texture,
    BlockType.WOOD: wood_texture,
    BlockType.LEAVES: leaves_texture,
}

block_colors = {
    BlockType.GRASS: color.rgb(87, 149, 52),
    BlockType.DIRT: color.rgb(101, 67, 33),
    BlockType.STONE: color.rgb(128, 128, 128),
    BlockType.WOOD: color.rgb(139, 90, 43),
    BlockType.LEAVES: color.rgb(34, 139, 34),
}


# ===== КЛАСС БЛОКА =====
class Block(Button):
    def __init__(self, position, block_type=BlockType.GRASS):
        self.block_type = block_type
        texture = block_textures.get(block_type)

        if texture:
            super().__init__(
                parent=scene,
                position=position,
                model='cube',
                texture=texture,
                color=color.white,
                scale=1,
                highlight_color=color.lime,
                origin_y=0,
                collider='box'
            )
        else:
            super().__init__(
                parent=scene,
                position=position,
                model='cube',
                color=block_colors.get(block_type, color.white),
                scale=1,
                highlight_color=color.lime,
                origin_y=0,
                collider='box'
            )

    def input(self, key):
        if self.hovered:
            if key == 'left mouse down':
                destroy(self)
            if key == 'right mouse down':
                new_pos = self.position + mouse.normal
                # Проверяем, нет ли уже блока
                block_exists = False
                for entity in scene.entities:
                    if isinstance(entity, Block) and entity.position == new_pos:
                        block_exists = True
                        break
                if not block_exists:
                    Block(position=new_pos, block_type=current_block)


# ===== ИНВЕНТАРЬ =====
class Inventory:
    def __init__(self):
        self.items = [
            {"type": BlockType.GRASS, "name": "Trava", "color": color.rgb(87, 149, 52)},
            {"type": BlockType.DIRT, "name": "Zemlya", "color": color.rgb(101, 67, 33)},
            {"type": BlockType.STONE, "name": "Kamen", "color": color.rgb(128, 128, 128)},
            {"type": BlockType.WOOD, "name": "Derevo", "color": color.rgb(139, 90, 43)},
            {"type": BlockType.LEAVES, "name": "Listva", "color": color.rgb(34, 139, 34)},
        ]
        self.selected_slot = 0
        self.slot_entities = []
        self.create_inventory_ui()

    def create_inventory_ui(self):
        """Создает UI инвентаря внизу экрана"""
        # Фон инвентаря
        self.inventory_bg = Entity(
            parent=camera.ui,
            model='quad',
            color=color.rgba(0, 0, 0, 0.7),
            scale=(0.8, 0.1),
            position=(0, -0.4),
            z=-1
        )

        # Слоты инвентаря
        slot_width = 0.08
        slot_height = 0.08
        start_x = -0.35

        for i, item in enumerate(self.items):
            # Фон слота
            slot_bg = Entity(
                parent=camera.ui,
                model='quad',
                color=color.rgba(50, 50, 50, 0.8),
                scale=(slot_width, slot_height),
                position=(start_x + i * 0.09, -0.4),
                z=-0.9
            )

            # Цветной квадрат вместо иконки
            icon = Entity(
                parent=camera.ui,
                model='quad',
                color=item['color'],
                scale=(0.05, 0.05),
                position=(start_x + i * 0.09, -0.4),
                z=-0.8
            )

            # Номер слота
            number = Text(
                text=str(i + 1),
                parent=camera.ui,
                scale=0.8,
                position=(start_x + i * 0.09 - 0.03, -0.44),
                color=color.white,
                z=-0.8
            )

            self.slot_entities.append({
                'bg': slot_bg,
                'icon': icon,
                'number': number,
                'type': item['type']
            })

        # Выделение выбранного слота
        self.selection_frame = Entity(
            parent=camera.ui,
            model='quad',
            color=color.gold,
            scale=(slot_width + 0.01, slot_height + 0.01),
            position=(start_x + self.selected_slot * 0.09, -0.4),
            z=-1.1
        )

        # Текст с названием выбранного блока
        self.selected_text = Text(
            text=f"Selected: {block_names[self.items[self.selected_slot]['type']]}",
            parent=camera.ui,
            position=(0, -0.32),
            scale=1.2,
            color=color.white,
            background=True,
            z=-0.8
        )

    def select_slot(self, slot):
        """Выбирает слот инвентаря"""
        if 0 <= slot < len(self.items):
            self.selected_slot = slot
            # Обновляем позицию рамки
            start_x = -0.35
            slot_width = 0.08
            self.selection_frame.position = (start_x + slot * 0.09, -0.4)
            # Обновляем текст
            self.selected_text.text = f"Selected: {block_names[self.items[slot]['type']]}"

    def next_slot(self):
        """Следующий слот"""
        self.select_slot((self.selected_slot + 1) % len(self.items))

    def previous_slot(self):
        """Предыдущий слот"""
        self.select_slot((self.selected_slot - 1) % len(self.items))

    def get_current_block_type(self):
        """Возвращает тип текущего выбранного блока"""
        return self.items[self.selected_slot]['type']


# ===== СОЗДАНИЕ ПЛАТФОРМЫ =====
app = Ursina()

# Настройки окна
window.title = 'Minecraft Clone with Inventory'
window.size = (1280, 720)
window.fullscreen = False
window.exit_button.visible = True
window.cursor = True

# Небо и туман
Sky(color=color.azure)
scene.fog_color = color.azure
scene.fog_density = 0.02

# Освещение
DirectionalLight().shadow_map_resolution = (1024, 1024)
AmbientLight(color=color.rgba(100, 100, 100, 0.5))

# Создаем инвентарь
inventory = Inventory()
current_block = inventory.get_current_block_type()

# Создаем платформу 16x16
print("Создаю платформу 16x16...")
platform_size = 16
block_height = 0

for x in range(-platform_size // 2, platform_size // 2):
    for z in range(-platform_size // 2, platform_size // 2):
        Block(position=(x, block_height, z), block_type=BlockType.GRASS)

print(f"Создано {platform_size * platform_size} блоков")

# Создаем игрока
player = FirstPersonController()
player.speed = 10
player.jump_height = 2
player.position = (0, 2, 0)

# Информация на экране
info_text = Text(
    text='',
    position=(-0.85, 0.45),
    scale=1.2,
    color=color.white,
    background=True,
    z=-0.8
)

# Для отслеживания колесика мыши
scroll_value = 0


def input(key):
    """Обработка нажатий клавиш"""
    global scroll_value, current_block

    # Смена слота цифрами 1-5
    for i in range(5):
        if key == str(i + 1):
            inventory.select_slot(i)
            current_block = inventory.get_current_block_type()

    # Обработка колесика мыши
    if key == 'scroll up':
        inventory.previous_slot()
        current_block = inventory.get_current_block_type()
    elif key == 'scroll down':
        inventory.next_slot()
        current_block = inventory.get_current_block_type()


# FPS счетчик
frame_count = 0
last_time = time.time()


def update():
    global current_block, frame_count, last_time

    frame_count += 1

    # Обновляем текущий выбранный блок
    current_block = inventory.get_current_block_type()

    # Обновляем FPS
    current_time = time.time()
    if current_time - last_time >= 1:
        fps = frame_count
        frame_count = 0
        last_time = current_time

        block_count = len([e for e in scene.entities if isinstance(e, Block)])
        info_text.text = f'FPS: {fps}\nBlocks: {block_count}\nPos: ({int(player.x)}, {int(player.z)})'


# ===== ЗАПУСК =====
print("\n" + "=" * 50)
print("UPRAVLENIE:")
print("WASD - dvizhenie")
print("Mysh - osmotr")
print("LKM - razrushit blok")
print("PKM - postroit blok")
print("1-5 ili kolesiko myshi - vibor bloka")
print("=" * 50 + "\n")

app.run()