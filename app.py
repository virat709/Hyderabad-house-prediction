import streamlit as st
import pandas as pd
import joblib
import os
from src.scraper import scrape_commonfloor
from src.preprocessing import preprocess_data
from src.model import train_model

MODEL_PATH = "data/model.pkl"

st.set_page_config(page_title="HydReal Estate Predictor", page_icon="🏠")

st.title("🏠 Hyderabad Real Estate Price Predictor")
st.write("Predict property prices based on **live** market data from CommonFloor.")

# Load Model
@st.cache_resource
def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    else:
        return None

model = load_model()

# Sidebar - Update Data
st.sidebar.header("Data Pipeline")
if st.sidebar.button("🔄 Scrape & Retrain (Live)"):
    with st.spinner("Scraping new data..."):
        scrape_commonfloor(pages=2) # Limit pages for demo speed
    with st.spinner("Processing & Retraining..."):
        preprocess_data()
        train_model()
    st.cache_resource.clear()
    model = load_model()
    st.sidebar.success("Model updated successfully!")

# Main Form
st.header("Predict Property Value")

if model:
    # Get location options from trained model's one-hot encoder or dataset
    # Loading raw data to get unique locations for dropdown
    try:
        df = pd.read_csv("data/processed_data.csv")
        locations = sorted(df['Location'].unique())
    except:
        locations = ["Other"]

    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        with col1:
            area = st.number_input("Area (sq.ft)", min_value=100, max_value=10000, value=1200)
            bhk = st.number_input("BHK", min_value=0, max_value=6, value=2)
        with col2:
            location = st.selectbox("Location", locations)
        
        submitted = st.form_submit_button("Predict Price")
        
        if submitted:
            # Create DataFrame for prediction
            input_data = pd.DataFrame({
                'Area_Clean': [area], 
                'BHK_Clean': [bhk], 
                'Location': [location]
            })
            
            try:
                prediction = model.predict(input_data)[0]
                
                # Format output
                if prediction >= 10000000:
                    pred_str = f"₹ {prediction/10000000:.2f} Cr"
                else:
                    pred_str = f"₹ {prediction/100000:.2f} Lakhs"
                
                st.success(f"Estimated Price: **{pred_str}**")
            except Exception as e:
                st.error(f"Error in prediction: {e}")
                st.warning("Ensure the location exists in the training data or is handled by the model.")

else:
    st.warning("Model not found. Please click 'Scrape & Retrain' in the sidebar to initialize.")

# Show recent data
st.markdown("---")
st.subheader("Recent Market Listings")
try:
    if os.path.exists("data/hyderabad_real_estate_raw.csv"):
        raw_df = pd.read_csv("data/hyderabad_real_estate_raw.csv")
        st.dataframe(raw_df[['Title', 'Price', 'Area', 'Location']].head(10))
except Exception:
    st.info("No data available.")
