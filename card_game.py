import random
import time
import os

# Suits and ranks
suits = ['♠', '♥', '♦', '♣']
ranks = list(range(1, 14))
face_cards = {11, 12, 13}
red_suits = {'♦', '♥'}
black_suits = {'♠', '♣'}

# Credit and Points Tables
ENTRY_CREDITS = {(3, 3): 75, (3, 4): 150, (3, 5): 250}
MAX_POINTS = {(3, 3): 105, (3, 4): 137, (3, 5): 200}
BONUS_CREDITS = {
    "Welcome Bonus": 75,
    "Level-Up Bonus": 75,
    "Explorer Bonus": 150,
    "High-Risk Reward": 175
}
POINTS_TABLE = {
    "Straight (Same Suit)": {(3, 3): 50, (3, 4): 60, (3, 5): 75},
    "Straight (Mixed Suit)": {(3, 3): 40, (3, 4): 50, (3, 5): 65},
    "Flush": {(3, 3): None, (3, 4): 35, (3, 5): 50},
    "Skip Sequence": {(3, 3): None, (3, 4): 30, (3, 5): 45},
    "Set of Three": {(3, 3): None, (3, 4): None, (3, 5): 40},
    "Honor Sequence": {(3, 3): 50, (3, 4): 60, (3, 5): 75},
    "Color Sequence": {(3, 3): None, (3, 4): 25, (3, 5): 40},
    "Mixed Suit Ladder": {(3, 3): None, (3, 4): 30, (3, 5): 50}
}
BONUS_POINTS = {(3, 3): 5, (3, 4): 7, (3, 5): 10}

# Globals
player_credits = BONUS_CREDITS["Welcome Bonus"]
games_played = {(3, 3): 0, (3, 4): 0, (3, 5): 0}
username = ""


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def random_card():
    return (random.choice(ranks), random.choice(suits))


def generate_grid(rows, cols):
    return [[random_card() for _ in range(cols)] for _ in range(rows)]


def print_grid(grid, grid_size):
    print("\nGame Grid:\n" + "-" * (len(grid[0]) * 8))
    for row in grid:
        for rank, suit in row:
            time.sleep(0.3)
            print(f"{str(rank).rjust(2)}{suit}", end=" | ")
        print("\n" + "-" * (len(grid[0]) * 8))


def is_sequence(cards, grid_size):
    cards.sort()
    suits = {suit for _, suit in cards if suit}
    ranks_sorted = [rank for rank, _ in cards]

    if len(suits) == 1 and all(ranks_sorted[i] + 1 == ranks_sorted[i + 1] for i in range(len(ranks_sorted) - 1)):
        return "Straight (Same Suit)"
    if all(ranks_sorted[i] + 1 == ranks_sorted[i + 1] for i in range(len(ranks_sorted) - 1)):
        return "Straight (Mixed Suit)"
    if grid_size in [(3, 4), (3, 5)] and len(suits) == 1:
        return "Flush"
    if grid_size in [(3, 4), (3, 5)] and all(ranks_sorted[i] + 2 == ranks_sorted[i + 1] for i in range(len(ranks_sorted) - 1)):
        return "Skip Sequence"
    if grid_size == (3, 5) and len(set(ranks_sorted)) == 1 and len(suits) == len(cards):
        return "Set of Three"
    if set(ranks_sorted) == face_cards:
        return "Honor Sequence"
    if grid_size in [(3, 4), (3, 5)] and (all(suit in red_suits for suit in suits) or all(suit in black_suits for suit in suits)):
        return "Color Sequence"
    if grid_size in [(3, 4), (3, 5)] and all(ranks_sorted[i] + 1 == ranks_sorted[i + 1] for i in range(len(ranks_sorted) - 1)):
        return "Mixed Suit Ladder"
    return None


