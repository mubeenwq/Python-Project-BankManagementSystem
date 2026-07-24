"""
bank.py - Core banking functionality
This module contains all the banking logic and database operations
"""

import json
import random
import string
import hashlib
from pathlib import Path
from datetime import datetime


class BankDatabase:
    """Handles all database operations for the banking system"""
    
    def __init__(self, database='bank_data.json'):
        """
        Initialize the database
        
        Args:
            database (str): Path to the JSON database file
        """
        self.database = database
        self.data = []
        self.load_data()
    
    def load_data(self):
        """Load data from JSON file"""
        try:
            if Path(self.database).exists():
                with open(self.database, 'r', encoding='utf-8') as fs:
                    self.data = json.load(fs)
                print(f"✅ Loaded {len(self.data)} accounts from database")
            else:
                self.data = []
                print("⚠️ No existing database found. Starting fresh.")
        except json.JSONDecodeError:
            print("❌ Error: Database file is corrupted. Starting fresh.")
            self.data = []
        except Exception as err:
            print(f"❌ Error loading database: {err}")
            self.data = []
    
    def save_data(self):
        """Save data to JSON file"""
        try:
            with open(self.database, 'w', encoding='utf-8') as fs:
                json.dump(self.data, fs, indent=4, ensure_ascii=False)
            return True
        except Exception as err:
            print(f"❌ Error saving database: {err}")
            return False
    
    def find_account(self, account_no, pin_hash):
        """
        Find account by account number and PIN hash
        
        Args:
            account_no (str): Account number
            pin_hash (str): Hashed PIN
            
        Returns:
            dict or None: Account data if found, None otherwise
        """
        for account in self.data:
            if (account.get("Account_No") == account_no and 
                account.get("Pin_Hash") == pin_hash):
                return account
        return None
    
    def account_exists(self, account_no):
        """
        Check if account number exists
        
        Args:
            account_no (str): Account number to check
            
        Returns:
            bool: True if account exists, False otherwise
        """
        return any(acc.get("Account_No") == account_no for acc in self.data)
    
    def get_total_accounts(self):
        """Get total number of accounts"""
        return len(self.data)
    
    def get_total_balance(self):
        """Get total balance across all accounts"""
        return sum(acc.get("Balance", 0) for acc in self.data)


