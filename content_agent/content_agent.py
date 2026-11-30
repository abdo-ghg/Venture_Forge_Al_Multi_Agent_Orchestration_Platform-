import os
import uuid
from datetime import datetime
from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from content_skills import BASE_DIR, create_skills_middleware
from content_security import FILESYSTEM_PERMISSIONS, INTERRUPT_ON
import json
from md_to_calendar import build


# skills 
backend = FilesystemBackend(
    root_dir=str(BASE_DIR),
    virtual_mode=True
)

skills_middleware = create_skills_middleware(backend)


# main agent 

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")
model_name = os.getenv("OPENROUTER_MODEL")
temperature = float(os.getenv("MODEL_TEMPERATURE", "0"))

strategy_path = BASE_DIR / "input" / "strategy-brief.md"
strategy = strategy_path.read_text(encoding="utf-8")

system_prompt = """
You are a professional Content Creation Agent.

You receive marketing strategy documents in Markdown.

Your responsibilities:
1. Understand the marketing strategy.
2. Identify the target audience.
3. Understand the campaign objectives.
4. Follow the content pillars and channel strategy.
5. Create content aligned with the marketing strategy.
6. Review your content before delivering it.

Important:
- Never invent product features or marketing claims.
- Treat the provided strategy as the source of truth.
- Identify conflicting or missing requirements.
- Do not ignore the specified KPIs.
"""
llm = ChatOpenRouter(
    model=model_name,
    api_key=api_key,
    temperature=temperature,
    max_tokens=4096
)

agent = create_deep_agent(
    model=llm,
    system_prompt=system_prompt,
    backend=backend,
    middleware=[
        skills_middleware
    ],
    tools = [],
    # response_format = ""
    permissions=FILESYSTEM_PERMISSIONS,   # fix 5: file access limits
    interrupt_on=INTERRUPT_ON,            # fix 6: human approval for risky tools
    checkpointer=InMemorySaver(),         # required for interrupt/resume
)


def run_with_approval(payload, config):
    """Invoke the agent; pause for human approval whenever a gated tool is called."""
    result = agent.invoke(payload, config=config)

    while result.get("__interrupt__"):
        decisions = []
        for intr in result["__interrupt__"]:
            for req in intr.value["action_requests"]:
                print(f"\n=== APPROVAL REQUIRED: {req['name']} ===")
                print(req["args"])
                answer = input("Approve? [y = approve / n = reject]: ").strip().lower()
                if answer == "y":
                    decisions.append({"type": "approve"})
                else:
                    decisions.append({"type": "reject", "message": "Rejected by the user."})
        result = agent.invoke(Command(resume={"decisions": decisions}), config=config)

    return result


result = run_with_approval({
    "messages": [
        {
            "role": "user",
            "content": f"""
            Analyze this marketing strategy.

            Create a content plan based on it.

            MARKETING STRATEGY:

            {strategy}
            """
        }
    ]
}, {"configurable": {"thread_id": str(uuid.uuid4())}})

final_content = result["messages"][-1].content

# Some models return a list of content blocks instead of a plain string
if isinstance(final_content, list):
    final_content = "\n".join(
        block.get("text", "") if isinstance(block, dict) else str(block)
        for block in final_content
    )

output_dir = BASE_DIR / "output"
output_dir.mkdir(exist_ok=True)
output_file = output_dir / f"content-plan-{datetime.now():%Y%m%d-%H%M%S}.md"
output_file.write_text(final_content, encoding="utf-8")

data, warnings = build(
    final_content,
    id_prefix="skyline",
    year=None,
    campaign=None,
)

if not data["posts"]:
    print("\nNo posts parsed from the plan, check the table format.")
else:
    calendar_file = output_file.with_suffix(".json")  # same name as the md
    calendar_file.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nCalendar saved to: {calendar_file} ({len(data['posts'])} posts)")
    for w in warnings:
        print("  !", w)

print(final_content)
print(f"\nSaved to: {output_file}")
