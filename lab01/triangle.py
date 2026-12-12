def print_triangle(character, lines):
    for count in range(1, lines + 1):
        print(character * count)

for n in range(1, 21):
    print_triangle("*", n)

def print_triangle_two(character, lines):
    for count in range(1, lines * 2 + 1, 2):
        print(character * count)

print_triangle_two("*", 7)

def print_triangle_flipped(character, lines):
    for count in range(lines, 0, -1):
        print(character * count)

print_triangle_flipped("*", 8)