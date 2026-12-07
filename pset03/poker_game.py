from cards import deal, poker_classification, print_hand
import random


print("""Welcome to poker! You choose how many players will get to play!
Every player will be dealt a 5 card hand and told its classification.
Play as many times as you want! To stop playing, type "exit" or "bye"!""")


while True:
    response = input("How many players would you like to play poker?: ").strip().lower()

    if response == "exit" or response == "quit":
        break

    #Assisted with Claude for the try except
    try:
        players = int(response)
    except ValueError:
        print("Must be a valid number of players")
        continue

    if not 2 <= players <= 10:
        print("Number of players must be between 2 and 10")
        continue

    hands = deal(players, 5)

    for hand in hands:
        print(print_hand(hand) + " is a " + poker_classification(hand))

    print("Would you like to play again?\n")
