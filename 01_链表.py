'''
定义节点类Node
属性：数据域item，地址域next

定义链表类LinkedList
属性：头节点head
方法:
1.is_empty() 判断链表是否为空
2.length() 返回链表的长度
3.travel() 遍历链表
4.add(item) 在链表头部添加节点
5.append(item) 在链表尾部添加节点
6.insert(pos,item) 在链表的pos位置添加节点
7.remove(item) 删除链表中的节点
8.search(item) 查找节点是否存在

'''


# 定义节点类Node
class Node:
    #初始化
    def __init__(self,item = None):
        self.item = item
        self.next = None

# 定义链表类LinkedList
class LinkedList:
    #初始化
    def __init__(self,node = None):
        self.head = node
    # 判断链表是否为空
    def is_empty(self):
        return self.head is None
    # 返回链表的长度
    def length(self):
        # 创建游标对象,开始指向头结点,定义一个计数器,来获取列表长度
        cur = self.head
        count = 0
        #cur不为空,游标往后移动一位,计数器+1
        while cur is not None:
            count += 1
            cur = cur.next
        #遍历结束返回计数器的值 --> 链表长度
        return count

    # 遍历链表
    def travel(self):
        if self.is_empty():
            print('链表为空')
            return
        # 创建游标对象,开始指向头结点
        cur = self.head
        #cur不为空,打印游标指向的节点的数据域,游标往后移动一位
        while cur is not None:
            print(cur.item,end = '  ')
            cur = cur.next

    #在链表头部添加节点
    def add(self,item):
        # 创建新节点
        new_node = Node(item)
        # 新节点的next指向头结点
        new_node.next = self.head
        # 头结点指向新节点
        self.head = new_node
        print('头结点已更新')

    #在链表尾部添加节点
    def append(self,item):
        # 创建新节点
        new_node = Node(item)
        #如果当前链表为空,直接把头结点指向新节点
        if self.is_empty():
            self.head = new_node
        else:
            #链表不为空
            # 创建游标对象,开始指向头结点
            cur = self.head
            while cur.next is not None:
                cur = cur.next
            cur.next = new_node
        print('尾节点已更新')
    #在链表的pos位置添加节点
    def insert(self,pos,item):
        if pos <= 0:
            self.add(item)
        elif pos > self.length() - 1:
            self.append(item)
        else:
            # 创建游标对象,开始指向头结点
            cur = self.head
            # 创建计数器,来获取游标移动的次数
            count = 0
            #游标往后移动pos-1次
            while count < pos - 1:
                count += 1
                cur = cur.next
            # 创建新节点
            new_node = Node(item)
            #新节点的next指向游标指向的节点
            new_node.next = cur.next
            #游标指向新节点
            cur.next = new_node
    #删除链表中的节点
    def remove(self,item):
        cur = self.head
        pre = None
        while cur is not None:
            if cur.item == item:
                if pre is None:
                    self.head = cur.next
                else:
                    pre.next = cur.next
                print('已删除')
                return
            else:
                pre = cur
                cur = cur.next
        print('未找到')
    #查看链表中节点是否存在
    def search(self,item):
        cur = self.head
        while cur is not None:
            if cur.item == item:
                print('已找到')
                return True
            else:
                cur = cur.next
        print('未找到')
        return False


#测试
if __name__ == '__main__':
    ll = LinkedList()

    # 1.测试 is_empty()
    print('=== 1.is_empty() ===')
    print('空链表:', ll.is_empty())        # True

    # 2.测试 length()
    print('\n=== 2.length() ===')
    print('空链表长度:', ll.length())       # 0

    # 2.5测试 travel() 空链表
    print('\n=== 2.5.travel() 空链表 ===')
    ll.travel()                            # 链表为空

    # 5.测试 append() —— 先用append添加数据
    print('\n=== 3.append() ===')
    ll.append(10)
    ll.append(20)
    ll.append(30)
    print('追加10,20,30后长度:', ll.length())  # 3

    # 4.测试 add()
    print('\n=== 4.add() ===')
    ll.add(5)
    print('头部添加5后长度:', ll.length())     # 4

    # 3.测试 travel()
    print('\n=== 5.travel() ===')
    print('遍历结果:', end='  ')
    ll.travel()                              # 5  10  20  30
    print()

    # 再测 is_empty() 和 length()
    print('\n=== 6.is_empty() & length() ===')
    print('是否为空:', ll.is_empty())         # False
    print('链表长度:', ll.length())           # 4

    # 6.测试 insert()
    print('\n=== 7.insert() ===')
    ll.insert(2, 15)                         # 在位置2插入15
    print('位置2插入15后:', end='  ')
    ll.travel()                              # 5  10  15  20  30
    print()
    ll.insert(0, 1)                          # pos<=0, 相当于add
    print('位置0插入1后:', end='  ')
    ll.travel()                              # 1  5  10  15  20  30
    print()
    ll.insert(100, 99)                       # pos超界, 相当于append
    print('位置100插入99后:', end='  ')
    ll.travel()                              # 1  5  10  15  20  30  99
    print()

    # 8.测试 search()
    print('\n=== 8.search() ===')
    ll.search(15)                            # 已找到
    ll.search(999)                           # 未找到

    # 7.测试 remove()
    print('\n=== 9.remove() ===')
    ll.remove(15)                            # 删除中间节点
    print('删除15后:', end='  ')
    ll.travel()                              # 1  5  10  20  30  99
    print()
    ll.remove(1)                             # 删除头节点
    print('删除1后:', end='  ')
    ll.travel()                              # 5  10  20  30  99
    print()
    ll.remove(99)                            # 删除尾节点
    print('删除99后:', end='  ')
    ll.travel()                              # 5  10  20  30
    print()
    ll.remove(999)                           # 未找到