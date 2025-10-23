import cs50

# validação
while True:
    n = cs50.get_int("Height: ")
    if 1 <= n <= 8:
        break

# uso do n válido (fora do while)
for i in range(1, n + 1):
    print(" " * (n - i) + "#" * i)
