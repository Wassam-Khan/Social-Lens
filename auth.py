import streamlit as st
import json
from pathlib import Path

# -----------------------------
# GUEST MODE IMPLEMENTATION
# -----------------------------

def start_guest_session():
    """
    Initializes a guest/demo session with mock analytics data.
    """
    st.session_state["auth"] = {
        "logged_in": True,
        "platform": "Guest",
        "username": "DemoUser",
        "token": "guest_token_123",
        "mode": "guest"
    }

    # Load mock data for Guest mode
    mock_path = Path("assets/mock_data.json")
    if mock_path.exists():
        with open(mock_path, "r") as f:
            mock_data = json.load(f)
        st.session_state["mock_data"] = mock_data
    else:
        st.session_state["mock_data"] = {
            "profile": {"username": "DemoUser", "followers": 1420, "following": 190},
            "posts": [],
            "insights": {}
        }

    st.success("🎉 Guest session started! Demo data loaded.")


# -----------------------------
# OAUTH PLACEHOLDERS
# -----------------------------

def login_with_facebook():
    """
    Placeholder for Facebook OAuth.
    Would handle redirect, token exchange, and Graph API auth.
    """
    st.info("🔒 Facebook login placeholder — not yet implemented.")
    # TODO: Integrate Facebook OAuth 2.0
    return None


def login_with_instagram():
    """
    Placeholder for Instagram OAuth.
    Would handle redirect, token exchange, and Graph API auth.
    """
    st.info("🔒 Instagram login placeholder — not yet implemented.")
    # TODO: Integrate Instagram OAuth 2.0
    return None


def logout_user():
    """
    Clears the session_state and logs out the user.
    """
    for key in ["auth", "mock_data"]:
        if key in st.session_state:
            del st.session_state[key]
    st.success("👋 You have been logged out.")
