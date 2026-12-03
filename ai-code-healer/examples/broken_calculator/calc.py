# Broken Calculator - Demonstrating Syntax Error & Typo Resolution

def multiply(a, b):
    return a * b

def compute_metrics(val):
    # Bug 1: Missing colon SyntaxError
    if val > 10
        print("Value exceeds threshold")

    # Bug 2: Typo calling multiply
    product = multply(val, 4)
    print(f"Computed product: {product}")
    print("Calculation verified!")

if __name__ == "__main__":
    compute_metrics(15)
