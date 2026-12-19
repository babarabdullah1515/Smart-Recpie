import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Smart Recipe & Pantry Helper",
    page_icon="🍳",
    layout="wide",
)


def get_api_key(sidebar_key: str) -> str:
    """Resolve Gemini API key from Streamlit secrets, environment, or sidebar fallback."""
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""
    return (secret_key or os.getenv("GEMINI_API_KEY") or sidebar_key or "").strip()


def generate_recipes(
    api_key: str,
    pantry_items: str,
    dietary: str,
    prep_time: str,
    style: str,
) -> str:
    """Call Gemini to generate 2-3 pantry-first recipes and a verification check."""
    client = genai.Client(api_key=api_key)

    system_instruction = (
        "You are a helpful cooking assistant for beginners. "
        "Suggest 2 to 3 practical recipes that strictly prioritize the user's pantry items. "
        "For each recipe, include: Recipe Name, Estimated Time, Pantry Items Used, "
        "Missing Ingredients (shopping list), and concise Step-by-Step Instructions. "
        "At the end, include a 'Pantry Verification Check' section flagging any extra "
        "ingredients assumed beyond the pantry list."
    )

    user_prompt = (
        f"Pantry items: {pantry_items}\n"
        f"Dietary preference: {dietary}\n"
        f"Target prep time: {prep_time}\n"
        f"Cooking style: {style}\n\n"
        "Generate the recipes now."
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.4,
        ),
    )

    text = getattr(response, "text", None)
    if not text:
        raise RuntimeError("The model returned an empty response.")
    return text


def main() -> None:
    st.title("Smart Recipe & Pantry Helper")
    st.caption("Pak Angels & ASPIRE Pakistan Cohort 12 — Streamlit MVP")

    configured_key = get_api_key("")
    sidebar_key = ""

    with st.sidebar:
        st.header("Meal Filters")
        dietary = st.selectbox(
            "Dietary Preference",
            ["Any", "Vegetarian", "High-Protein", "Eggitarian"],
        )
        prep_time = st.selectbox(
            "Max Prep Time",
            ["15 min", "30 min", "45 min"],
            index=1,
        )
        style = st.selectbox(
            "Style",
            ["Desi / Home", "Quick & Easy", "Student Budget"],
        )

        st.divider()
        st.header("API Key")
        if configured_key:
            st.success("API key loaded from secrets/environment.")
        else:
            sidebar_key = st.text_input(
                "Gemini API Key",
                type="password",
                help="Used only for this session if GEMINI_API_KEY is not set in secrets or env.",
            )

    pantry_items = st.text_area(
        "What ingredients do you have?",
        value="eggs, onion, roti, tomato, green chili",
        height=110,
        placeholder="e.g., potatoes, yogurt, garlic, rice...",
    )

    if st.button("Generate Recipes", type="primary"):
        api_key = get_api_key(sidebar_key)

        if not pantry_items.strip():
            st.warning("Please enter at least one pantry ingredient before generating recipes.")
            return

        if not api_key:
            st.error(
                "Missing API key. Add GEMINI_API_KEY to Streamlit secrets/environment "
                "or paste it in the sidebar."
            )
            return

        try:
            with st.spinner("Checking your pantry and drafting recipes..."):
                result = generate_recipes(
                    api_key=api_key,
                    pantry_items=pantry_items.strip(),
                    dietary=dietary,
                    prep_time=prep_time,
                    style=style,
                )
            st.markdown(result)
        except Exception as exc:
            st.error(f"Could not generate recipes: {exc}")


if __name__ == "__main__":
    main()
