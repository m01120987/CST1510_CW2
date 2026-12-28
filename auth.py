from pathlib import Path
import bcrypt

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password: str) -> str:
    """Turn a plain-text password into a bcrypt hash string."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password: str, hashed: str) -> bool:
    """Return True if password matches the stored bcrypt hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def user_exists(username: str, path: Path = USERS_FILE) -> bool:
    """Return True if username already exists in the user store."""
    if not path.exists():
        return False
    target = username.strip().lower()
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or "," not in line:
                continue
            stored_user, _ = line.split(",", 1)
            if stored_user.strip().lower() == target:
                return True
    return False


def register_user(username: str, password: str, path: Path = USERS_FILE) -> tuple[bool, str]:
    """Validate and append a new user with a bcrypt-hashed password."""
    clean_user = username.strip()
    if not clean_user:
        return False, "Username cannot be empty."
    if "," in clean_user:
        return False, "Username cannot contain commas."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if user_exists(clean_user, path):
        return False, "Username already exists."

    path.parent.mkdir(parents=True, exist_ok=True)
    hashed = generate_hash(password)
    with open(path, "a", encoding="utf-8") as file:
        file.write(f"{clean_user},{hashed}\n")
    return True, "User registered."


def login_user(username: str, password: str, path: Path = USERS_FILE) -> tuple[bool, str]:
    """Verify credentials using a single generic failure message."""
    if not path.exists():
        return False, "Wrong username or password."
    target = username.strip().lower()
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or "," not in line:
                continue
            stored_user, stored_hash = line.split(",", 1)
            if stored_user.strip().lower() == target:
                if is_valid_hash(password, stored_hash.strip()):
                    return True, "Welcome back!"
                return False, "Wrong username or password."
    return False, "Wrong username or password."


def main() -> None:
    while True:
        print("\n1. Register")
        print("2. Log in")
        print("3. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            username = input("Username: ")
            password = input("Password: ")
            ok, msg = register_user(username, password)
            print(("OK: " if ok else "NO: ") + msg)
        elif choice == "2":
            username = input("Username: ")
            password = input("Password: ")
            ok, msg = login_user(username, password)
            print(("OK: " if ok else "NO: ") + msg)
        elif choice == "3":
            break
        else:
            print("NO: Invalid choice.")


if __name__ == "__main__":
    main()
    