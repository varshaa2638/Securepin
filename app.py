
import streamlit as st
import json
import os
import crypto  # This imports your crypto.py file

USERS_DB_FILE = "users.json"
VAULT_DIR = "user_vaults"
COLOR_OPTIONS = ["🔴", "🟢", "🔵", "🟡", "🟣", "🟠", "⚫", "⚪", "🟤"]


def load_user_db():
    """Loads the user database file."""
    if os.path.exists(USERS_DB_FILE):
        try:
            with open(USERS_DB_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_user_db(db):
    """Saves the user database file."""
    with open(USERS_DB_FILE, "w") as f:
        json.dump(db, f, indent=4)


def get_user_vault_path(username):
    # Make sure the vault directory exists
    os.makedirs(VAULT_DIR, exist_ok=True)
    return os.path.join(VAULT_DIR, f"{username}_vault.bin")


def numbers_to_string(n1, n2, n3):
    """Converts the three secret numbers into a stable password string."""
    return f"{n1}-{n2}-{n3}"


def colors_to_string(color_list):
    """Converts the list of colors to a stable password string."""
    return "-".join(color_list)


def main():
    st.set_page_config(page_title="SecurePIN", page_icon="🔐")

    # Initialize session state variables
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'screen' not in st.session_state:
        st.session_state.screen = "welcome" 
    if 'username' not in st.session_state:
        st.session_state.username = ""
    
  
    if st.session_state.logged_in:
        show_vault_screen()
    else:
        if st.session_state.screen == "welcome":
            show_welcome_screen()
        elif st.session_state.screen == "register":
            show_register_screen()
        elif st.session_state.screen == "login":
            show_login_screen()

def show_welcome_screen():
    st.title("🔐 Welcome to SecurePIN")
    st.subheader("Your Personal, Encrypted PIN Manager")

    users_db = load_user_db()
    
    username = st.text_input("Enter your username")
    
    col1, col2 = st.columns(2)
    
    if col1.button("Login"):
        if username in users_db:
            st.session_state.username = username
            st.session_state.screen = "login"
            st.rerun()
        else:
            st.error("Username not found. Please register.")

    if col2.button("Register New User"):
        if not username:
            st.error("Please enter a username to register.")
        elif username in users_db:
            st.error("Username already taken. Please choose another or log in.")
        else:
            st.session_state.username = username
            st.session_state.screen = "register"
            st.rerun()

def show_register_screen():
    st.title(f"Register: {st.session_state.username}")
    st.info("First, choose your secure login method.")

    login_type = st.radio(
        "Select your password type:",
        [" Secret Numbers (Personal & Easy to Remember)", " Color Pattern (High-Security & Visual)"],
        key="login_type"
    )
    
    st.divider()

    password = None
    
    if "Secret Numbers" in login_type:
        password = show_setup_screen_numbers()
        login_method = "numbers"
    else:
        password = show_setup_screen_color()
        login_method = "color"

    if st.button("Complete Registration"):
        if not password:
            st.error("Please set your password before completing registration.")
        else:
            # 1. Create the new user in the database
            users_db = load_user_db()
            users_db[st.session_state.username] = {"login_method": login_method}
            save_user_db(users_db)
            
            # 2. Create their empty, encrypted vault
            initial_vault = {"pins": []}
            encrypted_vault = crypto.encrypt(password, initial_vault)
            
            if encrypted_vault:
                vault_path = get_user_vault_path(st.session_state.username)
                with open(vault_path, "w") as f:
                    json.dump(encrypted_vault, f)
                
                st.success("Registration complete!")
                st.balloons()
                st.info("You will now be returned to the welcome screen to log in.")
                if st.button("Go to Login"):
                    st.session_state.screen = "welcome"
                    st.session_state.username = ""
                    st.rerun()
            else:
                st.error("A fatal error occurred. Could not create vault.")

def show_setup_screen_numbers():
    """Handles the UI for setting up a "Secret Numbers" password."""
    st.subheader("Secret Numbers Setup")
    st.warning("Enter 3 secret numbers. This will be your password. **Do not forget them.**")
    
    n1 = st.text_input("Secret Number 1 (e.g., your favorite number)", type="password")
    n2 = st.text_input("Secret Number 2 (e.g., your house number)", type="password")
    n3 = st.text_input("Secret Number 3 (e.g., last 2 digits of your phone number)", type="password")
    
    if n1 and n2 and n3:
        return numbers_to_string(n1, n2, n3)
    return None

def show_setup_screen_color():
    """Handles the UI for setting up a 5-color pattern password."""
    st.subheader("Color Pattern Setup")
    st.warning("Choose a 5-color sequence. This will be your password. **Do not forget it.**")
    
    # 5-column layout
    cols = st.columns(5)
    c1 = cols[0].selectbox("1", COLOR_OPTIONS, index=None, placeholder="1")
    c2 = cols[1].selectbox("2", COLOR_OPTIONS, index=None, placeholder="2")
    c3 = cols[2].selectbox("3", COLOR_OPTIONS, index=None, placeholder="3")
    c4 = cols[3].selectbox("4", COLOR_OPTIONS, index=None, placeholder="4")
    c5 = cols[4].selectbox("5", COLOR_OPTIONS, index=None, placeholder="5")
    
    # Check for 5 colors
    if c1 and c2 and c3 and c4 and c5:
        return colors_to_string([c1, c2, c3, c4, c5])
    return None

# --- 3. Login Screen ---
def show_login_screen():
    st.title(f"Login: {st.session_state.username}")
    
    users_db = load_user_db()
    user_data = users_db.get(st.session_state.username)
    if not user_data:
        st.error("User not found. Please go back and register.")
        if st.button("Back to Welcome"):
            st.session_state.screen = "welcome"
            st.rerun()
        return
        
    login_method = user_data["login_method"]
    
    password = None
    
    if login_method == "numbers":
        password = show_login_screen_numbers()
    else:
        password = show_login_screen_color()

    if st.button("Unlock Vault"):
        if not password:
            st.error("Please enter your password.")
        else:
            # Try to decrypt the user's vault
            vault_path = get_user_vault_path(st.session_state.username)
            if not os.path.exists(vault_path):
                st.error("Critical error: Vault file not found!")
                return
                
            with open(vault_path, "r") as f:
                encrypted_data = json.load(f)
            
            decrypted_data = crypto.decrypt(password, encrypted_data)
            
            if decrypted_data is not None:
                st.session_state.logged_in = True
                st.session_state.decrypted_vault = decrypted_data
                st.session_state.current_password = password 
                st.rerun()
            else:
                st.error("Access Denied! Password was incorrect.")

def show_login_screen_numbers():
    """Handles the UI for "Secret Numbers" login."""
    st.info("Enter your 3 secret numbers to unlock.")
    n1 = st.text_input("Secret Number 1", type="password")
    n2 = st.text_input("Secret Number 2", type="password")
    n3 = st.text_input("Secret Number 3", type="password")

    if n1 and n2 and n3:
        return numbers_to_string(n1, n2, n3)
    return None

def show_login_screen_color():
    """Handles the UI for 5-color pattern login."""
    st.info("Enter your 5-color sequence to unlock.")
    
    # 5-column layout
    cols = st.columns(5)
    c1 = cols[0].selectbox("1", COLOR_OPTIONS, index=None, placeholder="1")
    c2 = cols[1].selectbox("2", COLOR_OPTIONS, index=None, placeholder="2")
    c3 = cols[2].selectbox("3", COLOR_OPTIONS, index=None, placeholder="3")
    c4 = cols[3].selectbox("4", COLOR_OPTIONS, index=None, placeholder="4")
    c5 = cols[4].selectbox("5", COLOR_OPTIONS, index=None, placeholder="5")
    
    # Check for 5 colors
    if c1 and c2 and c3 and c4 and c5:
        return colors_to_string([c1, c2, c3, c4, c5])
    return None

# --- 4. Vault Screen (Logged In) ---
# ***** THIS IS THE UPDATED FUNCTION *****
def show_vault_screen():
    username = st.session_state.username
    st.sidebar.title(f"Welcome, {username}!")
    
    if st.sidebar.button("Logout"):
        # Clear all session state on logout
        for key in st.session_state.keys():
            del st.session_state[key]
        st.rerun()
    
    st.title("🔐 Your Secure PINs")

    # --- NEW UI: Add the popover button at the top ---
    with st.popover("➕ Add New PIN"):
        with st.form("new_pin_form", clear_on_submit=True):
            pin_name = st.text_input("Name (e.g., 'HDFC Bank')")
            pin_number = st.text_input("PIN / Secret Number", type="password")
            
            # Form button
            submitted = st.form_submit_button("Save to Vault")
            if submitted:
                if not pin_name or not pin_number:
                    st.warning("Please fill in both fields.")
                else:
                    add_new_pin(pin_name, pin_number)
                    st.rerun() # Rerun to show the new PIN in the list

    st.divider() # Add a divider for style

    # --- Display existing PINs ---
    if not st.session_state.decrypted_vault["pins"]:
        st.info("Your vault is empty. Click '➕ Add New PIN' above to add one.") # Updated text

    for i, pin_entry in enumerate(st.session_state.decrypted_vault["pins"]):
        with st.expander(f"**{pin_entry['name']}**"):
            st.subheader(f"`{pin_entry['pin']}`")
            if st.button(f"Delete '{pin_entry['name']}'", key=f"del_{i}"):
                delete_pin_entry(i)
                st.rerun()

    # The old form at the bottom is now gone.

def add_new_pin(name, pin):
    """Adds a new pin entry to the user's vault and re-encrypts."""
    new_entry = {"name": name, "pin": pin}
    st.session_state.decrypted_vault["pins"].append(new_entry)
    
    password = st.session_state.current_password
    new_encrypted_vault = crypto.encrypt(password, st.session_state.decrypted_vault)
    
    if new_encrypted_vault:
        vault_path = get_user_vault_path(st.session_state.username)
        with open(vault_path, "w") as f:
            json.dump(new_encrypted_vault, f)
        st.success(f"PIN for '{name}' saved!")
    else:
        st.error("Failed to save the new PIN.")

def delete_pin_entry(index):
    """Deletes a pin entry and re-encrypts."""
    st.session_state.decrypted_vault["pins"].pop(index)
    
    password = st.session_state.current_password
    new_encrypted_vault = crypto.encrypt(password, st.session_state.decrypted_vault)
    
    if new_encrypted_vault:
        vault_path = get_user_vault_path(st.session_state.username)
        with open(vault_path, "w") as f:
            json.dump(new_encrypted_vault, f)
        st.success("Entry deleted.")
    else:
        st.error("Failed to delete the entry.")


if __name__ == "__main__":
    main()