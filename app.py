import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(page_title="UIDAI Enrolment Insight Dashboard", layout="wide")

# Custom CSS to improve UI
st.markdown("""...""", unsafe_allow_html=True)

st.title("🇮🇳 UIDAI Aadhaar Enrolment: Predictive Governance Portal")
st.markdown("Developed by: **[Your Name/Team Name]** | ML Engineer")

# 2. Load the results
@st.cache_data
def load_data():
    # Make sure Phase 2 saved this file in the 'data/' folder
    df = pd.read_csv('data/results_with_forecast.csv')
    df['date'] = pd.to_datetime(df['date'])
    return df

try:
    df = load_data()

    # 3. Sidebar Filters
    st.sidebar.header("Filter Analytics")
    
    # Use the actual 'state' names for the dropdown
    state_list = sorted(df['state'].unique())
    selected_state = st.sidebar.selectbox("Select State", state_list)
    
    # Filter the data
    filtered_df = df[df['state'] == selected_state].sort_values('date')

    # 4. Top KPI Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        total_enrol = filtered_df['enrolment_count'].sum()
        st.metric("Actual Enrolments", f"{total_enrol:,}")
    with col2:
        forecasted = filtered_df['predicted_enrolment'].sum()
        st.metric("Model Forecasted", f"{forecasted:,.0f}")
    with col3:
        anomalies = (filtered_df['is_anomaly'] == 'Yes').sum()
        status = "Action Required" if anomalies > 0 else "Stable"
        st.metric("Anomalies Detected", anomalies, delta=status, delta_color="inverse")

    # 5. Visualizations
    st.divider()
    tab1, tab2 = st.tabs(["📈 Demand Forecasting", "🚨 Anomaly Analysis"])

    with tab1:
        st.subheader(f"Time-Series: Forecast vs. Reality in {selected_state}")
        fig = px.line(filtered_df, x='date', 
                      y=['enrolment_count', 'predicted_enrolment'],
                      labels={'value': 'Enrolment Count', 'variable': 'Legend'},
                      color_discrete_map={"enrolment_count": "#00CC96", "predicted_enrolment": "#EF553B"},
                      template="plotly_white")
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("District-wise Deviation Analysis")
        # Visualizing anomalies by district
        fig_map = px.scatter(filtered_df, x="district", y="enrolment_count",
                             color="is_anomaly", size="enrolment_count",
                             hover_data=['date'],
                             color_discrete_map={"Yes": "#EF553B", "No": "#636EFA"},
                             title=f"Spikes Detected in {selected_state} Districts")
        st.plotly_chart(fig_map, use_container_width=True)

    # 6. Summary Table & Download Option
    st.divider()
    st.subheader("📋 Final Summary Report")
    
    summary_table = filtered_df.groupby('district').agg({
        'enrolment_count': 'sum',
        'predicted_enrolment': 'sum',
        'is_anomaly': lambda x: (x == 'Yes').sum()
    }).rename(columns={'is_anomaly': 'Total Anomalies Detected'}).reset_index()

    st.dataframe(summary_table, use_container_width=True)

    # --- DOWNLOAD OPTION ---
    st.write("### 📥 Export Data for Jury Submission")
    
    # Convert dataframe to CSV for download
    csv = summary_table.to_csv(index=False).encode('utf-8')
    
    col_dl1, col_dl2 = st.columns([1, 4])
    with col_dl1:
        st.download_button(
            label="Download CSV Report",
            data=csv,
            file_name=f'UIDAI_Report_{selected_state}.csv',
            mime='text/csv',
        )
    with col_dl2:
        st.info("Tip: You can open the CSV in Excel and 'Save as PDF' for your final documentation.")

except FileNotFoundError:
    st.error("🚨 Error: 'results_with_forecast.csv' not found. Please run your Jupyter Notebook (Phase 1 & 2) to generate the data first!")
except Exception as e:
    st.error(f"An unexpected error occurred: {e}")