import bcrypt
from passlib.context import CryptContext
import sys

# Initialize passlib context (same as used in the backend)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password_bcrypt(password: str) -> str:
    """
    Hash a password using bcrypt (via bcrypt library directly)
    
    Args:
        password: Plain text password
        
    Returns:
        bcrypt hash string
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def hash_password_passlib(password: str) -> str:
    """
    Hash a password using passlib (same as backend)
    
    Args:
        password: Plain text password
        
    Returns:
        bcrypt hash string
    """
    return pwd_context.hash(password)

def verify_password_bcrypt(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a bcrypt hash
    
    Args:
        plain_password: Plain text password to check
        hashed_password: Stored bcrypt hash
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def verify_password_passlib(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password using passlib
    
    Args:
        plain_password: Plain text password to check
        hashed_password: Stored bcrypt hash
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False

def generate_test_data():
    """Generate test password hashes"""
    test_passwords = [
        "Admin123!",
        "password123",
        "SecurePass456!",
        "test123",
        "MySecretPassword789"
    ]
    
    print("\n" + "="*70)
    print("TEST PASSWORD HASHES")
    print("="*70)
    
    for password in test_passwords:
        hash_bcrypt = hash_password_bcrypt(password)
        hash_passlib = hash_password_passlib(password)
        
        print(f"\nPassword: {password}")
        print(f"  bcrypt hash: {hash_bcrypt}")
        print(f"  passlib hash: {hash_passlib}")
        print(f"  Hash length: {len(hash_bcrypt)} characters")
        
        # Verify both hashes work
        verify_bcrypt = verify_password_bcrypt(password, hash_bcrypt)
        verify_passlib = verify_password_passlib(password, hash_passlib)
        print(f"  Verification (bcrypt): {verify_bcrypt}")
        print(f"  Verification (passlib): {verify_passlib}")

def create_user_sql(username: str, email: str, password: str, full_name: str, role: str = "USER"):
    """
    Generate SQL INSERT statement for creating a user
    
    Args:
        username: Username
        email: Email address
        password: Plain text password
        full_name: Full name
        role: USER, MANAGER, or ADMIN
    """
    hashed = hash_password_passlib(password)
    
    sql = f"""
INSERT INTO users (user_id, username, email, hashed_password, full_name, role, is_active, created_at, updated_at)
VALUES (gen_random_uuid(), '{username}', '{email}', '{hashed}', '{full_name}', '{role}', TRUE, NOW(), NOW());
"""
    print("\n" + "="*70)
    print(f"SQL INSERT FOR USER: {username}")
    print("="*70)
    print(sql)
    return sql

def interactive_mode():
    """Interactive mode for password hashing"""
    print("\n" + "="*70)
    print("PASSWORD HASH UTILITY - Interactive Mode")
    print("="*70)
    
    while True:
        print("\nOptions:")
        print("1. Hash a password")
        print("2. Verify a password against a hash")
        print("3. Generate SQL for new user")
        print("4. Generate test data")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            password = input("Enter password to hash: ")
            print("\nSelect hashing method:")
            print("1. bcrypt (direct)")
            print("2. passlib (backend compatible)")
            method = input("Choice (1-2): ")
            
            if method == "1":
                hashed = hash_password_bcrypt(password)
                print(f"\nbcrypt hash: {hashed}")
            else:
                hashed = hash_password_passlib(password)
                print(f"\npasslib hash: {hashed}")
            
        elif choice == "2":
            password = input("Enter password to verify: ")
            hashed = input("Enter stored hash: ")
            
            print("\nSelect verification method:")
            print("1. bcrypt (direct)")
            print("2. passlib (backend compatible)")
            method = input("Choice (1-2): ")
            
            if method == "1":
                valid = verify_password_bcrypt(password, hashed)
            else:
                valid = verify_password_passlib(password, hashed)
            
            print(f"\nPassword valid: {valid}")
            
        elif choice == "3":
            username = input("Username: ")
            email = input("Email: ")
            password = input("Password: ")
            full_name = input("Full Name: ")
            print("\nRoles: USER, MANAGER, ADMIN")
            role = input("Role (default: USER): ").strip().upper() or "USER"
            
            create_user_sql(username, email, password, full_name, role)
            
        elif choice == "4":
            generate_test_data()
            
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

def main():
    """Main function"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "hash" and len(sys.argv) > 2:
            # Hash a password from command line
            password = sys.argv[2]
            hashed = hash_password_passlib(password)
            print(hashed)
            
        elif command == "verify" and len(sys.argv) > 3:
            # Verify password from command line
            password = sys.argv[2]
            hashed = sys.argv[3]
            valid = verify_password_passlib(password, hashed)
            print(f"Password valid: {valid}")
            
        elif command == "sql" and len(sys.argv) > 5:
            # Generate SQL for user creation
            username = sys.argv[2]
            email = sys.argv[3]
            password = sys.argv[4]
            full_name = sys.argv[5]
            role = sys.argv[6] if len(sys.argv) > 6 else "USER"
            create_user_sql(username, email, password, full_name, role)
            
        elif command == "help":
            print("\nUsage:")
            print("  python password_hash_utils.py hash <password>")
            print("  python password_hash_utils.py verify <password> <hash>")
            print("  python password_hash_utils.py sql <username> <email> <password> <full_name> [role]")
            print("  python password_hash_utils.py test")
            print("  python password_hash_utils.py interactive")
            
        elif command == "test":
            generate_test_data()
            
        elif command == "interactive":
            interactive_mode()
            
        else:
            print("Invalid command. Use 'help' for usage.")
    else:
        interactive_mode()

if __name__ == "__main__":
    main()