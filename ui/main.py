import streamlit as st
import httpx
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Modular AI Utility Hub",
    page_icon="🤖",
    layout="centered"
)

def check_services():
    """Checks the health of the backend and Ollama service."""
    try:
        response = httpx.get(f"{BACKEND_URL}/health", timeout=3.0)
        if response.status_code == 200:
            return True, "All systems operational"
        else:
            error_msg = response.json().get("message", "Unknown error")
            return False, f"Service Issue: {error_msg}"
    except Exception:
        return False, "Backend service is offline. Please start the FastAPI server."

def fetch_tools():
    """Fetches the list of available tools from the backend."""
    try:
        response = httpx.get(f"{BACKEND_URL}/tools", timeout=5.0)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        logger.error(f"Error fetching tools: {e}")
        return []

def main():
    st.title("🤖 Modular AI Utility Hub")
    st.markdown("___")

    # Initial Health Check
    is_healthy, status_msg = check_services()
    
    if not is_healthy:
        st.error(status_msg)
        if "Ollama" in status_msg:
            st.info("💡 Make sure Ollama is running and you have pulled the `llama3.1` model.")
        st.button("Submit", disabled=True, use_container_width=True)
        return

    # Fetch tools if healthy
    tools = fetch_tools()

    if not tools:
        st.warning("No tools configured in the backend.")
        return

    # Tool Selection
    tool_labels = [tool["label"] for tool in tools]
    selected_label = st.selectbox(
        "Choose an AI Tool:",
        options=tool_labels,
        index=0
    )

    # Find the selected tool object
    selected_tool = next(t for t in tools if t["label"] == selected_label)

    st.success(f"✅ System Ready: {selected_label} mode active.")

    # User Input
    user_input = st.text_area(
        "Enter your text:",
        placeholder=selected_tool["example"],
        height=200
    )

    # Submit Button
    if st.button("Submit", type="primary", use_container_width=True):
        if not user_input.strip():
            st.warning("Please enter some text before submitting.")
        else:
            try:
                # Prepare placeholder for streaming output
                st.markdown("### AI Response")
                response_placeholder = st.empty()
                full_response = ""

                # Call the backend generation endpoint with a stream context
                with httpx.stream(
                    "POST",
                    f"{BACKEND_URL}/generate",
                    json={"tool_id": selected_tool["id"], "user_input": user_input},
                    timeout=None
                ) as response:
                    if response.status_code == 200:
                        for chunk in response.iter_text():
                            full_response += chunk
                            response_placeholder.markdown(full_response + "▌")
                        
                        # Remove the cursor at the end
                        response_placeholder.markdown(full_response)
                    else:
                        error_data = response.read().decode()
                        st.error(f"Error during generation: {error_data}")
                        
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                st.error(f"Connectivity error: {str(e)}")

    st.markdown("___")
    st.caption("Powered by Ollama (Llama 3.1) & FastAPI")

if __name__ == "__main__":
    main()
