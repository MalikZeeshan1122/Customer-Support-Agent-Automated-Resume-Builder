# Troubleshooting

## Chat not responding
1. Check [status.resumeflow.ai](https://status.resumeflow.ai) for incidents.
2. Refresh the page and clear browser cache.
3. Ensure your API session ID is not blocked by ad blockers.

## Export button grayed out
You need at least a **name** and one of **summary**, **skills**, or **experience** filled in. Ask the Resume agent to add a section.

## Wrong agent answered
Use the agent selector: **Auto** (recommended), **Support**, or **Resume Builder** before sending your message.

## Demo mode
Without an OpenAI API key, the app runs in demo mode with keyword search and rule-based replies. Add `OPENAI_API_KEY` to `.env` for full agentic tool use.
