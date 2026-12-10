#include<stdio.h>


//知识点，typedef
/*
任务一：基础类型别名
入门

定义一个 typedef，让 Height 成为 float 的别名。

然后定义一个身高变量：
Height myHeight = 1.75;


你的任务：补充完整的 C 语言程序，让它能够打印身高。

任务二：结构体别名
重点

假设我们需要保存学生信息：
- 学号 id（整数）
- 年龄 age（整数）
- 成绩 score（浮点数）
使用 typedef struct 定义一个叫 Student 的类型。

然后创建两个学生：
Student s1;
Student s2;


给他们分别赋值，并打印信息。

任务三：综合应用
进阶

开发一个简单的学生信息录入程序：
1. 使用 typedef struct 定义学生类型。
2. 使用 scanf 输入学生的学号、年龄和成绩。
3. 使用 printf 输出学生信息。
要求：程序必须能够正常运行。


*/
int main(){
    typedef float Height;
    Height myHeight = 1.75;
    printf("%f",myHeight);
    // task 1



    //task 2
    typedef struct Student
    {
        int id;
        int age;
        float score;
    }Student;
    Student s1;
    Student s2;
    //init
    s1.id = 1;
    s1.age = 18;
    s1.score = 99;
    s2.id = 2;
    s2.age = 18;
    s2.score = 99;


    Student temp;
    printf("input the student id\n");
    scanf("%d",&temp.id);
    printf("input the student age\n");
    scanf("%d",&temp.age);
    printf("input the student score\n");
    scanf("%d",&temp.score);



    return 0;