
[【Git+Github核心概念大串讲，从零到一全攻略，详细实战教程】]( https://www.bilibili.com/video/BV1ySLc6QEcB/?share_source=copy_web&vd_source=ddecbbac397d0572d79325190a8d01ce
)
![Pasted image 20260617140042](image/Pasted%20image%2020260617140042.png)


![Pasted image 20260617140236](image/Pasted%20image%2020260617140236.png)

# Git
1.Local Rep
2.Remote Rep(in server ep:github,gitlab)
3.commit id VS commit hash
	    前者方便记，后者用于回退。本质一样
	17ab584
    17ab584a0697503d7baf453b6fc8fa98e624edc5

## 01-05
.ignore
```text 
.env
Test/
```

1. use AI such as 把这个目录进行初始化，注意把不需要的内容排除掉
	two command 1.init 2.create .ignore

2. after commit.u can use "Checkout(Detached)" to view the code
	 if u want to return to main branch,use bottom left corner there is a button
 ![Pasted image 20260617150115](image/Pasted%20image%2020260617150115.png)
3. two way of recover
	1.Discord,use in the fix file,before u commit
	2.revert  生成反向commit抵消某次commit ![Pasted image 20260617151905](image/Pasted%20image%2020260617151905.png)




## 06-09
 ### Branch
	本质上是指针，而不是复制代码
	
![Pasted image 20260617152707](image/Pasted%20image%2020260617152707.png)
也可以在分支上创建分支
![Pasted image 20260617152946](image/Pasted%20image%2020260617152946.png)
### WorkTree
	 本质上是完整复制代码到新的文件夹(WorkTree)

### Conflict
	人工确认
![Pasted image 20260617153611](image/Pasted%20image%2020260617153611.png)
### Git Areas
	工作区是本地磁盘，本地仓库是在git init 之后的
![Pasted image 20260617154049](image/Pasted%20image%2020260617154049.png)







### 反思
```
Text 2026.6.18
  首先是init仓库，一个是在vscode自己创立，一个是先在GitHub上创立，然后pull到本本地，对了，关于本地，分为2种，一是local rep 一个是origin local俗称GitHub上的。
	  在local上修改代码，而后commit然后push到main，也可以创建分支，1.把分支合并到main，这时候可以在左上角找到如图，在合并之后，commit。2.是把分支push到仓库中。之后也可以通过在main里拉取test分支，然后合并，如图二。然后可以在左下角处切换commit id，也可以通过Checkout(Detached)来浏览代码（不修改）如果想要回退的话，有2种，一个在你还未commit之前，可以用discard，如果commit的话，可以使用git reset --hard 1a9e1c5a070abfdbcd74fa392090f13f8420778
最后便是如果在写代码时，还没commit，但此时要切换到另外一个分支，可以用图3来缓存文件，之后可以拿回来。最后是如果commit了3个，但只想提交1和3，那么....
```
![Pasted image 20260618004456](image/Pasted%20image%2020260618004456.png)

合并
![Pasted image 20260618004902](image/Pasted%20image%2020260618004902.png)

![Pasted image 20260618010846](image/Pasted%20image%2020260618010846.png)