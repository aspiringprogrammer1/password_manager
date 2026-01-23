import secrets
import string

class PasswordGenerator:
    """
    Handles the creation of cryptographically secure random passwords.
    """
    def __init__(self):
        self.letters = string.ascii_letters
        self.digits = string.digits
        self.symbols = string.punctuation

    def generate(self, length=16, use_upper=True, use_digits=True, use_symbols=True):
        """
        Generates a secure password based on user criteria.
        
        Args:
            length (int): Length of the password.
            use_upper (bool): Include uppercase letters.
            use_digits (bool): Include numbers.
            use_symbols (bool): Include special characters (!@#$).
        
        Returns:
            str: The generated password.
        """
        if length < 4:
            raise ValueError("Password length must be at least 4 characters.")

        # Base character set (always include lowercase)
        char_pool = string.ascii_lowercase
        
        # Build the pool based on preferences
        if use_upper:
            char_pool += string.ascii_uppercase
        if use_digits:
            char_pool += string.digits
        if use_symbols:
            char_pool += string.punctuation

        # Ensure the password meets criteria by forcing at least one of each selected type
        password = []
        if use_upper:
            password.append(secrets.choice(string.ascii_uppercase))
        if use_digits:
            password.append(secrets.choice(string.digits))
        if use_symbols:
            password.append(secrets.choice(string.punctuation))
            
        # Fill the rest of the length
        remaining_length = length - len(password)
        for _ in range(remaining_length):
            password.append(secrets.choice(char_pool))

        # Shuffle the result so the forced characters aren't always at the start
        # Note: secrets module doesn't have a shuffle, so we use SystemRandom which is secure
        secrets.SystemRandom().shuffle(password)
        
        return ''.join(password)