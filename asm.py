import json
import sys
import struct
from typing import List, Tuple, Dict, Any

# Опкоды согласно спецификации
OPCODES = {
    'load': 7,   # загрузка константы
    'read': 3,   # чтение из памяти
    'write': 5,  # запись в память
    'add': 6     # сложение
}

def parse_instruction(instr: Dict[str, Any]) -> Tuple[int, int, bytes]:
    """
    Возвращает (opcode, arg, байты_команды)
    """
    op = instr["op"]
    opcode = OPCODES[op]
    arg = instr.get("arg", 0)

    if op == "load":
        # 3 байта: [7 | const] → биты 0-2: 7, биты 3-18: константа
        if arg < 0 or arg >= (1 << 16):
            raise ValueError(f"Константа {arg} выходит за пределы 16 бит")
        value = (arg << 3) | opcode
        # Little-endian упаковка в 3 байта
        packed = value.to_bytes(3, byteorder='little')
        return opcode, arg, packed

    elif op == "read":
        # 1 байт: opcode = 3
        return opcode, 0, bytes([opcode])

    elif op == "write":
        # 4 байта: [5 | адрес] → биты 0-2: 5, биты 3-24: адрес (22 бита)
        if arg < 0 or arg >= (1 << 22):
            raise ValueError(f"Адрес {arg} выходит за пределы 22 бит")
        value = (arg << 3) | opcode
        packed = value.to_bytes(4, byteorder='little')
        return opcode, arg, packed

    elif op == "add":
        # 3 байта: [6 | смещение] → биты 0-2: 6, биты 3-18: смещение (16 бит)
        if arg < 0 or arg >= (1 << 16):
            raise ValueError(f"Смещение {arg} выходит за пределы 16 бит")
        value = (arg << 3) | opcode
        packed = value.to_bytes(3, byteorder='little')
        return opcode, arg, packed

    else:
        raise ValueError(f"Неизвестная операция: {op}")


def assemble_program(json_data: Dict[str, Any]) -> List[bytes]:
    instructions = json_data["instructions"]
    binary_chunks = []
    for instr in instructions:
        _, _, chunk = parse_instruction(instr)
        binary_chunks.append(chunk)
    return binary_chunks


def main():
    if len(sys.argv) not in (3, 4):
        print("Использование: python asm.py <input.json> <output.bin> [--test]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    test_mode = (len(sys.argv) == 4 and sys.argv[3] == "--test")

    with open(input_path, "r", encoding="utf-8") as f:
        program = json.load(f)

    binary_chunks = assemble_program(program)

    # Сохраняем бинарник
    with open(output_path, "wb") as f:
        for chunk in binary_chunks:
            f.write(chunk)

    if test_mode:
        print("Ассемблированная программа (в байтах, hex):")
        full_bytes = b''.join(binary_chunks)
        for i, byte in enumerate(full_bytes):
            print(f"0x{byte:02X}", end='')
            if i < len(full_bytes) - 1:
                print(", ", end='')
        print()


if __name__ == "__main__":
    main()