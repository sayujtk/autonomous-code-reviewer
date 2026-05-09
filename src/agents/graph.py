import os
from dotenv import load_dotenv


load_dotenv()

from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from src.schemas.llm_outputs import BugReport, ComplexityReport

# 1. Define the State
class ReviewState(TypedDict):
    code_input: str
    language: str
    bug_report: Any
    complexity_report: Any

# 2. Initialize the Groq LLM
llm = ChatGroq(
    temperature=0.0,
    model_name="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY")
)

bug_llm = llm.with_structured_output(BugReport)
complexity_llm = llm.with_structured_output(ComplexityReport)

# 3. Define the Nodes
def run_bug_agent(state: ReviewState):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a senior security engineer. Find bugs in this {language} code. "
                   "Only report real bugs, do not hallucinate. Output strict JSON."),
        ("human", "{code_input}")
    ])
    chain = prompt | bug_llm
    result = chain.invoke({"code_input": state["code_input"], "language": state["language"]})
    return {"bug_report": result}

def run_complexity_agent(state: ReviewState):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a strict code architect. Analyze this {language} code for readability, "
                   "cyclomatic complexity, and DRY principles. Output strict JSON."),
        ("human", "{code_input}")
    ])
    chain = prompt | complexity_llm
    result = chain.invoke({"code_input": state["code_input"], "language": state["language"]})
    return {"complexity_report": result}

# 4. Build the PARALLEL Graph
workflow = StateGraph(ReviewState)

workflow.add_node("bug_agent", run_bug_agent)
workflow.add_node("complexity_agent", run_complexity_agent)

workflow.add_edge(START, "bug_agent")
workflow.add_edge(START, "complexity_agent")

workflow.add_edge("bug_agent", END)
workflow.add_edge("complexity_agent", END)

# Compile the graph
app_graph = workflow.compile()