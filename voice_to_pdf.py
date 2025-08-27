import streamlit as st
import speech_recognition as sr
from streamlit_mic_recorder import mic_recorder
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import io

# --- 1. Functions for PDF Generation ---
def generate_pdf(text):
    """
    Generates a PDF from a given text string in memory.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    
    styles = getSampleStyleSheet()
    story = [Paragraph(text, styles['Normal'])]
    
    doc.build(story)
    buffer.seek(0)
    
    return buffer

# --- 2. Main Streamlit application ---
def main():
    st.set_page_config(page_title="Voice to PDF Maker", page_icon="📝")
    st.header("📝 Voice to PDF Maker")

    if 'transcribed_text' not in st.session_state:
        st.session_state.transcribed_text = ""

    st.write("Click 'Record' and speak to start dictating your document.")

    # Microphone button
    audio_bytes = mic_recorder(
        start_prompt="Record 🎤",
        stop_prompt="Stop ⏹️",
        just_once=True,
        key='recorder'
    )

    if audio_bytes:
        st.info("Transcribing audio...")
        try:
            r = sr.Recognizer()
            # This line makes the recognizer more sensitive
            r.energy_threshold = 400  # You can adjust this value (default is ~300)
            
            audio_data = sr.AudioData(
                audio_bytes['bytes'],
                audio_bytes['sample_rate'],
                audio_bytes['sample_width']
            )
            
            # Convert audio to text
            user_text = r.recognize_google(audio_data, language="en-IN")
            st.session_state.transcribed_text = user_text
            st.success("Transcription complete!")
        except sr.UnknownValueError:
            st.error("Could not understand audio. Try speaking louder or clearer.")
        except sr.RequestError as e:
            st.error(f"Request failed: {e}. Check your internet connection.")
        except Exception as e:
            st.error(f"Unexpected error: {e}")

    # Text area to display and edit transcribed text
    st.markdown("---")
    st.subheader("Your Text")
    st.session_state.transcribed_text = st.text_area(
        "Edit the transcribed text below:",
        value=st.session_state.transcribed_text,
        height=300
    )

    st.markdown("---")

    # Button to generate and download the PDF
    if st.button("Generate PDF 📄"):
        if st.session_state.transcribed_text:
            with st.spinner("Generating PDF..."):
                pdf_bytes = generate_pdf(st.session_state.transcribed_text)
                
                st.download_button(
                    label="Download PDF",
                    data=pdf_bytes,
                    file_name="voice_document.pdf",
                    mime="application/pdf"
                )
                st.success("PDF generated successfully! Click the button above to download.")
        else:
            st.warning("Please record some text or type it in the box before generating.")

if __name__ == "__main__":
    main()