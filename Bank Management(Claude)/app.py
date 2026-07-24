"""
app.py - Streamlit UI for Bank Management System
Run with: streamlit run app.py
"""

import streamlit as st
from bank import BankDatabase, BankAccount


def init_session_state():
    """Initialize session state variables"""
    if 'db' not in st.session_state:
        st.session_state.db = BankDatabase()
        st.session_state.bank = BankAccount(st.session_state.db)
    
    if 'show_account_details' not in st.session_state:
        st.session_state.show_account_details = False


def apply_custom_css():
    """Apply custom CSS styling"""
    st.markdown("""
        <style>
        /* Main styling */
        .main-header {
            font-size: 3rem;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
            font-weight: bold;
        }
        
        /* Card styling */
        .stMetric {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
        }
        
        /* Success/Error boxes */
        .success-box {
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #d4edda;
            border-left: 5px solid #28a745;
            color: #155724;
            margin: 1rem 0;
        }
        
        .error-box {
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #f8d7da;
            border-left: 5px solid #dc3545;
            color: #721c24;
            margin: 1rem 0;
        }
        
        /* Button styling */
        .stButton>button {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-weight: bold;
            border: none;
            padding: 0.75rem;
            border-radius: 8px;
            transition: transform 0.2s;
        }
        
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
        }
        
        /* Transaction item styling */
        .transaction-item {
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 8px;
            margin: 0.5rem 0;
            border-left: 4px solid #667eea;
        }
        </style>
    """, unsafe_allow_html=True)


def validate_pin_input(pin_str):
    """Validate PIN string"""
    if not pin_str:
        return False, "PIN is required"
    if not pin_str.isdigit():
        return False, "PIN must contain only digits"
    if len(pin_str) != 4:
        return False, "PIN must be exactly 4 digits"
    return True, ""


def create_account_ui():
    """UI for creating a new account"""
    st.header("📝 Create New Account")
    st.markdown("---")
    
    with st.form("create_account_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name*", placeholder="Enter your full name")
            age = st.number_input("Age*", min_value=1, max_value=120, value=18)
        
        with col2:
            email = st.text_input("Email*", placeholder="example@email.com")
            pin = st.text_input("4-Digit PIN*", type="password", placeholder="Enter 4-digit PIN")
        
        st.caption("ℹ️ PIN must be exactly 4 digits")
        
        st.markdown("---")
        submitted = st.form_submit_button("🎯 Create Account", use_container_width=True)
        
        if submitted:
            if not all([name, email, pin]):
                st.error("❌ Please fill in all required fields")
            else:
                # Validate PIN
                pin_valid, pin_error = validate_pin_input(pin)
                if not pin_valid:
                    st.error(f"❌ {pin_error}")
                else:
                    pin_int = int(pin)
                    success, message = st.session_state.bank.create_account(
                        name, age, email, pin_int
                    )
                    
                    if success:
                        st.success("✅ Account Created Successfully!")
                        st.info(f"**🎫 Your Account Number:** `{message}`")
                        st.warning("⚠️ Please save your account number securely!")
                        st.balloons()
                    else:
                        st.error(f"❌ {message}")


