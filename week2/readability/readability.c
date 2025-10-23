#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int count_letters(string text);
int count_words(string text);
int count_sentences(string text);

int main(void)
{
    string text = get_string("Text: ");

    int letters = count_letters(text);
    int words = count_words(text);
    int sentences = count_sentences(text);

    // Índice de Coleman-Liau
    float L = (letters * 100.0) / words;
    float S = (sentences * 100.0) / words;
    float index = 0.0588 * L - 0.296 * S - 15.8;

    if (index < 1)
        printf("Before Grade 1\n");
    else if (index >= 16)
        printf("Grade 16+\n");
    else
        printf("Grade %.0f\n", index);

    return 0;
}

int count_letters(string text)
{
    int n = 0;
    for (int i = 0; text[i] != '\0'; i++)
        if (isalpha((unsigned char)text[i]))
           n++;
    return n;
}

int count_words(string text)
{
    int n = 0;
    for (int i = 0; text[i] != '\0'; i++)
        if (text[i] == ' ')
             n++;
    return n + 1; // palavras = espaços + 1
}

int count_sentences(string text)
{
    int n = 0;
    for (int i = 0; text[i] != '\0'; i++)
        if (text[i] == '.' || text[i] == '!' || text[i] == '?') n++;
    return n;
}
