from pathlib import Path
import joblib
import pandas as pd
import streamlit as st
from features import engineer

st.set_page_config(page_title="Vehicle price lab", page_icon="🚘", layout="wide")
@st.cache_resource
def load_bundle():
    return joblib.load(Path(__file__).with_name("vehicle.joblib"))

bundle = load_bundle()
model, metrics = bundle["model"], bundle["metrics"]
fields, example = bundle["fields"], bundle["example"]
st.caption("DRF PROJECT 01   /   AUTOMOTIVE ANALYTICS")
st.title("Vehicle price lab")
st.write("Explore how vehicle specifications change the estimated price.")
estimate, results, about = st.tabs(["Price estimator", "Model performance", "Project notes"])
with estimate:
    inputs, report = st.columns([1.55,1],gap="large")
    values = {}
    sections = [
        ("Vehicle", {"brand":"Brand","carbody":"Body style","fueltypes":"Fuel","drivewheels":"Drive wheels",
        "horsepower":"Horsepower","curbweight":"Curb weight","enginesize":"Engine size","cylindernumber":"Cylinders"}),
        ("Engine and fuel", {"enginetype":"Engine type","fuelsystem":"Fuel system","aspiration":"Aspiration",
        "enginelocation":"Engine position","compressionratio":"Compression ratio","peakrpm":"Peak RPM",
        "boreratio":"Bore measure","stroke":"Stroke","citympg":"City MPG","highwaympg":"Highway MPG"}),
        ("Dimensions and other details", {"wheelbase":"Wheelbase","carlength":"Length","carwidth":"Width",
        "carheight":"Height","doornumbers":"Doors","symboling":"Risk rating"})]
    with inputs:
        st.caption("Start with an example vehicle. Edit any field to update the estimate.")
        for title, labels in sections:
            with st.expander(title, expanded=title=="Vehicle"):
                cols=st.columns(2)
                for i,(key,label) in enumerate(labels.items()):
                    options = fields[key]
                    with cols[i%2]:
                        if isinstance(options,list):
                            values[key]=st.selectbox(label, options,index=options.index(example[key]),key=key)
                        else:
                            values[key]=st.number_input(label,*options,value=float(example[key]),key=key)
        def reset():
            for key in fields:
                st.session_state.pop(key,None)
        st.button("Restore example",on_click=reset)
    x = engineer(pd.DataFrame([values],columns=list(fields)))
    price = model.predict(x)[0]
    with report:
        with st.container(border=True):
            st.caption("ESTIMATED PRICE")
            st.title(f"{price:,.0f}")
            st.write(f"{values['brand'].title()} · {values['carbody'].title()} · {values['horsepower']:g} hp")
            st.caption("In dataset price units. The source does not specify currency.")
            st.divider()
            st.metric("Average absolute test error",f"{metrics['MAE']:,.0f}")
            st.caption("This average across 45 cars is not a guarantee for an individual estimate.")
            st.download_button("Download estimate",x.assign(estimated_price=price).to_csv(index=False),
                               "estimate.csv","text/csv",type="primary")
        st.info("This educational model accepts combinations that may not exist in the market. Use the dataset’s original measurement units.")
with results:
    st.subheader("How well did the model predict prices?")
    for col,(label,value) in zip(st.columns(4),[("Test R²",f"{metrics['R2']:.4f}"),("MAE",f"{metrics['MAE']:,.2f}"),
        ("RMSE",f"{metrics['RMSE']:,.2f}"),("MAPE",f"{metrics['MAPE']:.2f}%")]):
        col.metric(label,value)
    st.write("160 training vehicles and 45 test vehicles. Matching cleaned vehicle names stayed in the same split.")
    st.subheader("Top ten model inputs")
    labels = [s.split('__',1)[-1].replace('_',' ').title() for s in model[0].get_feature_names_out()]
    importance = pd.Series(model[1].regressor_.feature_importances_*100,index=labels).nlargest(10)
    st.bar_chart(importance.rename("Importance (%)"),horizontal=True,sort=False,color="#087568")
    st.caption("Tree importance describes how the model used inputs. Correlated features can share importance.")
with about:
    st.subheader("From specifications to a price")
    st.write("The app calculates five features from 24 inputs. The pipeline scales numbers, encodes categories and uses 200 randomized trees to estimate log price. It converts the result back to the original price scale.")
    st.write("In grouped validation, the real training rows gave lower average absolute error than synthetic or combined rows. The deployed estimator uses real records only.")
    st.write("The original file describes 205 vehicles. It has no market dates or scrap grades. This demo cannot estimate current resale or scrap value.")
