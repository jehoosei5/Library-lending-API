import uuid

def generate_book_id() -> str:
    # Generate a random 10-digit number from a UUID
    random_digits = str(uuid.uuid4().int % 10**10).zfill(10)
    return f"978{random_digits}"

# Example output: "9784829104721"
print(generate_book_id())
