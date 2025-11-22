def generate_barcode(data, filename):
    import barcode
    from barcode.writer import ImageWriter

    # Создание штрих-кода
    code128 = barcode.get('code128', data, writer=ImageWriter())
    code128.save(filename)

if __name__ == "__main__":
    # Ввод данных от пользователя
    data = input("Введите данные для генерации штрих-кода: ")
    filename = input("Введите имя файла для сохранения штрих-кода (без расширения): ")
    
    # Генерация и сохранение штрих-кода
    generate_barcode(data, filename)