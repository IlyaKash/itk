def search(array: list[int], number: int) -> bool:
    left=0
    right=len(array)-1
    while left<=right:  
        mid=(left+right)//2   
        t=array[mid]
        if number<t:
            right=mid-1
        elif number>t:
            left=mid+1
        else: return True
    return False

l=[1, 2, 3, 45, 356, 569, 600, 705, 923]
print(search(l, 46))
print(search(l, 45))