import os
import pickle
import random


SAVE_FILE = "dungeon_save.dat"

MONSTERS = {
    "Goblin": {"health": 30, "attack": 8, "defense": 2, "gold": 12, "experience": 15},
    "Skeleton": {"health": 38, "attack": 10, "defense": 3, "gold": 18, "experience": 22},
    "Orc": {"health": 55, "attack": 14, "defense": 5, "gold": 28, "experience": 35},
    "Dark Wolf": {"health": 42, "attack": 16, "defense": 2, "gold": 22, "experience": 30},
}


def get_valid_choice(prompt, choices):
    while True:
        choice = input(prompt).strip()
        if choice in choices:
            return choice
        print("Invalid choice. Please choose one of:", ", ".join(choices))


def create_player():
    return {
        "name": input("Enter your adventurer's name: ").strip() or "Adventurer",
        "health": 100,
        "max_health": 100,
        "attack": 18,
        "defense": 5,
        "potions": 3,
        "gold": 0,
        "experience": 0,
    }


def save_game(player):
    with open(SAVE_FILE, "wb") as save_file:
        pickle.dump(player, save_file)
    print("Game saved.")


def load_game():
    if not os.path.exists(SAVE_FILE):
        print("No saved game found.")
        return None

    try:
        with open(SAVE_FILE, "rb") as save_file:
            player = pickle.load(save_file)
        print("Game loaded.")
        return player
    except (pickle.UnpicklingError, EOFError, OSError):
        print("The save file is damaged or could not be read.")
        return None


def gain_experience(player):
    levels_gained = 0
    while player["experience"] >= 50:
        player["experience"] -= 50
        levels_gained += 1
        player["max_health"] += 10
        player["health"] = player["max_health"]
        player["attack"] += 3
        player["defense"] += 2

    if levels_gained:
        print(
            f"You gained {levels_gained} level(s)! "
            f"Health is now {player['health']}, attack is {player['attack']}, "
            f"and defense is {player['defense']}."
        )


def combat(player):
    monster_name = random.choice(list(MONSTERS))
    monster = MONSTERS[monster_name].copy()
    monster_health = monster["health"]

    print(f"\nA {monster_name} appears!")
    print(
        f"{monster_name}: {monster_health} HP, {monster['attack']} Attack, "
        f"{monster['defense']} Defense"
    )

    while monster_health > 0 and player["health"] > 0:
        print(
            f"\n{player['name']} - {player['health']}/{player['max_health']} HP "
            f"| {player['potions']} potions"
        )
        print(f"{monster_name} - {monster_health}/{monster['health']} HP")

        choice = get_valid_choice(
            "Choose: [1] Attack [2] Use potion [3] Run\n> ",
            ("1", "2", "3"),
        )

        if choice == "1":
            damage = max(1, player["attack"] - monster["defense"] + random.randint(-3, 3))
            monster_health -= damage
            print(f"You strike the {monster_name} for {damage} damage.")
        elif choice == "2":
            if player["potions"] > 0:
                heal_amount = min(35, player["max_health"] - player["health"])
                if heal_amount > 0:
                    player["potions"] -= 1
                    player["health"] += heal_amount
                    print(f"You drink a potion and restore {heal_amount} HP.")
                else:
                    print("You are already at full health.")
            else:
                print("You have no potions left.")
        else:
            if random.random() < 0.5:
                print(f"You escape from the {monster_name}.")
                return
            print("The attempt to escape failed!")

        if monster_health <= 0:
            break

        monster_damage = max(
            1,
            monster["attack"] - player["defense"] + random.randint(-2, 2),
        )
        player["health"] -= monster_damage
        print(f"The {monster_name} attacks you for {monster_damage} damage.")

    if player["health"] <= 0:
        print(f"\n{player['name']} has fallen. The dungeon claims another adventurer.")
        return

    print(f"\nYou defeated the {monster_name}!")
    player["gold"] += monster["gold"]
    player["experience"] += monster["experience"]
    print(
        f"Rewards: {monster['gold']} gold and "
        f"{monster['experience']} experience."
    )
    gain_experience(player)


def print_status(player):
    print(
        f"\n{player['name']} | Health: {player['health']}/{player['max_health']} "
        f"| Attack: {player['attack']} | Defense: {player['defense']}"
    )
    print(
        f"Potions: {player['potions']} | Gold: {player['gold']} "
        f"| Experience: {player['experience']}/50"
    )


def main():
    print("=== Dungeon Explorer ===")
    player = None

    if os.path.exists(SAVE_FILE):
        choice = get_valid_choice(
            "A saved game exists. [1] Load it [2] Start a new game\n> ",
            ("1", "2"),
        )
        if choice == "1":
            player = load_game()

    if player is None:
        player = create_player()

    while player["health"] > 0:
        print_status(player)
        choice = get_valid_choice(
            "\nChoose: [1] Explore [2] Rest [3] Save [4] Load [5] Quit\n> ",
            ("1", "2", "3", "4", "5"),
        )

        if choice == "1":
            combat(player)
        elif choice == "2":
            heal_amount = min(20, player["max_health"] - player["health"])
            player["health"] += heal_amount
            if heal_amount:
                print(f"You rest and recover {heal_amount} HP.")
            else:
                print("You are already at full health.")
        elif choice == "3":
            save_game(player)
        elif choice == "4":
            loaded_player = load_game()
            if loaded_player is not None:
                player = loaded_player
        else:
            save_choice = get_valid_choice("Save before quitting? [1] Yes [2] No\n> ", ("1", "2"))
            if save_choice == "1":
                save_game(player)
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
