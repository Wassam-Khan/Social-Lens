# utils/visualizer.py
import streamlit as st
import plotly.express as px

# -----------------------------
# KPI / METRIC CARDS
# -----------------------------

def show_instagram_kpis(summary):
    cols = st.columns(4)
    cols[0].metric("Followers", summary.get("followers", 0))
    cols[1].metric("Engagement Rate", f"{summary.get('engagement_rate', 0)}%")
    cols[2].metric("Avg Likes", f"{summary.get('avg_likes', 0):.0f}")
    cols[3].metric("Avg Reach", f"{summary.get('avg_reach', 0):.0f}")


def show_facebook_kpis(summary):
    cols = st.columns(4)
    cols[0].metric("Followers", summary.get("followers", 0))
    cols[1].metric("Engagement Rate", f"{summary.get('engagement_rate', 0)}%")
    cols[2].metric("Avg Reactions", f"{summary.get('avg_reactions', 0):.0f}")
    cols[3].metric("Avg Impressions", f"{summary.get('avg_impressions', 0):.0f}")


# -----------------------------
# CHARTS
# -----------------------------

def plot_engagement_trend(df, platform="instagram"):
    if df.empty:
        st.warning("No data to plot.")
        return

    if platform == "instagram":
        fig = px.line(df, x="timestamp", y="like_count", title="Instagram Likes Over Time")
    else:
        fig = px.line(df, x="created_time", y="reactions", title="Facebook Reactions Over Time")
    st.plotly_chart(fig, use_container_width=True)


def plot_impressions_vs_engagement(df, platform="instagram"):
    if df.empty:
        return

    if platform == "instagram":
        color_col = "media_type" if "media_type" in df.columns else None

        fig = px.scatter(
            df,
            x="reach",
            y="like_count",
            size="comments_count",
            color=color_col,
            title="Impressions vs Engagement (Instagram)"
        )
    else:
        fig = px.scatter(
            df,
            x="impressions",
            y="reactions",
            size="comments",
            color="type",
            title="Impressions vs Engagement (Facebook)"
        )
    st.plotly_chart(fig, use_container_width=True)


# -----------------------------
# TEXT SECTIONS
# -----------------------------

def show_top_post(summary, platform="instagram"):
    st.subheader("🔥 Top Performing Post")
    if platform == "instagram":
        st.write(f"**Caption:** {summary.get('top_post_caption')}  ")
        st.write(f"❤️ Likes: {summary.get('top_post_likes')}")
    else:
        st.write(f"**Message:** {summary.get('top_post_message')}  ")
        st.write(f"👍 Reactions: {summary.get('top_post_reactions')}")
