import getpass
import math
import re
import string

# Commonly used passwords in 2026
COMMON_PASSWORDS = {
    "password", "123456", "12345678", "123456789", "qwerty", "abc123",
    "Pass@1234", "admin123", "Aa123456", "pass1111", "Pass@12345",
    "password1", "111111", "iloveyou", "admin", "welcome", "letmein",
    "monkey", "dragon", "football", "login", "master", "sunshine",
    "princess", "qwerty123", "1q2w3e4r", "passw0rd", "p@ssw0rd",
}

SEQUENCES = [
    string.ascii_lowercase,
    string.digits,
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
]


# 
def has_sequence(password: str, length: int = 4) -> bool:
    pw = password.lower()
    for seq in SEQUENCES:
        for s in (seq, seq[::-1]):
            for i in range(len(s) - length + 1):
                if s[i:i + length] in pw:
                    return True
    return False

# Calculating the entropy
def estimate_entropy(password: str) -> float:
    pool = 0
    if re.search(r"[a-z]", password):
        pool += 26
    if re.search(r"[A-Z]", password):
        pool += 26
    if re.search(r"\d", password):
        pool += 10
    if re.search(r"[^a-zA-Z0-9]", password):
        pool += 32
    return len(password) * math.log2(pool) if pool else 0.0


def check_password(password: str) -> dict:
    score = 0
    feedback = []

    # Calculating the length
    n = len(password)
    if n >= 16:
        score += 3
    elif n >= 12:
        score += 2
    elif n >= 8:
        score += 1
    else:
        feedback.append("Use at least 12 characters (8 is the bare minimum).")
    if 8 <= n < 12:
        feedback.append("Longer is better: aim for 12+ characters.")

    # Character variety ranking
    checks = [
        (r"[a-z]", "Add lowercase letters."),
        (r"[A-Z]", "Add uppercase letters."),
        (r"\d", "Add numbers."),
        (r"[^a-zA-Z0-9]", "Add special characters (e.g. !@#$%)."),
    ]
    for pattern, message in checks:
        if re.search(pattern, password):
            score += 1
        else:
            feedback.append(message)

    # Weaknesses ranking
    if password.lower() in COMMON_PASSWORDS:
        score = 0
        feedback.append("This is a very common password. Avoid it entirely.")
    if re.search(r"(.)\1{2,}", password):
        score -= 1
        feedback.append("Avoid repeating the same character 3+ times in a row")
    if has_sequence(password):
        score -= 1
        feedback.append("Avoid sequences like 'abcd', '1234', or 'qwer'.")

    score = max(0, min(score, 7))
    entropy = estimate_entropy(password)

    if score <= 2:
        rating = "Weak"
    elif score <= 4:
        rating = "Moderate"
    elif score <= 6:
        rating = "Strong"
    else:
        rating = "Very strong"

    return {
        "rating": rating,
        "score": score,
        "max_score": 7,
        "entropy_bits": round(entropy, 1),
        "feedback": feedback,
    }


def main() -> None:
    print("Password Strength Checker \n")
    while True:
        try:
            password = getpass.getpass("Enter a password to check: ")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
        if not password:
            print("Please enter a password.\n")
            continue

        result = check_password(password)
        print(
            f"\nRating:{result['rating']} "
            f"({result['score']}/{result['max_score']})"
               )
        print(f"Entropy: ~{result['entropy_bits']} bits")
        if result["feedback"]:
            print("Suggestions:")
            for tip in result["feedback"]:
                print(f"  - {tip}")
        else:
            print("No suggestions: this looks good!")
        print()


if __name__ == "__main__":
    main()  