class BankAccount:
    """Handles all bank account operations"""
    
    def __init__(self, db: BankDatabase):
        """
        Initialize BankAccount with database reference
        
        Args:
            db (BankDatabase): Database instance
        """
        self.db = db
    
    @staticmethod
    def hash_pin(pin):
        """
        Hash PIN using SHA-256 for security
        
        Args:
            pin (int or str): PIN to hash
            
        Returns:
            str: Hexadecimal hash string
        """
        return hashlib.sha256(str(pin).encode()).hexdigest()
    
    @staticmethod
    def generate_account_number():
        """
        Generate unique random account number
        Format: ABC123456 (3 letters + 6 digits)
        
        Returns:
            str: Generated account number
        """
        alpha = ''.join(random.choices(string.ascii_uppercase, k=3))
        num = ''.join(random.choices(string.digits, k=6))
        return f"{alpha}{num}"
    
    @staticmethod
    def validate_email(email):
        """
        Basic email validation
        
        Args:
            email (str): Email to validate
            
        Returns:
            bool: True if valid format, False otherwise
        """
        if not email or '@' not in email:
            return False
        parts = email.split('@')
        if len(parts) != 2:
            return False
        return '.' in parts[1]
    
    @staticmethod
    def validate_pin(pin):
        """
        Validate PIN format (must be 4 digits)
        
        Args:
            pin (int or str): PIN to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        pin_str = str(pin)
        return len(pin_str) == 4 and pin_str.isdigit()
    
    def create_account(self, name, age, email, pin):
        """
        Create a new bank account
        
        Args:
            name (str): Account holder's name
            age (int): Account holder's age
            email (str): Email address
            pin (int): 4-digit PIN
            
        Returns:
            tuple: (success: bool, message: str)
        """
        # Validation
        if not name or not name.strip():
            return False, "Name cannot be empty"
        
        if age < 18:
            return False, "You must be 18 or older to create an account"
        
        if age > 120:
            return False, "Please enter a valid age"
        
        if not self.validate_email(email):
            return False, "Please enter a valid email address"
        
        if not self.validate_pin(pin):
            return False, "PIN must be exactly 4 digits"
        
        # Generate unique account number
        account_no = self.generate_account_number()
        while self.db.account_exists(account_no):
            account_no = self.generate_account_number()
        
        # Create account
        account_info = {
            "Name": name.strip(),
            "Age": age,
            "Email": email.strip().lower(),
            "Pin_Hash": self.hash_pin(pin),
            "Account_No": account_no,
            "Balance": 0.0,
            "Created_Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Transaction_History": []
        }
        
        self.db.data.append(account_info)
        
        if self.db.save_data():
            return True, account_no
        return False, "Failed to save account. Please try again."
    
    def deposit_money(self, account_no, pin, amount):
        """
        Deposit money into account
        
        Args:
            account_no (str): Account number
            pin (int): PIN
            amount (float): Amount to deposit
            
        Returns:
            tuple: (success: bool, message: str)
        """
        pin_hash = self.hash_pin(pin)
        account = self.db.find_account(account_no, pin_hash)
        
        if not account:
            return False, "Invalid account number or PIN"
        
        if amount <= 0:
            return False, "Amount must be greater than 0"
        
        if amount > 50000:
            return False, "Cannot deposit more than ₹50,000 in a single transaction"
        
        # Process deposit
        account["Balance"] += amount
        
        # Add transaction record
        transaction = {
            "Type": "Deposit",
            "Amount": amount,
            "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Balance_After": account["Balance"]
        }
        account.setdefault("Transaction_History", []).append(transaction)
        
        if self.db.save_data():
            return True, f"Successfully deposited ₹{amount:,.2f}. New balance: ₹{account['Balance']:,.2f}"
        return False, "Failed to process deposit. Please try again."
    
    def withdraw_money(self, account_no, pin, amount):
        """
        Withdraw money from account
        
        Args:
            account_no (str): Account number
            pin (int): PIN
            amount (float): Amount to withdraw
            
        Returns:
            tuple: (success: bool, message: str)
        """
        pin_hash = self.hash_pin(pin)
        account = self.db.find_account(account_no, pin_hash)
        
        if not account:
            return False, "Invalid account number or PIN"
        
        if amount <= 0:
            return False, "Amount must be greater than 0"
        
        if account["Balance"] < amount:
            return False, f"Insufficient balance. Available: ₹{account['Balance']:,.2f}"
        
        if amount > 25000:
            return False, "Cannot withdraw more than ₹25,000 in a single transaction"
        
        # Process withdrawal
        account["Balance"] -= amount
        
        # Add transaction record
        transaction = {
            "Type": "Withdrawal",
            "Amount": amount,
            "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Balance_After": account["Balance"]
        }
        account.setdefault("Transaction_History", []).append(transaction)
        
        if self.db.save_data():
            return True, f"Successfully withdrawn ₹{amount:,.2f}. Remaining balance: ₹{account['Balance']:,.2f}"
        return False, "Failed to process withdrawal. Please try again."
    
    def get_account_details(self, account_no, pin):
        """
        Get account details
        
        Args:
            account_no (str): Account number
            pin (int): PIN
            
        Returns:
            tuple: (account: dict or None, message: str)
        """
        pin_hash = self.hash_pin(pin)
        account = self.db.find_account(account_no, pin_hash)
        
        if not account:
            return None, "Invalid account number or PIN"
        
        return account, "Success"
    
    def update_account(self, account_no, pin, name=None, email=None, new_pin=None):
        """
        Update account details
        
        Args:
            account_no (str): Account number
            pin (int): Current PIN
            name (str, optional): New name
            email (str, optional): New email
            new_pin (int, optional): New PIN
            
        Returns:
            tuple: (success: bool, message: str)
        """
        pin_hash = self.hash_pin(pin)
        account = self.db.find_account(account_no, pin_hash)
        
        if not account:
            return False, "Invalid account number or PIN"
        
        updated = False
        
        # Update name
        if name and name.strip():
            account["Name"] = name.strip()
            updated = True
        
        # Update email
        if email and email.strip():
            if self.validate_email(email):
                account["Email"] = email.strip().lower()
                updated = True
            else:
                return False, "Invalid email format"
        
        # Update PIN
        if new_pin:
            if self.validate_pin(new_pin):
                account["Pin_Hash"] = self.hash_pin(new_pin)
                updated = True
            else:
                return False, "New PIN must be exactly 4 digits"
        
        if not updated:
            return False, "No changes were made"
        
        if self.db.save_data():
            return True, "Account updated successfully"
        return False, "Failed to update account. Please try again."
    
    def delete_account(self, account_no, pin):
        """
        Delete account
        
        Args:
            account_no (str): Account number
            pin (int): PIN
            
        Returns:
            tuple: (success: bool, message: str)
        """
        pin_hash = self.hash_pin(pin)
        account = self.db.find_account(account_no, pin_hash)
        
        if not account:
            return False, "Invalid account number or PIN"
        
        # Check if account has balance
        if account.get("Balance", 0) > 0:
            return False, f"Cannot delete account with remaining balance of ₹{account['Balance']:,.2f}. Please withdraw all funds first."
        
        self.db.data.remove(account)
        
        if self.db.save_data():
            return True, "Account deleted successfully"
        return False, "Failed to delete account. Please try again."
    
    def get_transaction_history(self, account_no, pin, limit=10):
        """
        Get transaction history for an account
        
        Args:
            account_no (str): Account number
            pin (int): PIN
            limit (int): Maximum number of transactions to return
            
        Returns:
            tuple: (transactions: list or None, message: str)
        """
        pin_hash = self.hash_pin(pin)
        account = self.db.find_account(account_no, pin_hash)
        
        if not account:
            return None, "Invalid account number or PIN"
        
        transactions = account.get("Transaction_History", [])
        
        # Return most recent transactions (reversed)
        return list(reversed(transactions[-limit:])), "Success"