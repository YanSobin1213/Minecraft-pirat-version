from ursina import *
import os

app = Ursina()

# Проверяем наличие текстур
print("=" * 50)
print("ПРОВЕРКА ТЕКСТУР:")
print(f"Текущая директория: {os.getcwd()}")

textures_folder = 'textures'
if os.path.exists(textures_folder):
    print(f"Папка '{textures_folder}' найдена!")
    files = os.listdir(textures_folder)
    print(f"Файлы в папке: {files}")

    # Проверяем каждый файл
    for texture_file in ['grass.png', 'dirt.png', 'stone.png', 'wood.png', 'leaves.png']:
        path = os.path.join(textures_folder, texture_file)
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"✓ {texture_file} найден! (размер: {size} байт)")
        else:
            print(f"✗ {texture_file} НЕ НАЙДЕН!")
else:
    print(f"Папка '{textures_folder}' НЕ СУЩЕСТВУЕТ!")
    print("Создаю папку textures...")
    os.makedirs(textures_folder)
    print("Папка создана! Положите туда текстуры и перезапустите программу.")

print("=" * 50)


# Создаем тестовый блок
class TestBlock(Button):
    def __init__(self, position, texture_path):
        super().__init__(
            parent=scene,
            position=position,
            model='cube',
            texture=texture_path,
            color=color.white,
            scale=1,
            collider='box'
        )


# Создаем несколько блоков для теста
y_pos = 0
for x in range(-3, 4):
    # Пробуем загрузить текстуру
    texture_path = 'textures/grass.png' if os.path.exists('textures/grass.png') else 'white_cube'

    block = TestBlock(position=(x, y_pos, 0), texture_path=texture_path)
    print(f"Блок на позиции {x} использует текстуру: {texture_path}")

# Добавляем информационный текст
info = Text(text='Если видите серые блоки - текстуры не загружены\nЕсли блоки цветные - текстуры работают!',
            position=(0, 0.4), origin=(0, 0), scale=1.5)

# Камера для обзора
EditorCamera()  # Позволяет вращать камеру правой кнопкой мыши

print("Управление: ПКМ - вращать камеру, ЛКМ по блоку - удалить")
app.run()