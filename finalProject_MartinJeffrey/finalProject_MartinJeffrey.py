# Jeffrey Martin
# 05/13/2026
# Final Project
# Simple text-based RPG game with character progression, inventory management, and dynamic events.

import json
import os
import random
import time

SAVE_FILE = "savegame.json"


def initialize_hero():
    """Creates a fresh main character with starting stats, weapons, and armor tiers."""
    return {
        "name": "Sir Code-a-Lot",
        "level": 1,
        "xp": 0,
        "xp_needed": 50,
        "max_health": 100,
        "health": 100,
        "gold": 20,
        "inventory": {
            "Wooden Sword": 1,
            "Steel Sword": 0,
            "Mythril Blade": 0,
            "Cloth Tunic": 1,
            "Leather Armor": 0,
            "Knight's Plate": 0,
            "Health Potion": 2,
            "Shield": 0
        },
    }


def save_game(hero):
    """Writes the current state of the hero to a local JSON file."""
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(hero, f, indent=4)
        print("\n💾 Game progress saved successfully!")
    except IOError:
        print("\n⚠️ Warning: Could not save your progress.")
    time.sleep(1)


def load_game():
    """Loads a saved game file if it exists, otherwise returns None."""
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                hero = json.load(f)
            
            required_items = ["Wooden Sword", "Steel Sword", "Mythril Blade", "Cloth Tunic", "Leather Armor", "Knight's Plate"]
            for item in required_items:
                if item not in hero["inventory"]:
                    hero["inventory"][item] = 1 if item == "Cloth Tunic" else 0
                    
            print("\n✨ Welcome back! Saved game data loaded successfully.")
            time.sleep(1.5)
            return hero
        except (json.JSONDecodeError, IOError):
            print("\n⚠️ Save file corrupted. Starting a new adventure.")
            time.sleep(1.5)
    return None


def check_level_up(hero):
    """Handles looping level gains all the way up to Level 100 scaling parameters."""
    if hero["level"] >= 100:
        hero["xp"] = 0
        return

    while hero["xp"] >= hero["xp_needed"] and hero["level"] < 100:
        hero["level"] += 1
        hero["xp"] -= hero["xp_needed"]
        
        hero["xp_needed"] = int(hero["xp_needed"] * 1.15)
        hero["max_health"] += 15
        hero["health"] = hero["max_health"]
        
        print(f"\n🎉 LEVEL UP! You are now Level {hero['level']}!")
        print(f"❤️ Max Health increased to {hero['max_health']} (Fully Healed)!")
        time.sleep(1)
        
        if hero["level"] == 100:
            print("🌟 Maximum Level 100 Achieved! You are a Legendary Hero!")
            hero["xp"] = 0
            break


def display_status(hero):
    """Prints the comprehensive current state of the character."""
    print("\n" + "=" * 35)
    print(f"👤 Hero: {hero['name']} (Lv. {hero['level']}/100)")
    
    if hero["level"] < 100:
        print(f"✨ XP: {hero['xp']}/{hero['xp_needed']}")
    else:
        print("✨ XP: MAX LEVEL")
        
    print(f"❤️ Health: {hero['health']}/{hero['max_health']}")
    print(f"💰 Gold: {hero['gold']}")
    print("🎒 Inventory:")
    for item, count in hero["inventory"].items():
        if count > 0:
            print(f"  - {item}: {count}")
    print("=" * 35)
    time.sleep(1)


def use_potion(hero):
    """Consumes a potion to restore up to 30 HP, bounded by Max Health."""
    if hero["inventory"]["Health Potion"] > 0:
        if hero["health"] >= hero["max_health"]:
            print("\n❌ Your health is already completely full!")
            return

        hero["inventory"]["Health Potion"] -= 1
        hero["health"] = min(hero["max_health"], hero["health"] + 30)
        print(f"\n🧪 You drink a Health Potion and restore 30 HP!")
    else:
        print("\n❌ You do not have any Health Potions left!")
    time.sleep(1)


