import asyncio
import os
from langchain_openai import ChatOpenAI
from browser_use import Agent

async def run_notes_extraction():
    """
    Example workflow to extract note text from a session in Halaxy.
    """
    
    llm = ChatOpenAI(model="gpt-4o-mini")
    
    task_description = """
    1. Navigate to the specific session in Halaxy where the notes are stored.
    2. Read the entire block of dictated clinical notes.
    3. Return the exact text of those notes so it can be passed to our local translator.
    """

    agent = Agent(
        task=task_description,
        llm=llm,
        generate_gif=False,
        headless=True
    )
    
    print("[Browser-Use] Starting notes extraction workflow...")
    
    # result = await agent.run()
    # return result.extracted_content
    
    # Mocking for now
    return "Patient arrived on time. Completed 45 min phonetic drills focusing on R sounds. Modulate velar closure was observed..."

if __name__ == "__main__":
    notes = asyncio.run(run_notes_extraction())
    print(notes)
