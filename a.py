# create a list
# jis bande ka acc. aur pin match kar raha hai usse list ke andar 

def depositemoney(self):
    accountno= input("ener account number:")
    pin=int(input("enter your 4 digit pin:"))

    user=[]
    for i in Bank.data:
        if i ["accountNO."]== accountno and i["pin"]== pin
        user.append(i)
        if user == False:
            print("no such user exists")

        else:
            amount =int(input("enter amount to deposit:"))

            if amount > 10000 or amount <0:
                print("sorry too big amount")

            else:
                user[0]["balance"]+= amount
                bank.__update()
                print("money deposited successfully...")

print("press 1 for creating account")
print("press 2 for depositing money")
print("press 3 for withdrawing money")
print("press 4 for showing details")
print("press 5 for updating details")
print("press 6 for removing record")            