def fight_monster(hero, monster_name, min_dmg, max_dmg, min_gold, max_gold, xp_reward):
    """Simulates a rapid tactical encounter using stacked armor/shield reduction multipliers."""
    level_modifier = 1 + (hero["level"] * 0.05)
    
    weapon_bonus = 0
    if hero["inventory"]["Mythril Blade"] > 0:
        weapon_bonus = 12
    elif hero["inventory"]["Steel Sword"] > 0:
        weapon_bonus = 5

    scaled_min_dmg = int(min_dmg * level_modifier)
    scaled_max_dmg = int(max_dmg * level_modifier)
    
    scaled_gold = int(random.randint(min_gold, max_gold) * level_modifier) + (weapon_bonus * 2)
    scaled_xp = int(xp_reward * level_modifier) + weapon_bonus

    print(f"\n⚔️ A wild {monster_name} lunges from the shadows!")
    time.sleep(1.2)

    hero_choice = random.choice(["attack", "defend"])
    monster_choice = random.choice(["attack", "defend"])

    if hero_choice == monster_choice:
        hero["xp"] += int(5 * level_modifier)
        print(f"🛡️ You and the {monster_name} clash weapons! It is a strategic draw.")
    elif hero_choice == "attack" and monster_choice == "defend":
        raw_damage = random.randint(scaled_min_dmg, scaled_max_dmg)

        mitigation_multiplier = 1.0
        if hero["inventory"]["Knight's Plate"] > 0:
            mitigation_multiplier -= 0.35
        elif hero["inventory"]["Leather Armor"] > 0:
            mitigation_multiplier -= 0.15
            
        if hero["inventory"]["Shield"] > 0:
            mitigation_multiplier -= 0.40
            print(f"🛡️ Your Shield actively blocks a portion of the incoming blow!")

        damage = max(1, int(raw_damage * mitigation_multiplier))
        hero["health"] -= damage
        print(f"💥 The {monster_name} blocked your attack and countered! You lost {damage} HP.")
    else:
        hero["gold"] += scaled_gold
        hero["xp"] += scaled_xp
        print(f"🏆 Victory! You outmaneuvered the {monster_name}!")
        print(f"💰 Looted: {scaled_gold} Gold | ✨ Gained: {scaled_xp} XP")
        
        if monster_name in ["🔱 Ancient Golem", "💀 Lich King"]:
            hero["inventory"]["Health Potion"] += 1
            print(f"🧪 The {monster_name} left behind a pristine Health Potion!")


def explore_menu(hero):
    """Displays travel map locations and runs zone-locked encounters."""
    print("\n🗺️" + "=" * 10 + " World Travel Map " + "=" * 10)
    print("1) 🌲 Enchanted Forest  (Lv. 1+)")
    print("2) 🍂 Whispering Grove  (Lv. 5-9 Recommended)")
    print("3) 🌋 Volcanic Caverns  (Lv. 15+)")
    print("4) 🏰 Shadow Citadel    (Lv. 40+)")
    print("5) 🔙 Cancel and go back")
    
    choice = input("Select a region to venture into (1-5): ").strip()
    
    if choice == "5":
        return

    # Level gating mechanics
    if choice == "3" and hero["level"] < 15:
        print("\n❌ You are too weak! Volcanic Caverns requires Level 15.")
        time.sleep(1.5)
        return
    elif choice == "4" and hero["level"] < 40:
        print("\n❌ You are too weak! Shadow Citadel requires Level 40.")
        time.sleep(1.5)
        return
    elif choice not in ["1", "2", "3", "4"]:
        print("\n⚠️ Invalid destination.")
        time.sleep(1)
        return

    print("\n🧳 Traveling out to your destination...")
    time.sleep(1.5)
    
    event = random.choice(["peace", "treasure", "monster", "monster", "monster"])
    
    if event == "peace":
        print("🍃 The path is calm. You take a safe moment to rest and map the terrain.")
    elif event == "treasure":
        gold_found = random.randint(10, 30) * hero["level"]
        hero["gold"] += gold_found
        print(f"🎁 You found a forgotten supply chest! Gained {gold_found} gold!")
        if random.random() < 0.4:
            hero["inventory"]["Health Potion"] += 1
            print("🧪 You found a Health Potion inside the chest!")
    elif event == "monster":
        if choice == "1":
            # Region 1: Forest Bestiary
            monster_type = random.choice(["slime", "goblin", "golem"])
            if monster_type == "slime":
                fight_monster(hero, "🟢 Forest Slime", 5, 12, 5, 12, 10)
            elif monster_type == "goblin":
                fight_monster(hero, "👹 Forest Goblin", 12, 22, 15, 25, 20)
            elif monster_type == "golem":
                fight_monster(hero, "🔱 Ancient Golem", 25, 45, 40, 70, 50)
        elif choice == "2":
            # Region 2: Whispering Grove Bestiary (Levels 5-9 Balancing focus)
            monster_type = random.choice(["thief", "wolf"])
            if monster_type == "thief":
                fight_monster(hero, "🥷 Thief Goblin", 10, 18, 20, 35, 22)
            elif monster_type == "wolf":
                fight_monster(hero, "🐺 Dire Wolf", 15, 26, 12, 28, 28)
        elif choice == "3":
            # Region 3: Volcanic Bestiary
            monster_type = random.choice(["hound", "elemental"])
            if monster_type == "hound":
                fight_monster(hero, "🐕 Hell Hound", 25, 40, 35, 60, 45)
            elif monster_type == "elemental":
                fight_monster(hero, "🔥 Flame Elemental", 35, 55, 50, 85, 60)
        elif choice == "4":
            # Region 4: Citadel Bestiary
            monster_type = random.choice(["wraith", "lich"])
            if monster_type == "wraith":
                fight_monster(hero, "👻 Citadel Wraith", 50, 75, 75, 120, 90)
            elif monster_type == "lich":
                fight_monster(hero, "💀 Lich King", 70, 110, 150, 250, 150)

    time.sleep(1.2)
    check_level_up(hero)


