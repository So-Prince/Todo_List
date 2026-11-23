import json
from datetime import datetime

FILE_NAME = "listdoc.json"

class ToDo:
    def __init__(self, user):
        self.user = user
        try:
            with open(FILE_NAME, "r") as file:
                all_users = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            all_users = {}

        self.all_users = all_users
        # self.track_list = all_users[user]
        self.track_list = all_users.get(user, [])
         
    def addList(self):
        while True:
            print("Add an item\n")
            write_item = input("What are you adding? ").strip().capitalize()

            if not write_item:
                print("Item cannot be empty.")
                continue

            items = {
                'Item': write_item,
                'Completed': False,
                'DateAdded': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.track_list.append(items)
            self.saveList()
            print("Item successfully added.\n")

            again = input("Would you like to add something else? ")
            if again.lower() == 'n':
                break
                    # self.addList()
                    # print()
            elif again.lower() != 'y':
                    # print("AddList closed")
                    # return
            # else:
                print("Try again! Y/N")
   
    def saveList(self):
        # self.all_users[self.user] = self.track_list
        with open(FILE_NAME, 'w') as file:
            json.dump(self.all_users, file, indent=4)

    def viewList(self):
        if not self.track_list:
            print("Nothing to view.")
            return
        
        for i, category in enumerate(self.track_list, start=1):
            status = "Completed" if category['Completed'] else "Not completed"

            print(
                f"{i}. {category['Item']} "
                f"| {status} "
                f"| Added: {category['DateAdded']}"
            )
        print(f'\n')

    def markList(self):
        if not self.track_list:
            print("Nothing to mark.")
            return

        for i, category in enumerate(self.track_list, start=1):
            status = "Completed" if category['Completed'] else "Not completed"
            print(f'{i}. {category['Item']} - {status}')

        try:
            ask_mark = int(input("Which item do you want to mark? "))
        except ValueError:
            print("Please enter a number.")
            return 
        
        if ask_mark < 1 or ask_mark > len(self.track_list):
            print("You're using index out of range")
            return

        marked_item = self.track_list[ask_mark - 1]
        print(f"You selected {marked_item['Item']}")
            
        comp = input("Have you completed this task? Y/N ")
        if comp.lower() == 'y':
            marked_item['Completed'] = True
            marked_item['DateCompleted'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.saveList()
            print()
        elif comp.lower() == 'n':
            marked_item['Completed'] = False
            marked_item.pop("DateCompleted", None)
            self.saveList()
        else:
            print("You didn't type the correct option. Type Y/N")

    def search(self):
        while True:
            choose = input("View by what? Type 'item, completed or date', 'q' to quit: ").strip().capitalize()
            for i, category in enumerate(self.track_list, start=1):        
                if choose == 'Item':
                    print(f"{i}. {category['Item']}")
                elif choose == 'Completed':
                    print(f"{category['Completed'] == True}")
                elif choose == 'Date':
                    print(f"{category['DateAdded']}")
                    print()
                elif choose == 'Q':
                    print("You canceled the search process.")
                    return
                else:
                    print("Category doesn't exit\n")
                    continue
            print(f'\n')

    def editItem(self):
        if not self.track_list:
            print("Nothing to edit")
            return
        
        for i, category in enumerate(self.track_list, start=1):
            print(f"{i}. {category['Item']}")
        try: 
            pick = int(input("What item do you want to edit? "))
        except ValueError:
            print("Please enter a number.")
            return
        
        if pick < 1 or pick > len(self.track_list):
            print("You picked a wrong index. Try again!")
            return

        selected_item = self.track_list[pick - 1]
        print(f"You selected: {selected_item['Item']}")

        new = input("Type the new item: ").strip()

        if not new:
            print("Item cannot be empty.")
            return

        selected_item['Item'] = new
        selected_item["EditedTime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.saveList()
        print("Item edited successfully.\n")

    def deleteList(self):
        if not self.track_list:
            print("Nothing to delete here")
            return
        
        for i, category in enumerate(self.track_list, start=1):
            print(f"{i}. {category['Item']}")

        try:
                delete =  int(input("Which item do you want to delete? "))
                if delete < 0 or delete > len(self.track_list):
                    print("You're using a wrong index range")
                    return
                elif delete == 0:
                    print("Delete program cancelled.")
                else:
                    deleted_list = self.track_list.pop(delete - 1)
                    self.saveList()

                    print(f"Item deleted successfully: "
                        f"{deleted_list['Item']} removed")
        except ValueError:
                print("Incorrect input, use only integers.")
                return 
            
        delete_again = input("Do you want to delete another item? y/n: ")
        if delete_again.lower() == 'y':
            self.deleteList()
        elif delete_again.lower() == 'n':
            print("Deleting done.\n")
            return
        else:
            print("Try again! Y/N")

def user_name():
    try:
        with open(FILE_NAME, 'r') as file:
            track_list = json.load(file)
             
    except (FileNotFoundError, json.JSONDecodeError):
            track_list = {}

    name = input("What's your name? ").title().strip()
    if name not in track_list:
        track_list[name] = []
         
        with open(FILE_NAME, 'w') as file:
            json.dump(track_list, file, indent=4)
         
        print(f'Welcome, {name}! Your account has been created.')
    else:
        print(f'Welcome back, {name}!')
    return name         
        
                  
usage = user_name()    
tracker = ToDo(usage)


print()


print('-'*30)
print("TO-DO LIST".center(30))
print('-'*30)

while True:
    print(f"""You can do any of the following today:
1. Add a to-do list item
2. View existing list item(s)
3. Mark an item complete or incomplete
4. Delete a to-do list item
5. Search and view todo by category
6. Edit already existing item
7. Exit \n""")
    try:
        ask_user = int(input(f"What will you be doing today? "))
        if ask_user == 1:
            tracker.addList()
        elif ask_user == 2:
            tracker.viewList()
        elif ask_user == 3:
            tracker.markList()
        elif ask_user == 4:
            tracker.deleteList()
        elif ask_user == 5:
            tracker.search()
        elif ask_user == 6:
            tracker.editItem()
        elif ask_user == 7:
            confirm = input("Are you sure you want to exit the program? Y/N ")
            if confirm.upper() == 'Y':
                exit(0)
            elif confirm.upper() == 'N':
                ask_user #= int(input("What will you be doing today? "))
            else:
                print("Wrong input, type Y or N.")
                confirm = input("Are you sure you want to exit the program? Y/N \n")
        else:
            print("You didn't pick the right options. Type 1, 2, 3, 4, 5 or 6 to continue.")
            ask_user = int(input("What will you be doing today? "))
    except ValueError:
        print("Incorrect value, check the options and try again.\n")



# def calculate_total():
#         prices = (input("Input your numbers here: ").split(','))
#         total = 0

#         for x in (prices):
#             total += float(x)
#         return total
# print(calculate_total())