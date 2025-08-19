#!/usr/bin/env python3

def greet(name):
    """Simple function to greet a person"""
    return f"Hello, {name}! Welcome to Python programming."

def calculate_area(radius):
    """Calculate area of a circle"""
    import math
    return math.pi * radius ** 2

if __name__ == "__main__":
    # Basic variables and data types
    name = "Alice"
    age = 25
    scores = [85, 92, 78, 96]
    
    # Function calls
    greeting = greet(name)
    print(greeting)
    
    # List operations
    average_score = sum(scores) / len(scores)
    print(f"{name} is {age} years old with an average score of {average_score:.1f}")
    
    # Calculate circle area
    radius = 5
    area = calculate_area(radius)
    print(f"Circle with radius {radius} has area: {area:.2f}")
    
    # Dictionary example
    person = {
        "name": name,
        "age": age,
        "scores": scores
    }
    
    print(f"Person data: {person}")