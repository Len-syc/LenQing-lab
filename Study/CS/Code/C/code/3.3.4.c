#include "stdio.h"
	
	
	
int main(){
	int a = 0;
	printf("plz input the number:");
	scanf("%d",&a); 
	if (a < 0 ){
		a = -1;
	}else if (a == 0){
		a = 0;
	}else{
		a *= 2; 
	}
	printf("%d",a); 
	return 0;

}
