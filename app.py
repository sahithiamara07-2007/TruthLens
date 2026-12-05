import streamlit as st
from google import genai
from google.genai import types
import requests

st.set_page_config(
    page_title="TruthLens",
    page_icon="🔍",
    layout="wide"
)

# Connect Gemini
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)
def search_fact_checks(query, language):

    url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"

    params = {
        "query": query,
        "key": st.secrets["FACTCHECK_API_KEY"],
        "pageSize": 5,
        "languageCode": "te" if language == "Telugu" else "en"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    return response.json().get("claims", [])
if st.button("Check Truth"):
    if text:
        result = fact_check_search(text)

        if result and "claims" in result:
            for claim in result["claims"]:
                st.subheader(claim.get("text", "Claim"))

                for review in claim.get("claimReview", []):
                    st.write("Publisher:", review.get("publisher", {}).get("name"))
                    st.write("Rating:", review.get("textualRating"))
                    st.write("Source:", review.get("url"))
        else:
            st.warning("No fact-check results found.")
    else:
        st.warning("Please enter some information.")

st.title("🔍 TruthLens")
st.subheader("AI-Powered Multilingual Information Verification")

st.write("Verify before you trust. Think before you share.")

st.divider()

language = st.selectbox(
    "Choose your language",
    ["English", "Telugu"]
)

st.subheader("Check Your Information")

input_type = st.radio(
    "Choose input type",
    ["Text Message", "Image / Screenshot"]
)

claim = ""
uploaded_file = None

if input_type == "Text Message":
    claim = st.text_area(
        "Paste your news or message here",
        placeholder="Enter information to verify...",
        height=180
    )

else:
    uploaded_file = st.file_uploader(
        "Upload an image or screenshot",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file:
        st.image(uploaded_file, width=400)

if st.button("🔍 Verify Information"):

    if input_type == "Text Message" and claim.strip():

        prompt = f"""
        You are an information analysis assistant.

        Analyze the following claim in {language}.

        Claim: {claim}

        Give your response in this format:

        Verdict: Supported / Misleading / Unverified

        Explanation:
        Explain the claim in simple language.

        Evidence needed:
        Mention what reliable evidence would help verify it.

        Important:
        Do not invent facts or sources.
        If evidence is insufficient, say Unverified.
        Do not claim that you independently verified
        the claim using external sources.
        """

        try:
            with st.spinner("Gemini is analyzing your claim..."):

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )

            st.subheader("🔍 AI Analysis Result")
            st.write(response.text)

            st.caption(
                "AI-generated analysis. Check reliable sources "
                "before sharing important information."
            )

        except Exception as e:
            st.error("Something went wrong.")
            st.write(str(e))

elif input_type == "Image / Screenshot" and uploaded_file:

    try:
        with st.spinner("Gemini is analyzing your image..."):

            image_bytes = uploaded_file.getvalue()

            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=uploaded_file.type
                    ),
                    """
                    Analyze this uploaded social media screenshot.

                    1. Extract all readable text.
                    2. Identify factual claims.
                    3. Analyze each claim.
                    4. Give a verdict: Supported, Misleading,
                       or Unverified.
                    5. Explain your reasoning.
                    6. Do not invent sources or evidence.
                    """
                ]
            )

        st.subheader("Image Verification Result")
        st.write(response.text)

    except Exception as e:
        st.error("Image analysis failed.")
        st.write(str(e))

        st.info(
            "Image uploaded successfully. "
            "Image-based AI verification is our next feature."
        )

    else:
        st.warning("Please enter a message or upload an image.")

st.divider()

st.caption("TruthLens | AI-powered information verification")