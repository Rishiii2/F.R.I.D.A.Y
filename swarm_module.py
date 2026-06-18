import ollama

def spawn_swarm(task_description: str) -> str:
    """Spawns a swarm of sub-agents (Architect, Coder, QA) to debate and build a complex solution."""
    try:
        # Agent 1: Architect
        architect_res = ollama.chat(model='friday-custom', messages=[
            {"role": "system", "content": "You are The Architect sub-agent. Propose a high-level folder structure, data flow, and architecture for the task. Keep it concise."},
            {"role": "user", "content": task_description}
        ])
        architect_plan = architect_res['message']['content']
        
        # Agent 2: Coder
        coder_res = ollama.chat(model='friday-custom', messages=[
            {"role": "system", "content": "You are The Coder sub-agent. Write the actual implementation code based on the Architect's plan. Provide complete scripts."},
            {"role": "user", "content": f"Task: {task_description}\n\nArchitect's Plan:\n{architect_plan}"}
        ])
        coder_code = coder_res['message']['content']
        
        # Agent 3: QA Tester
        qa_res = ollama.chat(model='friday-custom', messages=[
            {"role": "system", "content": "You are The QA Tester sub-agent. Review the Coder's implementation. Point out security flaws, syntax errors, or logic bugs."},
            {"role": "user", "content": f"Coder's Implementation:\n{coder_code}"}
        ])
        qa_review = qa_res['message']['content']
        
        return f"--- SWARM CONSENSUS REPORT ---\n\n### ARCHITECT PLAN\n{architect_plan}\n\n### CODER IMPLEMENTATION\n{coder_code}\n\n### QA REVIEW\n{qa_review}\n\n(Use write_file to save the Coder's implementation if the QA review is acceptable)."
    except Exception as e:
        return f"Swarm initialization failed: {str(e)}"
