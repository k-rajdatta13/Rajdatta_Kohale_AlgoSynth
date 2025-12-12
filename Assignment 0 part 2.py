# submitted by Rajdatta_kohale
numbers = []  # create an empty list
counter = 0
while counter < 5:
  num = int(input(f"Enter number {counter + 1}: "))
  numbers.append(num)   # adding user input number to empty list
  counter += 1
for number in numbers:
  if number % 2 == 0:
    print(f"{number} is Even")
  else:
    print(f"{number} is Odd")