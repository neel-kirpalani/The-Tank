import streamlit as st
import cohere

def call_shark(system_prompt: str, user_trigger: str = "Respond now.") -> str:
    """Call Cohere API with a system prompt and return full response as string."""
    co = cohere.ClientV2(api_key=st.secrets["COHERE_API_KEY"])
    full_response = ""
    
    # We use chat_stream to get the streaming response.
    # Note: We are returning the full response as a string, because the instructions 
    # ask us to append the shark response to messages at once. 
    # If live streaming to UI is needed, it would be handled differently, 
    # but the requested implementation returns a string.
    try:
        for event in co.chat_stream(
            model="command-r-plus-08-2024",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_trigger}
            ]
        ):
            if event and event.type == "content-delta":
                full_response += event.delta.message.content.text
    except Exception as e:
        full_response = f"Error calling Cohere API: {str(e)}"
        
    return full_response
