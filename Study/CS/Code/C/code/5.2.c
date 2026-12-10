/*
输入一个整数，输出每个数字对应的拼音。当整数为负数时，先输出“fu”字。十个数字对应的拼音如下：

0: ling
1: yi
2: er
3: san
4: si
5: wu
6: liu
7: qi
8: ba
9: jiu
输入格式：

输入在一行中给出一个整数，如：1234。

提示：整数包括负数、零和正数。

输出格式：

在一行中输出这个整数对应的拼音，每个数字的拼音之间用空格分开，行末没有最后的空格。如yi er san si。

输入样例：
-600
输出样例：
fu liu ling ling
*/


// #include <stdio.h>


// int main(){
//     //输入，数字，之后我们通过对应的个位数，来从表格里获取对应的字符
//     //我有印象，之前做过类似的，取出每个位数，要先知道是几位数，可以用while x = 1 , x * 10来
//     int i,k;
//     int x = 1;
//     int dict[9] = {"ling","yi","er","san","si","wu","liu","qi","ba","jiu"}
//     printf("input the number:\n");
//     scanf("%d",&i);
//     //120
//     //先获取对应的位数
//     while (i / (x * 10) != 0)
//     {
//         x++;
//     }
//     //x为几位数
//     //现在再做一遍for,拿到对应的的数，然后匹配字符，再拼出来
//     for (x > 0; x--)
//     {//x = 3 j = 1 
//         //怎么做呢，它是从左开始的,120 / 
//         k = dict[i % (x * 10)]
//         printf("%d",k);
//     }
//     return 0;
    
    
    
// }



#include <stdio.h>
#include <string.h>
char str[20];
const char *num[] = {"ling", "yi", "er", "san", "si", "wu", "liu", "qi", "ba", "jiu"};
 
int main()
{
	int i, k;
	scanf("%s", str);
	k = strlen(str);
	if ( str[0] == '-') printf("fu");
	else 
		printf("%s", num[str[0]-'0']);
	for ( i=1; i<k; i++ )
	{
		printf(" %s", num[str[i]-'0']);
	}
	printf("\n");
 
	return 0;
}