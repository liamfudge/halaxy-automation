# Project: Halaxy Automation Controller
# Target User: Speech Pathologist (Emma)

## The Core Problem
Administrative overhead in Halaxy. We need to automate session merging, translate clinical jargon into parent-friendly summaries using a local LLM, and draft emails via macOS Apple Mail.

## Tech Stack
* **Backend:** Python
* **Frontend:** `pywebview` 
* **Automation:** `browser-use` (Playwright)
* **AI Engine:** Local Ollama (Llama 3.2 3B or Qwen 2.5)
* Always use a virtual environment for Python dependencies.

## STRICT SYSTEM CONSTRAINTS (8GB RAM Limit)
The target hardware is an older MacBook with 8GB of unified memory. Because the local Ollama model and macOS will consume ~4.5GB, this application MUST be brutally lightweight.
1.  **No Heavy Frontend Frameworks:** Do not use React, Angular, or Vue for the `pywebview` UI. Use Vanilla JS, HTML, and minimal CSS (or a micro-library like Alpine.js). The UI is just a simple dashboard of workflow buttons.
2.  **Headless Automation:** All `browser-use` and Playwright operations must run entirely headless to save memory. 
3.  **Aggressive Memory Management:** The Python backend must explicitly release memory and trigger garbage collection after heavy DOM-parsing or browser tasks.

## Required Workflows
1.  **Invoice Merging:** Navigate Halaxy, group today's sessions by client name, and merge them.
2.  **Notes Translation:** Extract dictated clinical notes, pass them to Ollama for translation into warm, parent-friendly summaries.
3.  **Email Drafting:** Use Python `subprocess` (AppleScript) to open the native macOS Apple Mail app with the summarized notes attached.

## The Story
My sons Speech Pathologist (Emma) needs a tool to help her with administrative tasks. She uses Halaxy currently. She adds sessions for her clients, but most often needs to add 3 or 4 per client to make it work with NDIS funding. So she may have a school visit with a client on NDIS funding, and she needs to set up multiple sessions on Halaxy for that one session because it is the only way it will allow her to say "45 minute face-to-face session", as well as "15 minute note writing and admin", as well as "15 minute travel time". When she has to invoice the plan manager or client managed NDIS funding, she goes to her halaxy app, and clicks "merge" on one of the sessions, and then the other sessions come up as options to merge with it, but also all sessions can come up, so you have to sift through them to find the right client name to merge the session with. after she merges the sessions into 1 invoice, she then sends the invoice to the plan manager of the parent who is self managing. Its not overly complex, but it takes up time. Secondly, she uses Halaxy's new ai not taking feature, that allows her to dictate her notes and then it will turn them into well written session notes. Currently, if the session is a school session, she will send notes to the parent also to update them on what happened in the session at school or preschool. She needs to write seperate notes here, because her normal session notes she dictates tend to have jargon and technical terms, and just not be in the right format or what the parent would be looking for in terms of "What did Emma do with my kid at school today?". This again, isn't hard, but it takes time, she said she can paste the notes into chatgpt and give it instructions to "turn this into parent friendly language", then copy the notes from chatgpt to a document, then write an email to the parents with the document attached. It is all very simple, but has huge ability to be automated.

Now, what I am envisioning, is an agentic application that she can run workflows on, and a workflow would be something like, "go to todays sessions, merge all sessions with the same client name into 1 session, send that merged invoice to the right plan manager for that client, if session was a school/preschool session, transform the dictated notes associated with that session into a parent friendly version, then create an email to the parents and attach the parent notes to it and write a short "Hi ..., here are the notes from todays session. Have a good week, thanks", Or something like that.