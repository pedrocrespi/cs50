// Implements a dictionary's functionality

#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "dictionary.h"

// Escolha do número de buckets (potência de 2 para espalhamento melhor).
// 131072 = 2^17. Bom balanço entre memória e colisões para ~143k palavras.
#define N 131072

// Node da lista encadeada em cada bucket
typedef struct node
{
    char word[LENGTH + 1];
    struct node *next;
} node;

// Tabela hash (cada posição aponta para uma lista encadeada)
static node *table[N];

// Contador de palavras carregadas
static unsigned int words_loaded = 0;

// Flag de carregamento
static bool loaded = false;

// djb2 adaptado p/ case-insensitive (tudo minúsculo na hash)
unsigned int hash(const char *word)
{
    unsigned long h = 5381;
    int c;

    while ((c = *word++) != '\0')
    {
        h = ((h << 5) + h) + tolower((unsigned char) c); // h * 33 + c
    }

    return (unsigned int)(h % N);
}

// Retorna true se word está no dicionário (case-insensitive)
bool check(const char *word)
{
    // Normaliza para minúsculas (o dicionário vem em minúsculas)
    char lower[LENGTH + 1];
    int i = 0;
    for (; word[i] != '\0' && i < LENGTH; i++)
    {
        lower[i] = (char) tolower((unsigned char) word[i]);
    }
    lower[i] = '\0';

    unsigned int idx = hash(lower);

    for (node *cursor = table[idx]; cursor != NULL; cursor = cursor->next)
    {
        // Como ambas estão em minúsculas, strcmp basta
        if (strcmp(cursor->word, lower) == 0)
        {
            return true;
        }
    }
    return false;
}

// Carrega o dicionário para a memória; retorna true em sucesso
bool load(const char *dictionary)
{
    // Garante que a tabela começa zerada (em geral já está, pois é static)
    // mas deixar explícito evita bugs se alguém reusar o processo.
    for (unsigned int i = 0; i < N; i++)
    {
        table[i] = NULL;
    }

    FILE *fp = fopen(dictionary, "r");
    if (fp == NULL)
    {
        return false;
    }

    char buffer[LENGTH + 1];

    while (fscanf(fp, "%45s", buffer) == 1)
    {
        // Cria novo nó
        node *n = malloc(sizeof(node));
        if (n == NULL)
        {
            fclose(fp);
            return false;
        }

        // Copia a palavra (já vem minúscula no dicionário do CS50)
        strcpy(n->word, buffer);

        // Insere no começo da lista do bucket
        unsigned int idx = hash(n->word);
        n->next = table[idx];
        table[idx] = n;

        words_loaded++;
    }

    fclose(fp);
    loaded = true;
    return true;
}

// Retorna o número de palavras carregadas
unsigned int size(void)
{
    if (!loaded)
    {
        return 0;
    }
    return words_loaded;
}

// Libera toda a memória
bool unload(void)
{
    for (unsigned int i = 0; i < N; i++)
    {
        node *cursor = table[i];
        while (cursor != NULL)
        {
            node *tmp = cursor;
            cursor = cursor->next;
            free(tmp);
        }
        table[i] = NULL;
    }
    loaded = false;
    words_loaded = 0;
    return true;
}

