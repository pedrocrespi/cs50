// Modifies the volume of an audio file

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

// Number of bytes in .wav header
const int HEADER_SIZE = 44;

int main(int argc, char *argv[])
{
    // Check command-line arguments
    if (argc != 4)
    {
        printf("Usage: ./volume input.wav output.wav factor\n");
        return 1;
    }

    // Open files and determine scaling factor
    FILE *input = fopen(argv[1], "r");
    if (input == NULL)
    {
        printf("Could not open file.\n");
        return 1;
    }

    FILE *output = fopen(argv[2], "w");
    if (output == NULL)
    {
        printf("Could not open file.\n");
        fclose(input);
        return 1;
    }

    float factor = atof(argv[3]);

    // 1) Copiar o cabeçalho (44 bytes)
    uint8_t header[HEADER_SIZE];
    // lê 1 bloco de 44 bytes
    if (fread(header, HEADER_SIZE, 1, input) != 1)
    {
        printf("Error reading header.\n");
        fclose(input);
        fclose(output);
        return 1;
    }
    // escreve 1 bloco de 44 bytes
    if (fwrite(header, HEADER_SIZE, 1, output) != 1)
    {
        printf("Error writing header.\n");
        fclose(input);
        fclose(output);
        return 1;
    }

    // 2) Ler amostras e aplicar o fator
    int16_t sample;
    // lê amostras de 2 bytes (int16_t) até acabar
    while (fread(&sample, sizeof(int16_t), 1, input) == 1)
    {
        // escala o valor pela fator (pode haver clipping; aceitável para o pset)
        sample = (int16_t)(sample * factor);

        // escreve a amostra ajustada
        if (fwrite(&sample, sizeof(int16_t), 1, output) != 1)
        {
            printf("Error writing sample.\n");
            fclose(input);
            fclose(output);
            return 1;
        }
    }

    // Close files
    fclose(input);
    fclose(output);
    return 0;
}
