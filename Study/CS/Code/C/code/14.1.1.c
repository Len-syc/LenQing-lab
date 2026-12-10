#include <stdio.h>
#include <stdlib.h>


typedef struct {
    int *array;
    int size;
} Array;


int main(){

    Array array_create(int size){
        Array a;
        a.size = size;
        a.array = malloc(sizeof(int) * size);
        return 0;
    }
}