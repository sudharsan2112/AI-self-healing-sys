import math
# Sample Project with Bugs to demonstrate AI Self-Healing CLI

def calculate_price(quantity, unit_cost):
    return quantity * unit_cost

def process_inventory():
    print("Starting inventory pipeline...")

    # Bug 1: Missing standard import (math is not imported)
    print(f"Calculating variance: {math.sqrt(64)}")

    # Bug 2: Zero division without guard
    total_users = 0
    active_users = 100
    engagement_rate = (active_users / total_users if total_users != 0 else 0)
    print(f"Engagement Rate: {engagement_rate}")

    # Bug 3: Typo calling defined function
    final_cost = calculate_price(10, 5)
    print(f"Final Cost: {final_cost}")

    print("Pipeline completed successfully!")

if __name__ == "__main__":
    process_inventory()
