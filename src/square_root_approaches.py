# Square Root Implementation Approaches in Python

def sqrt_babylonian(n, tolerance=1e-10):
    if n < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if n == 0:
        return 0.0
    x = n
    while True:
        root = 0.5 * (x + (n / x))
        if abs(root - x) < tolerance:
            return root
        x = root

def sqrt_binary_search(n, tolerance=1e-10):
    if n < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if n == 0 or n == 1:
        return float(n)
    
    low = 0.0
    high = max(1.0, float(n))
    ans = 0.0
    
    while (high - low) > tolerance:
        mid = low + (high - low) / 2.0
        if mid * mid <= n:
            ans = mid
            low = mid
        else:
            high = mid
    return ans

def sqrt_newton_raphson(n, tolerance=1e-10):
    if n < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if n == 0:
        return 0.0
    x = float(n)
    while True:
        next_x = x - (x * x - n) / (2 * x)
        if abs(next_x - x) < tolerance:
            return next_x
        x = next_x

def sqrt_exponent(n):
    if n < 0:
        raise ValueError("Cannot compute square root of a negative number")
    return n ** 0.5

if __name__ == "__main__":
    test_values = [0, 1, 2, 4, 9, 16, 25, 50, 123.456]
    for val in test_values:
        print(f"Testing for n = {val}:")
        print(f"  Babylonian:     {sqrt_babylonian(val)}")
        print(f"  Binary Search:  {sqrt_binary_search(val)}")
        print(f"  Newton-Raphson: {sqrt_newton_raphson(val)}")
        print(f"  Exponent (\*\*0.5): {sqrt_exponent(val)}")
        print("-" * 40)
