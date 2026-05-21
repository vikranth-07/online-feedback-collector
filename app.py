import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Online Feedback Collector",
    page_icon="⭐",
    layout="wide"
)

#CSS

st.markdown("""
<style>

.main {
    background-color: #0f172a;
}

.stApp {
    background: linear-gradient(to right, #0f172a, #1e293b);
    color: white;
}

h1, h2, h3 {
    color: white;
}

[data-testid="metric-container"] {
    background-color: #1e293b;
    border: 1px solid #334155;
    padding: 15px;
    border-radius: 15px;
    text-align: center;
    color: white;
}

.stButton>button {
    width: 100%;
    background: linear-gradient(to right, #2563eb, #7c3aed);
    color: white;
    border-radius: 10px;
    height: 3em;
    border: none;
    font-size: 16px;
    font-weight: bold;
}

.stTextInput>div>div>input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #1e293b;
    color: white;
    border-radius: 10px;
}

.block-container {
    padding-top: 2rem;
}

.feedback-card {
    background-color: #1e293b;
    padding: 25px;
    border-radius: 20px;
    box-shadow: 0px 0px 20px rgba(0,0,0,0.3);
}

.sidebar .sidebar-content {
    background-color: #111827;
}

</style>
""", unsafe_allow_html=True)

# DATABASE CONNECTION
conn = sqlite3.connect('database.db', check_same_thread=False)
cursor = conn.cursor()

# CREATE TABLE
cursor.execute('''
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    rating INTEGER,
    category TEXT,
    message TEXT
)
''')

conn.commit()

# SIDEBAR
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go To",
    ["Submit Feedback", "Admin Dashboard"]
)

# FEEDBACK FORM PAGE

if page == "Submit Feedback":

    st.title("⭐ Online Feedback Collector")

    st.write("Please provide your valuable feedback.")

    with st.form("feedback_form"):

        name = st.text_input("Enter Your Name")

        email = st.text_input("Enter Your Email")

        category = st.selectbox(
            "Select Feedback Category",
            [
                "Website",
                "Product",
                "Service",
                "Support",
                "Other"
            ]
        )

        rating = st.slider(
            "Rate Us",
            1,
            5
        )

        message = st.text_area(
            "Write Your Feedback"
        )

        submit = st.form_submit_button(
            "Submit Feedback"
        )

        if submit:

            if name == "" or email == "" or message == "":

                st.error("⚠ Please fill all fields.")

            else:

                cursor.execute(
                    '''
                    INSERT INTO feedback
                    (name, email, rating, category, message)
                    VALUES (?, ?, ?, ?, ?)
                    ''',
                    (
                        name,
                        email,
                        rating,
                        category,
                        message
                    )
                )

                conn.commit()

                st.success("Feedback Submitted Successfully!")

# ADMIN DASHBOARD

elif page == "Admin Dashboard":

    st.title("📊 Admin Analytics Dashboard")

    # LOAD DATA
    df = pd.read_sql_query(
        "SELECT * FROM feedback",
        conn
    )

    # CHECK EMPTY
    if df.empty:

        st.warning("⚠ No feedback available.")

    else:

        # METRICS
        total_feedback = len(df)

        avg_rating = round(
            df["rating"].mean(),
            2
        )

        highest_category = (
            df["category"]
            .value_counts()
            .idxmax()
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Feedback",
            total_feedback
        )

        col2.metric(
            "Average Rating",
            avg_rating
        )

        col3.metric(
            "Top Category",
            highest_category
        )

        st.divider()

        # TABLE
        st.subheader("📋 Feedback Records")

        st.dataframe(df)

        st.divider()

        # RATING CHART
        st.subheader("⭐ Rating Distribution")

        rating_chart = px.histogram(
            df,
            x="rating",
            nbins=5,
            title="Ratings Overview"
        )

        st.plotly_chart(
            rating_chart,
            use_container_width=True
        )

        # CATEGORY CHART
        st.subheader("📌 Category Distribution")

        category_chart = px.pie(
            df,
            names="category",
            title="Feedback Categories"
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True
        )

        st.divider()

        # SEARCH FEATURE
        st.subheader("🔍 Search Feedback")

        search = st.text_input(
            "Search by Name"
        )

        if search:

            filtered_df = df[
                df["name"]
                .str.contains(search, case=False)
            ]

            st.dataframe(filtered_df)

        st.divider()


        st.subheader("🗑 Delete Feedback")

        feedback_id = st.number_input(
            "Enter Feedback ID",
            min_value=1,
            step=1
        )

        if st.button("Delete Feedback"):

            cursor.execute(
                "DELETE FROM feedback WHERE id=?",
                (feedback_id,)
            )

            conn.commit()

            st.success("Feedback Deleted Successfully!")

st.markdown("""
<hr>
<center>
<p style="color:gray;">
Developed By Sai Vikranth Goud❤️ 
</p>
</center>
""", unsafe_allow_html=True)

conn.close()