def sell_gear_menu(hero):
    """Opens a sub-shop trading window where players can sell unneeded backup shields or items."""
    selling = True
    while selling:
        print("\n💰" + "$" * 10 + " Sell Extra Items " + "$" * 10)
        print(f"Your Gold: {hero['gold']} 💰")
        print("1) 🛡️ Sell Iron Shield   (+12 Gold)")
        print("2) 🧪 Sell Health Potion (+7 Gold)")
        print("3) 🔙 Return to Shop Main Menu")
        print("ℹ️ Note: Primary weapons and body armor must be traded-in during upgrade purchases.")
        print("$" * 43)

        choice = input("What would you like to sell? (1-3): ").strip()

        if choice == "1":
            if hero["inventory"]["Shield"] > 0:
                hero["inventory"]["Shield"] -= 1
                hero["gold"] += 12
                print("\n🛡️ Sold your Iron Shield for 12 Gold!")
            else:
                print("\n❌ You do not own an Iron Shield to sell!")
        elif choice == "2":
            if hero["inventory"]["Health Potion"] > 0:
                hero["inventory"]["Health Potion"] -= 1
                hero["gold"] += 7
                print("\n🧪 Sold 1 Health Potion for 7 Gold!")
            else:
                print("\n❌ You do not have any Health Potions to sell!")
        elif choice == "3":
            selling = False
        else:
            print("\n⚠️ Invalid selection.")
        time.sleep(1)


