import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

def generate_seo_brief(target_vertical: str, gaps: list) -> str:
    """Uses Google Gemini to synthesize raw text gaps into an SEO brief."""
    
    # Fetch the environment variable directly
    api_key = os.getenv("GOOGLE_API_KEY")
    
    # Backup Check: If Streamlit didn't load the file context yet, look for it manually
    if not api_key:
        raise ValueError("❌ GOOGLE_API_KEY could not be found. Check your .env file layout!")

    # 1. Initialize Gemini with explicit naming parameters
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0.3,
        google_api_key=api_key  # 👈 Explicit keyword passing
    )
    
    # 2. Format the gap data cleanly
    formatted_gaps = ""
    for i, g in enumerate(gaps):
        if isinstance(g, dict):
            url = g.get('source_url', 'Unknown Competitor')
            content = g.get('gap_content', '')
        else:
            url = "Competitor Source"
            content = str(g)
            
        formatted_gaps += f"\n[Gap #{i+1} from {url}]:\n{content}\n"

    # 3. Structural prompts
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are an elite SEO Strategist and Content Architect. "
            "Your job is to analyze competitor content gaps and output a comprehensive, "
            "production-ready Markdown SEO Brief. Focus heavily on intent alignment, "
            "clustering topics logically, and ensuring actionable outlines."
        )),
        ("user", (
            "Target Industry/Vertical: {vertical}\n\n"
            "We crawled top competitors and mathematically isolated the following semantic "
            "content gaps:\n{gaps_data}\n\n"
            "Generate a comprehensive, production-ready SEO Content Brief in Markdown format. "
            "It MUST include:\n"
            "1. **Target Pillar Outline**: A highly optimized article structure (H1, H2, H3).\n"
            "2. **Intent Analysis**: What search intent are competitors fulfilling in the gaps?\n"
            "3. **Semantic Keyword Vectors**: Specific phrases to integrate.\n"
            "4. **Actionable Action Items**: Clear instructions for the copywriter to outperform competitors."
        ))
    ])
    
    # 4. Chain execution
    chain = prompt | llm
    response = chain.invoke({"vertical": target_vertical, "gaps_data": formatted_gaps})
    return response.content