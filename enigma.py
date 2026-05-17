"""
Простая симуляция шифровальной машины Энигма
для школьного проекта.

Принцип работы:
1. Есть несколько роторов (колёс) с перемешанным алфавитом
2. При нажатии клавиши ток проходит через роторы, отражается
   от рефлектора и возвращается обратным путём
3. После каждого нажатия роторы поворачиваются, меняя шифр
4. Главная фишка: процесс симметричен (шифрование = расшифрование)
   при одинаковых начальных настройках
"""


class Rotor:
    def __init__(self, wiring, notch_position):
        # wiring — 26 букв, задающих подстановку (A -> wiring[0] и т.д.)
        # notch_position — позиция зацепления для сдвига следующего ротора
        self.wiring = wiring
        self.notch = notch_position
        self.position = 0
        self.ring_setting = 0

    def set_position(self, letter):
        self.position = ord(letter.upper()) - ord('A')

    def set_ring_setting(self, letter):
        self.ring_setting = ord(letter.upper()) - ord('A')

    def rotate(self):
        self.position = (self.position + 1) % 26
        return self.position == self.notch

    def encrypt_forward(self, letter):
        shift = (self.position - self.ring_setting) % 26
        input_index = (ord(letter) - ord('A') + shift) % 26
        output_letter = self.wiring[input_index]
        output_index = (ord(output_letter) - ord('A') - shift) % 26
        return chr(output_index + ord('A'))

    def encrypt_backward(self, letter):
        shift = (self.position - self.ring_setting) % 26
        input_index = (ord(letter) - ord('A') + shift) % 26
        letter_in_wiring = chr(input_index + ord('A'))
        output_index = self.wiring.index(letter_in_wiring)
        output_index = (output_index - shift) % 26
        return chr(output_index + ord('A'))


class Reflector:
    def __init__(self, wiring):
        self.wiring = wiring

    def reflect(self, letter):
        return self.wiring[ord(letter) - ord('A')]


class Plugboard:
    def __init__(self, connections):
        self.mapping = {}
        if connections:
            pairs = connections.upper().split()
            for pair in pairs:
                if len(pair) == 2:
                    a, b = pair[0], pair[1]
                    self.mapping[a] = b
                    self.mapping[b] = a

    def swap(self, letter):
        return self.mapping.get(letter, letter)


class Enigma:
    def __init__(self):
        # Три ротора с самой простой проводкой (упрощённые)
        self.rotors = [
            Rotor("EKMFLGDQVZNTOWYHXUSPAIBRCJ", 17),
            Rotor("AJDKSIRUXBLHWTMCQGZNPYFVOE", 5),
            Rotor("BDFHJLCPRTXVZNYEIWGAKMUSQO", 22),
        ]
        self.reflector = Reflector("YRUHQSLDPXNGOKMIEBFZCWVJAT")
        self.plugboard = Plugboard("")

    def set_rotor_positions(self, positions):
        for rotor, pos in zip(self.rotors, positions):
            rotor.set_position(pos)

    def set_ring_settings(self, rings):
        for rotor, ring in zip(self.rotors, rings):
            rotor.set_ring_setting(ring)

    def set_plugboard(self, connections):
        self.plugboard = Plugboard(connections)

    def step_rotors(self):
        # Логика двойного шага: если средний на зацеплении — крутим и его, и левый
        if self.rotors[1].position == self.rotors[1].notch:
            self.rotors[1].rotate()
            self.rotors[0].rotate()
        elif self.rotors[2].position == self.rotors[2].notch:
            self.rotors[1].rotate()

        self.rotors[2].rotate()

    def encrypt_letter(self, letter):
        if not letter.isalpha():
            return letter

        letter = letter.upper()
        self.step_rotors()

        # Прямой проход: панель -> роторы (справа налево) -> рефлектор
        letter = self.plugboard.swap(letter)
        for rotor in reversed(self.rotors):
            letter = rotor.encrypt_forward(letter)
        letter = self.reflector.reflect(letter)

        # Обратный проход: роторы (слева направо) -> панель
        for rotor in self.rotors:
            letter = rotor.encrypt_backward(letter)
        letter = self.plugboard.swap(letter)

        return letter

    def process_message(self, message):
        result = []
        for char in message:
            if char.isalpha():
                result.append(self.encrypt_letter(char))
            else:
                result.append(char)
        return ''.join(result)


def main():
    enigma = Enigma()

    print("Введите настройки машины:")
    print("-" * 30)

    while True:
        rotor_pos = input("Позиции роторов (3 буквы, например ABC): ").upper()
        if len(rotor_pos) == 3 and rotor_pos.isalpha():
            break
        print("Надо ровно 3 буквы, давай по новой.")

    while True:
        ring_set = input("Кольца (3 буквы, например DEF): ").upper()
        if len(ring_set) == 3 and ring_set.isalpha():
            break
        print("И тут 3 буквы, не больше и не меньше.")

    plugboard = input("Пары на коммутационной панели (например AB CD, или Enter чтобы пропустить): ")

    enigma.set_rotor_positions(rotor_pos)
    enigma.set_ring_settings(ring_set)
    enigma.set_plugboard(plugboard)

    print()
    print("-" * 30)

    while True:
        print("\nЧто делаем?")
        print("1 — Зашифровать")
        print("2 — Расшифровать")
        print("3 — Выход")
        choice = input("> ")

        if choice in ("1", "2"):
            # Сброс позиций перед новым сообщением
            enigma.set_rotor_positions(rotor_pos)

            if choice == "1":
                text = input("\nТекст для шифрования: ")
                result = enigma.process_message(text.upper())
                print(f"\nРезультат: {result}")
            else:
                text = input("\nТекст для расшифровки: ")
                result = enigma.process_message(text.upper())
                print(f"\nРезультат: {result}")

        elif choice == "3":
            print("\nПока!")
            break
        else:
            print("Неверный выбор, выбери 1, 2 или 3.")


if __name__ == "__main__":
    main()