def visit_shop(hero):
    """Opens the merchant menu managing trade-in discounts across weapons and defense armor."""
    shopping = True
    while shopping:
        if hero["inventory"]["Mythril Blade"] > 0:
            weapon_status = "Mythril Blade"
            steel_cost_text = "N/A"
            mythril_cost_text = "OWNED"
        elif hero["inventory"]["Steel Sword"] > 0:
            weapon_status = "Steel Sword"
            steel_cost_text = "OWNED"
            mythril_cost_text = "95 Gold (Includes Steel Trade (-25g))"
        else:
            weapon_status = "Wooden Sword"
            steel_cost_text = "45 Gold (Includes Wooden Trade (-5g))"
            mythril_cost_text = "120 Gold"

        if hero["inventory"]["Knight's Plate"] > 0:
            armor_status = "Knight's Plate"
            leather_cost_text = "N/A"
            plate_cost_text = "OWNED"
        elif hero["inventory"]["Leather Armor"] > 0:
            armor_status = "Leather Armor"
            leather_cost_text = "OWNED"
            plate_cost_text = "75 Gold (Includes Leather Trade (-25g))"
        else:
            armor_status = "Cloth Tunic"
            leather_cost_text = "45 Gold (Includes Tunic Trade (-5g))"
            plate_cost_text = "100 Gold"

        print("\n🛒" + "-" * 10 + " Forest Outpost Shop " + "-" * 10)
        print(f"Gold: {hero['gold']} 💰  | Weapon: {weapon_status} | Armor: {armor_status}")
        print("1) 🧪 Buy Health Potion      - 15 Gold")
        print("2) 🛡️ Buy Iron Shield        - 25 Gold")
        print(f"3) ⚔️ Upgrade to Steel Sword - {steel_cost_text}")
        print(f"4) 🔱 Upgrade to Mythril Blade - {mythril_cost_text}")
        print(f"5) 🦺 Upgrade to Leather Armor - {leather_cost_text} (+15% Defense)")
        print(f"6) 🦏 Upgrade to Knight's Plate- {plate_cost_text} (+35% Defense)")
        print("7) 💰 Sell Extra Items/Shield Menu")
        print("8) 🚪 Exit Shop")
        print("-" * 43)
        
        choice = input("What would you like to do? (1-8): ").strip()
        
        if choice == "1":
            if hero["gold"] >= 15:
                hero["gold"] -= 15
                hero["inventory"]["Health Potion"] += 1
                print("\n🧪 Purchased 1 Health Potion!")
            else:
                print("\n❌ You do not have enough gold!")
        elif choice == "2":
            if hero["inventory"]["Shield"] > 0:
                print("\n❌ You already own an Iron Shield!")
            elif hero["gold"] >= 25:
                hero["gold"] -= 25
                hero["inventory"]["Shield"] += 1
                print("\n🛡️ Purchased Iron Shield!")
            else:
                print("\n❌ You do not have enough gold!")
        elif choice == "3":
            if hero["inventory"]["Steel Sword"] > 0 or hero["inventory"]["Mythril Blade"] > 0:
                print("\n❌ You already own this weapon tier or a superior model!")
            else:
                net_cost = 45 
                if hero["gold"] >= net_cost:
                    hero["gold"] -= net_cost
                    hero["inventory"]["Steel Sword"] = 1
                    hero["inventory"]["Wooden Sword"] = 0
                    print("\n⚔️ Successfully traded-in and equipped your Steel Sword!")
                else:
                    print(f"\n❌ You do not have enough gold! You need {net_cost} gold.")
        elif choice == "4":
            if hero["inventory"]["Mythril Blade"] > 0:
                print("\n❌ You already own the Mythril Blade!")
            else:
                net_cost = 95 if hero["inventory"]["Steel Sword"] > 0 else 120
                old_weapon = "Steel Sword" if hero["inventory"]["Steel Sword"] > 0 else "Wooden Sword"
                if hero["gold"] >= net_cost:
                    hero["gold"] -= net_cost
                    hero["inventory"]["Mythril Blade"] = 1
                    hero["inventory"][old_weapon] = 0
                    print(f"\n🔱 Successfully equipped the ultimate Mythril Blade!")
                else:
                    print(f"\n❌ You do not have enough gold! You need {net_cost} gold.")
        elif choice == "5":
            if hero["inventory"]["Leather Armor"] > 0 or hero["inventory"]["Knight's Plate"] > 0:
                print("\n❌ You already own this armor tier or a superior suit!")
            else:
                net_cost = 45 
                if hero["gold"] >= net_cost:
                    hero["gold"] -= net_cost
                    hero["inventory"]["Leather Armor"] = 1
                    hero["inventory"]["Cloth Tunic"] = 0
                    print("\n🦺 Successfully traded-in and equipped your Leather Armor!")
                else:
                    print(f"\n❌ You do not have enough gold! You need {net_cost} gold.")
        elif choice == "6":
            if hero["inventory"]["Knight's Plate"] > 0:
                print("\n❌ You already own Knight's Plate armor!")
            else:
                net_cost = 75 if hero["inventory"]["Leather Armor"] > 0 else 100
                old_armor = "Leather Armor" if hero["inventory"]["Leather Armor"] > 0 else "Cloth Tunic"
                if hero["gold"] >= net_cost:
                    hero["gold"] -= net_cost
                    hero["inventory"]["Knight's Plate"] = 1
                    hero["inventory"][old_armor] = 0
                    print(f"\n🦏 Successfully equipped the heavy Knight's Plate Armor!")
                else:
                    print(f"\n❌ You do not have enough gold! You need {net_cost} gold.")
        elif choice == "7":
            sell_gear_menu(hero)
        elif choice == "8":
            print("\n👋 Thank you for visiting the shop!")
            shopping = False
        else:
            print("\n⚠️ Invalid selection.")
        time.sleep(1)


def main():
    """The central loop running game operations and data management."""
    print("✨ Welcome to the Forest Quest RPG! ✨")
    time.sleep(0.5)

    hero = load_game()
    if not hero:
        hero = initialize_hero()

    keep_playing = True

    while hero["health"] > 0 and keep_playing:
        display_status(hero)
        print("What would you like to do?")
        print("1) 🗺️ Travel and Explore")
        print("2) 🧪 Drink a Health Potion")
        print("3) 🛒 Visit the Marketplace Shop")
        print("4) 💾 Save Game Options")

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            explore_menu(hero)
        elif choice == "2":
            use_potion(hero)
        elif choice == "3":
            visit_shop(hero)
        elif choice == "4":
            save_game(hero)
            
            print("\nWhat would you like to do now?")
            print("1) ⚔️ Continue Playing")
            print("2) 🚪 Quit Game")
            save_choice = input("Enter option (1-2): ").strip()
            
            if save_choice == "2":
                print("\n👋 Progress secured. Thanks for playing Forest Quest!")
                keep_playing = False
            else:
                print("\n🌲 Returning to your adventure...")
                time.sleep(1)
        else:
            print("\n⚠️ Invalid choice. Please select 1, 2, 3, or 4.")
            time.sleep(1)

    if hero["health"] <= 0:
        print("\n💀 Your health reached 0. Game Over! Better luck next time.")
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)


if __name__ == "__main__":
    main()





