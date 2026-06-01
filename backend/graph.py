from langgraph.graph import StateGraph, END
from state import SprintState
from agents.groomer import groom_backlog
from agents.planner import plan_sprint
from agents.risk import detect_risks
from agents.allocator import allocate_tasks
from agents.retro import write_retro
from synthesizer import synthesize


# ── BUILD THE GRAPH ───────────────────────────────────────────
# StateGraph takes SprintState as its schema.
# Every node receives the full state dict and returns a partial update.
graph = StateGraph(SprintState)

# ── REGISTER NODES ───────────────────────────────────────────
# add_node(name, function) — name is used in add_edge() to define flow
graph.add_node("groom",      groom_backlog)
graph.add_node("plan",       plan_sprint)
graph.add_node("risk",       detect_risks)
graph.add_node("allocate",   allocate_tasks)
graph.add_node("retro",      write_retro)
graph.add_node("synthesize", synthesize)

# ── DEFINE EXECUTION ORDER (sequential edges) ─────────────────
# Each edge means: after left node finishes, run right node next
graph.add_edge("groom",      "plan")       # groomed backlog → sprint planning
graph.add_edge("plan",       "risk")       # sprint plan → risk detection
graph.add_edge("risk",       "allocate")   # risks known → task allocation
graph.add_edge("allocate",   "retro")      # assignments done → retrospective
graph.add_edge("retro",      "synthesize") # all results → final report
graph.add_edge("synthesize", END)          # done — return final state

# ── SET ENTRY POINT ───────────────────────────────────────────
# This tells LangGraph which node to run first
graph.set_entry_point("groom")

# ── COMPILE ───────────────────────────────────────────────────
# compile() validates the graph structure and builds the executable pipeline
# run_graph is the object main.py imports and calls .invoke() on
run_graph = graph.compile()
