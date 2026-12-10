



#include <stdio.h>

#include <string.h>


struct Student {
    char name[30];
    int age;
    float score;
};

// 修改学生成绩
void setScore(struct Student *s, float score){
    s->score = score;
}

// 打印学生信息
void printStudent(const struct Student *s){
    printf("Name: %s\n", s->name);
    printf("Age: %d\n", s->age);
    printf("Score: %.2f\n", s->score);
}

// 创建学生并返回
struct Student createStudent(const char *name, int age, float score) {
    struct Student s;

    strcpy(s.name, name);
    //注意：name 是字符数组，不能直接使用 s.name = name 赋值，因此这里使用 strcpy。
    s.age = age;
    s.score = score;

    return s;
}

// 判断学生是否及格
int isPassed(const struct Student *s){
    if (s->score<60)
    {
        printf("failed");
        return 0;
    }
    else{
        printf("pass");
        return 1;
    }
    
}