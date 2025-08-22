from langgraph.types import Command
from niceterminalui import create_interactive_prompt, print_warning, print_info

def generate_mermaid_diagram(graph):
    """Generate horizontal Mermaid diagram for the workflow"""
    print(graph.get_graph().draw_mermaid())

def handle_interrupt(graph, thread_config, value):
    """Handle an __interrupt__ event and return when flow continues."""
    while True:
        interrupt_question = value[0].value.lower()
        
        # Make the prompt more beautiful
        prompt = create_interactive_prompt(value[0].value)
        ans = input(prompt).strip()
        
        # For yes/no questions, validate the response
        if any(keyword in interrupt_question for keyword in ['do you', 'would you', 'have you']):
            if ans.lower() in ('yes', 'no', 'y', 'n'):
                cmd = Command(resume=ans.lower())
                for chunk in graph.stream(cmd, thread_config):
                    for node_id, val in chunk.items():
                        if node_id != '__interrupt__':
                            # Only print non-interrupt updates in a clean way
                            if val:
                                print_info(f"Workflow step '{node_id}' completed")
                        if node_id == '__interrupt__':
                            handle_interrupt(graph, thread_config, val)
                break  # Exit after handling
            else:
                print_warning("Please answer with 'yes' or 'no'.")
        else:
            # For other questions (name, email, etc.), accept any non-empty input
            if ans:
                cmd = Command(resume=ans)
                for chunk in graph.stream(cmd, thread_config):
                    for node_id, val in chunk.items():
                        if node_id != '__interrupt__':
                            if val:
                                print_info(f"Workflow step '{node_id}' completed")
                        if node_id == '__interrupt__':
                            handle_interrupt(graph, thread_config, val)
                break  # Exit after handling
            else:
                print_warning("Please provide a valid response.")