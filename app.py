import streamlit as st
from auth import start_guest_session, login_with_facebook, login_with_instagram, logout_user
from api import instagram_api, facebook_api
from recommender.data_analyzer import analyze_instagram_data, analyze_facebook_data
from recommender import campaign_recommender
from utils.helpers import save_snapshot, load_snapshots
from utils import visualizer

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="SocialLens", layout="wide", initial_sidebar_state="expanded")

st.title("📊 SocialLens — Social Analytics Dashboard")

# -----------------------------
# SESSION STATE SETUP
# -----------------------------
if "auth" not in st.session_state:
    st.session_state["auth"] = {"logged_in": False}

# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------
st.sidebar.header("🔑 Authentication")

# Guest mode
if st.sidebar.button("Continue as Guest"):
    start_guest_session()

# OAuth placeholders
if st.sidebar.button("Login with Facebook"):
    login_with_facebook()

if st.sidebar.button("Login with Instagram"):
    login_with_instagram()

# Logout
if st.sidebar.button("Logout"):
    logout_user()

# -----------------------------
# MAIN APP CONTENT
# -----------------------------
auth = st.session_state.get("auth", {})

if auth.get("logged_in"):
    if auth.get("mode") == "guest":
        st.success(f"Welcome, {auth.get('username')} (Guest Mode)")

        # -----------------------------
        # PLATFORM SELECTION + ANALYTICS
        # -----------------------------
        st.sidebar.subheader("Choose Platform")
        platform = st.sidebar.radio("Select:", ["Instagram", "Facebook"])

        if platform == "Instagram":
            profile = instagram_api.get_profile()
            media = instagram_api.get_recent_media()
            insights = instagram_api.get_account_insights()

            result = analyze_instagram_data(profile, media, insights)
            summary, df = result["summary"], result["df"]

            # ---- VISUALIZATIONS ----
            visualizer.show_instagram_kpis(summary)
            visualizer.plot_engagement_trend(df, "instagram")
            visualizer.plot_impressions_vs_engagement(df, "instagram")
            visualizer.show_top_post(summary, "instagram")

            # ---- NEWLY INTEGRATED FEATURES ----
            if st.button("Save snapshot for trend history"):
                payload = save_snapshot(summary, df, platform="Instagram")
                st.success("Snapshot saved.")
                st.json(payload)

            suggestions = campaign_recommender.suggest_campaigns(summary, df, platform="instagram")
            st.subheader("Campaign Suggestions")
            for s in suggestions:
                st.markdown(f"**{s['title']}** — _score: {s['score']}_")
                st.write(s["reason"])
                st.write("Action:", s["action"])
                st.write("---")

            trend = campaign_recommender.trend_predictor(df, target="like_count", periods=7)
            st.subheader("Engagement Trend Forecast (next 7 days)")
            if trend["predictions"]:
                forecast_df = {
                    "date": trend["future_dates"],
                    "predicted_likes": trend["predictions"]
                }
                st.table(forecast_df)
                st.write("Model R²:", trend["r2"], "info:", trend["model_info"])
            else:
                st.info("Insufficient data for trend prediction.")

        else:
            page = facebook_api.get_page_profile()
            posts = facebook_api.get_page_posts()
            insights = facebook_api.get_page_insights()

            result = analyze_facebook_data(page, posts, insights)
            summary, df = result["summary"], result["df"]

            # ---- VISUALIZATIONS ----
            visualizer.show_facebook_kpis(summary)
            visualizer.plot_engagement_trend(df, "facebook")
            visualizer.plot_impressions_vs_engagement(df, "facebook")
            visualizer.show_top_post(summary, "facebook")

            # ---- NEWLY INTEGRATED FEATURES ----
            if st.button("Save snapshot for trend history (Facebook)"):
                payload = save_snapshot(summary, df, platform="Facebook")
                st.success("Snapshot saved.")
                st.json(payload)

            suggestions = campaign_recommender.suggest_campaigns(summary, df, platform="facebook")
            st.subheader("Campaign Suggestions")
            for s in suggestions:
                st.markdown(f"**{s['title']}** — _score: {s['score']}_")
                st.write(s["reason"])
                st.write("Action:", s["action"])
                st.write("---")

            trend = campaign_recommender.trend_predictor(df, target="reactions", periods=7)
            st.subheader("Engagement Trend Forecast (next 7 days)")
            if trend["predictions"]:
                forecast_df = {
                    "date": trend["future_dates"],
                    "predicted_reactions": trend["predictions"]
                }
                st.table(forecast_df)
                st.write("Model R²:", trend["r2"], "info:", trend["model_info"])
            else:
                st.info("Insufficient data for trend prediction.")

    else:
        st.success("✅ Logged in with live account (future step).")

else:
    st.info("👋 Please log in or continue as Guest to explore SocialLens.")