def check_sequences(grid, grid_size):
    sequences = []
    total_score = 0

    for i, row in enumerate(grid):
        seq_type = is_sequence(row, grid_size)
        if seq_type:
            points = POINTS_TABLE.get(seq_type, {}).get(grid_size, 0) or 0
            print(f"✅ {seq_type} found in Row {i + 1}! (+{points} pts)")
            sequences.append((seq_type, row, "Row", points))
            total_score += points

    for col in range(grid_size[1]):
        column = [grid[row][col] for row in range(grid_size[0])]
        seq_type = is_sequence(column, grid_size)
        if seq_type:
            points = POINTS_TABLE.get(seq_type, {}).get(grid_size, 0) or 0
            print(f"✅ {seq_type} found in Column {col + 1}! (+{points} pts)")
            sequences.append((seq_type, column, "Column", points))
            total_score += points

    total_score += BONUS_POINTS[grid_size]
    return sequences, total_score


def display_rules():
    clear()
    print("🃏 GAME RULES & SEQUENCES 🃏\n")
    print("Your goal is to form valid sequences in rows or columns:")
    print("• Straight (Same Suit): Consecutive ranks, same suit")
    print("• Straight (Mixed Suit): Consecutive ranks, any suit")
    print("• Flush: Same suit, any ranks")
    print("• Skip Sequence: Ranks increasing by 2 (e.g., 1-3-5)")
    print("• Set of Three: Same rank, different suits (only in 3x5)")
    print("• Honor Sequence: J, Q, K (11,12,13)")
    print("• Color Sequence: All red or all black suits")
    print("• Mixed Suit Ladder: Consecutive ranks with mixed suits\n")
    input("Press Enter to return to menu...")


def get_grid_size():
    while True:
        choice = input("Choose grid size: 1) 3x3  2) 3x4  3) 3x5 → ")
        if choice == '1':
            return (3, 3)
        elif choice == '2':
            return (3, 4)
        elif choice == '3':
            return (3, 5)
        else:
            print("Invalid choice. Try again.")


def play_game():
    global player_credits

    grid_size = get_grid_size()

    print(f"\nYou chose {grid_size[0]}x{grid_size[1]} grid. Entry cost: {ENTRY_CREDITS[grid_size]} credits.")
    choice = input("Do you want to play this round? (yes/no): ").strip().lower()
    if choice != "yes":
        return

    if player_credits < ENTRY_CREDITS[grid_size]:
        print("❌ Not enough credits!")
        return

    player_credits -= ENTRY_CREDITS[grid_size]
    grid = generate_grid(*grid_size)
    print_grid(grid, grid_size)

    sequences, total_score = check_sequences(grid, grid_size)
    player_credits += total_score
    games_played[grid_size] += 1

    print(f"\n🔥 Total Score This Round: {total_score}")
    print(f"💰 Updated Credits: {player_credits}")

    # Bonus logic
    if games_played[(3, 3)] == 1:
        player_credits += BONUS_CREDITS["Level-Up Bonus"]
        print("🎁 Level-Up Bonus Unlocked! (+75)")
    if games_played[(3, 3)] == 2:
        player_credits += BONUS_CREDITS["Explorer Bonus"]
        print("🎁 Explorer Bonus Unlocked! (+150)")
    if games_played[(3, 4)] == 1:
        player_credits += BONUS_CREDITS["High-Risk Reward"]
        print("🎁 High-Risk Reward Unlocked! (+175)")


def main():
    global username, player_credits
    while True:
        clear()
        username = input("👤 Enter your username: ")
        player_credits = BONUS_CREDITS["Welcome Bonus"]

        while True:
            clear()
            print(f"\n👋 Welcome {username}!")
            print("🎮 Card Game Menu 🎮")
            print("1. Play Game")
            print("2. View Rules")
            print("3. Exit")

            menu_choice = input("Choose an option: ").strip()
            if menu_choice == '1':
                play_game()
                input("\nPress Enter to return to menu...")
            elif menu_choice == '2':
                display_rules()
            elif menu_choice == '3':
                print(f"👋 Goodbye {username}! Thanks for playing.")
                break
            else:
                print("❌ Invalid option. Try again.")

        # Reset username on exit
        username = ""
        break


# Run the game
def start_card_game():
    main()