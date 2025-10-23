#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int score_word(string word);

int main(void)
{
    // Entrada de palavras dos dois jogadores
    string player1 = get_string("Player 1: ");
    string player2 = get_string("Player 2: ");

    // Calcula as pontuações
    int score1 = score_word(player1);
    int score2 = score_word(player2);

    // Decide o vencedor
    if (score1 > score2)
    {
        printf("Player 1 wins!\n");
    }
    else if (score2 > score1)
    {
        printf("Player 2 wins!\n");
    }
    else
    {
        printf("Tie!\n");
    }
}

// Retorna a pontuação de uma palavra (se deus quiser)
int score_word(string word)
{
    // Tabela oficial de pontos do Scrabble (kkkkk vamo ver se roda) (A..Z)
    int POINTS[26] = {
        1, 3, 3, 2, 1, 4, 2, 4, 1, 8, 5, 1, 3,
        1, 1, 3, 10, 1, 1, 1, 1, 4, 4, 8, 4, 10
    };

    int score = 0;

    for (int i = 0, n = strlen(word); i < n; i++)
    {
        unsigned char c = (unsigned char) word[i];

        if (isalpha(c))
        {
            if (isupper(c))
            {
                score += POINTS[c - 'A']; // mapeia 'A'..'Z' → 0..25
            }
            else
            {
                score += POINTS[c - 'a']; // mapeia 'a'..'z' → 0..25
            }
        }
        // caracteres não alfabéticos valem 0 (ignora)
    }

    return score;
}
