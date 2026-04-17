"""LangChain + AgentSeal: every LLM and tool call is recorded."""

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

from agentseal import Seal
from agentseal.integrations.langchain import AgentSealCallbackHandler

seal = Seal(api_key="as_sk_...")
handler = AgentSealCallbackHandler(seal, agent="research-bot")


@tool
def search(query: str) -> str:
    """Search the web for information."""
    return f"Results for: {query}"


llm = ChatOpenAI(model="gpt-4o", callbacks=[handler])
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful research assistant."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, [search], prompt)
executor = AgentExecutor(agent=agent, tools=[search], callbacks=[handler])

result = executor.invoke({"input": "What is AgentSeal?"})
print(result["output"])

# Verify the audit trail
print(seal.verify(agent="research-bot"))
