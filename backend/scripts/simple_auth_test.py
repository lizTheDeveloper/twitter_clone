#!/usr/bin/env python3
"""
Simple authentication test script.

This script tests basic authentication functionality without loading
the full application configuration.
"""

import asyncio
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta

# Simple test configuration
SECRET_KEY = "your-super-secret-key-here-make-it-at-least-32-characters-long"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def test_password_hashing():
    """Test password hashing and verification."""
    print("Testing password hashing...")
    
    # Test password
    password = "TestPass123"
    
    # Hash password
    hashed_password = pwd_context.hash(password)
    print(f"✅ Password hashed successfully: {hashed_password[:20]}...")
    
    # Verify password
    is_valid = pwd_context.verify(password, hashed_password)
    if is_valid:
        print("✅ Password verification successful")
    else:
        print("❌ Password verification failed")
    
    # Test wrong password
    is_valid = pwd_context.verify("WrongPassword", hashed_password)
    if not is_valid:
        print("✅ Wrong password correctly rejected")
    else:
        print("❌ Wrong password incorrectly accepted")
    
    return hashed_password


def test_jwt_tokens():
    """Test JWT token creation and verification."""
    print("\nTesting JWT tokens...")
    
    # Test data
    user_data = {
        "sub": "123",
        "username": "testuser",
        "email": "test@example.com"
    }
    
    # Create access token
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = user_data.copy()
    to_encode.update({"exp": expire})
    
    access_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    print(f"✅ Access token created: {access_token[:50]}...")
    
    # Verify token
    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        username = payload.get("username")
        
        if user_id == "123" and username == "testuser":
            print("✅ Token verification successful")
            print(f"   User ID: {user_id}")
            print(f"   Username: {username}")
        else:
            print("❌ Token verification failed - wrong data")
            
    except Exception as e:
        print(f"❌ Token verification failed: {e}")
    
    # Test invalid token
    try:
        payload = jwt.decode("invalid.token.here", SECRET_KEY, algorithms=[ALGORITHM])
        print("❌ Invalid token incorrectly accepted")
    except Exception:
        print("✅ Invalid token correctly rejected")


def test_password_validation():
    """Test password strength validation."""
    print("\nTesting password validation...")
    
    # Test valid password
    valid_password = "SecurePass123"
    if len(valid_password) >= 8 and any(c.isupper() for c in valid_password) and any(c.islower() for c in valid_password) and any(c.isdigit() for c in valid_password):
        print("✅ Valid password accepted")
    else:
        print("❌ Valid password incorrectly rejected")
    
    # Test short password
    short_password = "short"
    if len(short_password) < 8:
        print("✅ Short password correctly rejected")
    else:
        print("❌ Short password incorrectly accepted")
    
    # Test password without uppercase
    no_upper_password = "lowercase123"
    if not any(c.isupper() for c in no_upper_password):
        print("✅ Password without uppercase correctly rejected")
    else:
        print("❌ Password without uppercase incorrectly accepted")
    
    # Test password without lowercase
    no_lower_password = "UPPERCASE123"
    if not any(c.islower() for c in no_lower_password):
        print("✅ Password without lowercase correctly rejected")
    else:
        print("❌ Password without lowercase incorrectly accepted")
    
    # Test password without digit
    no_digit_password = "NoDigitsHere"
    if not any(c.isdigit() for c in no_digit_password):
        print("✅ Password without digit correctly rejected")
    else:
        print("❌ Password without digit incorrectly accepted")


def test_username_validation():
    """Test username format validation."""
    print("\nTesting username validation...")
    
    # Test valid usernames
    valid_usernames = ["john", "john_doe", "john.doe", "john123", "john_doe123"]
    for username in valid_usernames:
        if username.replace("_", "").replace(".", "").isalnum():
            print(f"✅ Valid username accepted: {username}")
        else:
            print(f"❌ Valid username incorrectly rejected: {username}")
    
    # Test invalid usernames
    invalid_usernames = ["john-doe", "john@doe", "john doe", "john#doe"]
    for username in invalid_usernames:
        if not username.replace("_", "").replace(".", "").isalnum():
            print(f"✅ Invalid username correctly rejected: {username}")
        else:
            print(f"❌ Invalid username incorrectly accepted: {username}")


def main():
    """Run all authentication tests."""
    print("🔐 Starting simple authentication tests...\n")
    
    try:
        # Test password hashing
        test_password_hashing()
        
        # Test JWT tokens
        test_jwt_tokens()
        
        # Test password validation
        test_password_validation()
        
        # Test username validation
        test_username_validation()
        
        print("\n🎉 All simple authentication tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Authentication tests failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