def deposit_money_ui():
    """UI for depositing money"""
    st.header("💵 Deposit Money")
    st.markdown("---")
    
    with st.form("deposit_form", clear_on_submit=True):
        account_no = st.text_input("Account Number*", placeholder="ABC123456")
        pin = st.text_input("PIN*", type="password", placeholder="Enter your 4-digit PIN")
        amount = st.number_input("Amount to Deposit (₹)*", min_value=0.0, step=100.0, 
                                format="%.2f")
        
        st.info("💡 Maximum deposit limit: ₹50,000 per transaction")
        
        st.markdown("---")
        submitted = st.form_submit_button("💰 Deposit", use_container_width=True)
        
        if submitted:
            if not all([account_no, pin]) or amount <= 0:
                st.error("❌ Please fill in all fields with valid values")
            else:
                pin_valid, pin_error = validate_pin_input(pin)
                if not pin_valid:
                    st.error(f"❌ {pin_error}")
                else:
                    pin_int = int(pin)
                    success, message = st.session_state.bank.deposit_money(
                        account_no, pin_int, amount
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                        st.balloons()
                    else:
                        st.error(f"❌ {message}")


def withdraw_money_ui():
    """UI for withdrawing money"""
    st.header("💸 Withdraw Money")
    st.markdown("---")
    
    with st.form("withdraw_form", clear_on_submit=True):
        account_no = st.text_input("Account Number*", placeholder="ABC123456")
        pin = st.text_input("PIN*", type="password", placeholder="Enter your 4-digit PIN")
        amount = st.number_input("Amount to Withdraw (₹)*", min_value=0.0, step=100.0,
                                format="%.2f")
        
        st.info("💡 Maximum withdrawal limit: ₹25,000 per transaction")
        
        st.markdown("---")
        submitted = st.form_submit_button("💵 Withdraw", use_container_width=True)
        
        if submitted:
            if not all([account_no, pin]) or amount <= 0:
                st.error("❌ Please fill in all fields with valid values")
            else:
                pin_valid, pin_error = validate_pin_input(pin)
                if not pin_valid:
                    st.error(f"❌ {pin_error}")
                else:
                    pin_int = int(pin)
                    success, message = st.session_state.bank.withdraw_money(
                        account_no, pin_int, amount
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")


def view_account_ui():
    """UI for viewing account details"""
    st.header("👤 View Account Details")
    st.markdown("---")
    
    with st.form("view_account_form"):
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account Number*", placeholder="ABC123456")
        with col2:
            pin = st.text_input("PIN*", type="password", placeholder="Enter your 4-digit PIN")
        
        submitted = st.form_submit_button("🔍 View Details", use_container_width=True)
        
        if submitted:
            if not all([account_no, pin]):
                st.error("❌ Please fill in all fields")
            else:
                pin_valid, pin_error = validate_pin_input(pin)
                if not pin_valid:
                    st.error(f"❌ {pin_error}")
                else:
                    pin_int = int(pin)
                    account, message = st.session_state.bank.get_account_details(
                        account_no, pin_int
                    )
                    
                    if account:
                        st.success("✅ Account Found!")
                        st.markdown("---")
                        
                        # Account Information
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("👤 Account Holder", account.get("Name"))
                            st.metric("📧 Email", account.get("Email"))
                        
                        with col2:
                            st.metric("🎫 Account Number", account.get("Account_No"))
                            st.metric("🎂 Age", account.get("Age"))
                        
                        with col3:
                            balance = account.get('Balance', 0)
                            st.metric("💰 Current Balance", f"₹{balance:,.2f}")
                            st.metric("📅 Created On", account.get("Created_Date", "N/A")[:10])
                        
                        # Transaction History
                        st.markdown("---")
                        st.subheader("📊 Recent Transactions")
                        
                        transactions = account.get("Transaction_History", [])
                        if transactions:
                            # Show last 10 transactions
                            for txn in reversed(transactions[-10:]):
                                txn_type = txn.get('Type', 'Unknown')
                                emoji = "💵" if txn_type == "Deposit" else "💸"
                                color = "green" if txn_type == "Deposit" else "red"
                                
                                with st.expander(f"{emoji} {txn_type} - {txn.get('Date', 'N/A')}"):
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.write(f"**Amount:** ₹{txn.get('Amount', 0):,.2f}")
                                    with col2:
                                        st.write(f"**Balance After:** ₹{txn.get('Balance_After', 0):,.2f}")
                        else:
                            st.info("📝 No transactions yet")
                    else:
                        st.error(f"❌ {message}")


def update_account_ui():
    """UI for updating account details"""
    st.header("✏️ Update Account Details")
    st.markdown("---")
    
    st.info("ℹ️ **Note:** Leave fields blank to keep current values. You cannot change Age or Account Number.")
    
    with st.form("update_account_form"):
        st.subheader("Authentication")
        col1, col2 = st.columns(2)
        with col1:
            account_no = st.text_input("Account Number*", placeholder="ABC123456")
        with col2:
            current_pin = st.text_input("Current PIN*", type="password", placeholder="Enter current PIN")
        
        st.markdown("---")
        st.subheader("Update Information")
        
        new_name = st.text_input("New Name", placeholder="Leave blank to keep current")
        new_email = st.text_input("New Email", placeholder="Leave blank to keep current")
        new_pin = st.text_input("New PIN (4 digits)", type="password",
                               placeholder="Leave blank to keep current")
        
        st.caption("ℹ️ New PIN must be exactly 4 digits if provided")
        
        st.markdown("---")
        submitted = st.form_submit_button("💾 Update Account", use_container_width=True)
        
        if submitted:
            if not all([account_no, current_pin]):
                st.error("❌ Account number and current PIN are required")
            else:
                # Validate current PIN
                pin_valid, pin_error = validate_pin_input(current_pin)
                if not pin_valid:
                    st.error(f"❌ Current {pin_error}")
                else:
                    # Validate new PIN if provided
                    new_pin_int = None
                    if new_pin:
                        pin_valid, pin_error = validate_pin_input(new_pin)
                        if not pin_valid:
                            st.error(f"❌ New {pin_error}")
                            return
                        new_pin_int = int(new_pin)
                    
                    current_pin_int = int(current_pin)
                    
                    success, message = st.session_state.bank.update_account(
                        account_no, current_pin_int,
                        name=new_name if new_name else None,
                        email=new_email if new_email else None,
                        new_pin=new_pin_int
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                        if new_pin:
                            st.warning("🔒 PIN has been changed. Please use your new PIN for future transactions.")
                    else:
                        st.error(f"❌ {message}")


def delete_account_ui():
    """UI for deleting account"""
    st.header("🗑️ Delete Account")
    st.markdown("---")
    
    st.error("⚠️ **WARNING:** This action is permanent and cannot be undone!")
    st.warning("💡 Note: Accounts with remaining balance cannot be deleted. Please withdraw all funds first.")
    
    with st.form("delete_account_form"):
        account_no = st.text_input("Account Number*", placeholder="ABC123456")
        pin = st.text_input("PIN*", type="password", placeholder="Enter your 4-digit PIN")
        
        st.markdown("---")
        confirm = st.checkbox("✅ I understand this action is permanent and cannot be undone")
        
        st.markdown("---")
        submitted = st.form_submit_button("🗑️ Delete Account Permanently", 
                                         use_container_width=True,
                                         type="primary")
        
        if submitted:
            if not confirm:
                st.error("❌ Please confirm that you want to delete the account")
            elif not all([account_no, pin]):
                st.error("❌ Please fill in all fields")
            else:
                pin_valid, pin_error = validate_pin_input(pin)
                if not pin_valid:
                    st.error(f"❌ {pin_error}")
                else:
                    pin_int = int(pin)
                    success, message = st.session_state.bank.delete_account(
                        account_no, pin_int
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                        st.session_state.db.load_data()  # Reload data
                        st.balloons()
                    else:
                        st.error(f"❌ {message}")


def main():
    """Main application function"""
    # Page configuration
    st.set_page_config(
        page_title="Bank Management System",
        page_icon="🏦",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state and apply styling
    init_session_state()
    apply_custom_css()
    
    # Header
    st.markdown('<h1 class="main-header">🏦 Bank Management System</h1>', 
                unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #7f8c8d; font-size: 1.2rem;'>Secure • Fast • Reliable</p>", 
                unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.title("🎯 Navigation")
        st.markdown("---")
        
        menu = st.radio(
            "Select Operation",
            ["📝 Create Account", 
             "💵 Deposit Money", 
             "💸 Withdraw Money",
             "👤 View Account Details", 
             "✏️ Update Account", 
             "🗑️ Delete Account"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Statistics
        st.subheader("📊 System Statistics")
        total_accounts = st.session_state.db.get_total_accounts()
        total_balance = st.session_state.db.get_total_balance()
        
        st.metric("Total Accounts", total_accounts)
        st.metric("Total Balance", f"₹{total_balance:,.2f}")
        
        st.markdown("---")
        
        # Help section
        with st.expander("❓ Help & Info"):
            st.markdown("""
            **Quick Guide:**
            - 📝 Create a new account (Age 18+)
            - 💵 Deposit up to ₹50,000 per transaction
            - 💸 Withdraw up to ₹25,000 per transaction
            - 👤 View your account details anytime
            - ✏️ Update your information
            - 🗑️ Delete your account (zero balance required)
            
            **Security:**
            - All PINs are encrypted
            - Your data is stored securely
            - Never share your PIN
            """)
        
        st.markdown("---")
        st.caption("💡 Made with Streamlit")
    
    # Main content based on menu selection
    if menu == "📝 Create Account":
        create_account_ui()
    elif menu == "💵 Deposit Money":
        deposit_money_ui()
    elif menu == "💸 Withdraw Money":
        withdraw_money_ui()
    elif menu == "👤 View Account Details":
        view_account_ui()
    elif menu == "✏️ Update Account":
        update_account_ui()
    elif menu == "🗑️ Delete Account":
        delete_account_ui()


if __name__ == "__main__":
    main()