
import streamlit as st
import fitz
from PIL import Image
import io

from services.gemini_service import analyze_document

st.set_page_config(
    page_title="MedAI",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 MedAI")
st.subheader("AI-Powered Medical Document Explainer")

st.info(
    "MedAI explains medical documents for educational purposes. "
    "It does not provide medical diagnosis or treatment."
)

st.sidebar.title("MedAI Navigation")

page = st.sidebar.radio(
    "Navigate",
    ["Home", "Document Analyzer", "About"]
)

if page == "Home":

    st.header("Welcome to MedAI")

    st.write(
        "Upload medical documents and understand "
        "their contents using AI."
    )

    st.markdown("""
    ### Supported documents
    - Medical prescriptions
    - Blood test reports
    - Laboratory reports
    - Medical scan reports
    - Medicine labels
    """)

elif page == "Document Analyzer":

    st.header("Medical Document Analyzer")

    uploaded_file = st.file_uploader(
        "Upload your medical document",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file:

        file_bytes = uploaded_file.getvalue()
        extracted_text = ""
        image_bytes = None
        mime_type = None

        st.success("Document uploaded successfully!")

        if uploaded_file.type == "application/pdf":

            document = fitz.open(
                stream=file_bytes,
                filetype="pdf"
            )

            for page_content in document:
                extracted_text += page_content.get_text() + "\n"

            document.close()

            if not extracted_text.strip():
                st.warning(
                    "This PDF has no selectable text. "
                    "Scanned PDF OCR will be added in a later stage."
                )

        else:

            image = Image.open(io.BytesIO(file_bytes))

            image.verify()

            image = Image.open(io.BytesIO(file_bytes))
            image = image.convert("RGB")

            st.image(
                image,
                caption="Uploaded medical document",
                use_container_width=True
            )

            image_buffer = io.BytesIO()
            image.save(image_buffer, format="JPEG")

            image_bytes = image_buffer.getvalue()
            mime_type = "image/jpeg"

        if extracted_text.strip() or image_bytes:

            if st.button("Analyze with MedAI", type="primary"):

                with st.spinner(
                    "MedAI is analyzing your document..."
                ):

                    try:

                        result = analyze_document(
                            text=extracted_text,
                            image_bytes=image_bytes,
                            mime_type=mime_type
                        )

                        st.session_state["analysis"] = result

                    except Exception as error:

                        st.error(
                            f"Analysis failed: {error}"
                        )

        if "analysis" in st.session_state:

            st.divider()
            st.header("AI Medical Explanation")

            st.markdown(
                st.session_state["analysis"]
            )

            st.download_button(
                "Download Explanation",
                data=st.session_state["analysis"],
                file_name="medai_explanation.txt",
                mime="text/plain"
            )

elif page == "About":

    st.header("About MedAI")

    st.write("""
    MedAI is an educational AI-powered prototype
    that explains medical documents in simple language.

    It is not a substitute for professional medical advice.
    """)

