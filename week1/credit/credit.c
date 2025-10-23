
#include <cs50.h>
#include <stdio.h>

int get_length(long number);
int get_first_digits(long number, int length);
bool check_luhn(long number);

int main(void)
{
    long card_number;

    // Solicita um número positivo
    do
    {
        card_number = get_long("Number: ");
    }
    while (card_number < 0);

    int length = get_length(card_number);
    int first_two = get_first_digits(card_number, length);
    int first_digit = first_two / 10;

    if (check_luhn(card_number))
    {
        // Verifica o tipo do cartão
        if ((first_two == 34 || first_two == 37) && length == 15)
        {
            printf("AMEX\n");
        }
        else if (first_two >= 51 && first_two <= 55 && length == 16)
        {
            printf("MASTERCARD\n");
        }
        else if (first_digit == 4 && (length == 13 || length == 16))
        {
            printf("VISA\n");
        }
        else
        {
            printf("INVALID\n");
        }
    }
    else
    {
        printf("INVALID\n");
    }
}

// Retorna o número de dígitos do cartão
int get_length(long number)
{
    int length = 0;
    while (number != 0)
    {
        number /= 10;
        length++;
    }
    return length;
}

// Retorna os dois primeiros dígitos do cartão
int get_first_digits(long number, int length)
{
    while (length > 2)
    {
        number /= 10;
        length--;
    }
    return number;
}

// Verifica o número usando o algoritmo de Luhn
bool check_luhn(long number)
{
    int sum = 0;
    int position = 0;

    while (number > 0)
    {
        int digit = number % 10;

        // Se for a cada segundo dígito (da direita para a esquerda)
        if (position % 2 == 1)
        {
            int product = digit * 2;
            sum += product / 10 + product % 10; // Soma os dígitos do produto
        }
        else
        {
            sum += digit;
        }

        number /= 10;
        position++;
    }

    return sum % 10 == 0;
}
