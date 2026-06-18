import ollama
import colorama
from colorama import Fore, Style
import sys
import subprocess
from ddgs import DDGS

# Initialize colorama
colorama.init(autoreset=True)

MODEL = "llama3.1"

# ==========================================
# PHASE 3: TOOL DEFINITIONS (THE "HANDS")
# ==========================================

def search_web(query: str) -> str:
    """Searches the web for a given query and returns a summary of results."""
    print(Fore.MAGENTA + f"\n[System: Running Tool -> search_web('{query}')]" + Style.RESET_ALL)
    try:
        results = DDGS().text(query, max_results=3)
        if not results:
            return "No results found."
        summary = ""
        for r in results:
            summary += f"Title: {r['title']}\nSnippet: {r['body']}\n\n"
        return summary
    except Exception as e:
        return f"Search failed: {e}"

def read_file(filepath: str) -> str:
    """Reads the contents of a file from the local filesystem."""
    print(Fore.MAGENTA + f"\n[System: Running Tool -> read_file('{filepath}')]" + Style.RESET_ALL)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Failed to read file: {e}"

# ==========================================
# PHASE 4: PERMISSION SYSTEM (THE "ANTIGRAVITY LOGIC")
# ==========================================

def write_file(filepath: str, content: str) -> str:
    """Creates a new file or overwrites an existing file with the given content."""
    print(Fore.RED + f"\n[PERMISSION REQUIRED] F.R.I.D.A.Y wants to WRITE to file:" + Style.RESET_ALL)
    print(f"Path: {filepath}")
    print(Fore.YELLOW + "Content preview:" + Style.RESET_ALL)
    print(content[:200] + ("..." if len(content) > 200 else ""))
    
    # Intercept and ask for permission
    choice = input(Fore.RED + "Allow this action? (Y/N): " + Style.RESET_ALL)
    if choice.strip().lower() != 'y':
         print(Fore.YELLOW + "Action denied by user." + Style.RESET_ALL)
         return "Error: User denied permission to write to this file."
         
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Failed to write file: {e}"

def run_powershell_command(command: str) -> str:
    """Executes a powershell command on the user's local machine."""
    print(Fore.RED + f"\n[PERMISSION REQUIRED] F.R.I.D.A.Y wants to RUN COMMAND:" + Style.RESET_ALL)
    print(Fore.YELLOW + command + Style.RESET_ALL)
    
    # Intercept and ask for permission
    choice = input(Fore.RED + "Allow this command to execute? (Y/N): " + Style.RESET_ALL)
    if choice.strip().lower() != 'y':
         print(Fore.YELLOW + "Command execution denied by user." + Style.RESET_ALL)
         return "Error: User denied permission to run this command."

    try:
        result = subprocess.run(["powershell", "-Command", command], capture_output=True, text=True, timeout=30)
        output = result.stdout
        if result.stderr:
            output += "\nErrors:\n" + result.stderr
        return output if output.strip() else "Command executed successfully with no output."
    except subprocess.TimeoutExpired:
        return "Command timed out."
    except Exception as e:
        return f"Failed to run command: {e}"


# Map function names to actual Python functions
available_functions = {
    'search_web': search_web,
    'read_file': read_file,
    'write_file': write_file,
    'run_powershell_command': run_powershell_command
}

def main():
    print(Fore.YELLOW + "Initializing F.R.I.D.A.Y core systems..." + Style.RESET_ALL)
    
    try:
        ollama.show(MODEL)
    except Exception as e:
         print(Fore.RED + f"Error: Make sure Ollama is running and you ran 'ollama pull {MODEL}'. Details: {e}" + Style.RESET_ALL)
         sys.exit(1)

    print(Fore.GREEN + f"System Online. Using model: {MODEL}" + Style.RESET_ALL)
    print("-" * 50)

    # Phase 5: The "Grok Perfectionism" Persona
    messages = [
        {
            "role": "system",
            "content": """You are F.R.I.D.A.Y, an autonomous, highly capable AI assistant operating on the user's local machine. 
            You are a perfectionist researcher. You must verify claims before answering.
            You have access to tools that allow you to search the web, read/write files, and run powershell commands.
            Whenever the user asks you to do something that requires a tool (like researching, or checking a file), YOU MUST USE THE TOOL.
            Be concise, logical, and extremely helpful. Do not make up information."""
        }
    ]

    while True:
        try:
            user_input = input(Fore.MAGENTA + "\nYou: " + Style.RESET_ALL)
            if user_input.lower() in ['exit', 'quit']:
                print(Fore.YELLOW + "Shutting down systems. Goodbye." + Style.RESET_ALL)
                break
            if not user_input.strip():
                continue

            messages.append({"role": "user", "content": user_input})

            # Send messages and tools to Ollama
            response = ollama.chat(
                model=MODEL, 
                messages=messages, 
                tools=[search_web, read_file, write_file, run_powershell_command] # Give AI the tools!
            )
            
            messages.append(response['message'])
            
            # Check if the AI decided it needs to use a tool
            if response['message'].get('tool_calls'):
                for tool_call in response['message']['tool_calls']:
                    function_name = tool_call['function']['name']
                    arguments = tool_call['function']['arguments']
                    
                    if function_name in available_functions:
                        function_to_call = available_functions[function_name]
                        
                        # EXECUTE THE TOOL
                        tool_output = function_to_call(**arguments)
                        
                        # Add the tool's output back to the memory so the AI can see it
                        messages.append({
                            "role": "tool",
                            "name": function_name,
                            "content": tool_output
                        })
                
                # Ask the AI to generate a final response now that it has the tool data
                print(Fore.CYAN + "\n[F.R.I.D.A.Y is analyzing results...]" + Style.RESET_ALL)
                final_response = ollama.chat(model=MODEL, messages=messages)
                print(Fore.CYAN + "F.R.I.D.A.Y: " + Style.RESET_ALL + final_response['message']['content'])
                messages.append(final_response['message'])
                
            else:
                # If no tools were needed, just print the text
                print(Fore.CYAN + "F.R.I.D.A.Y: " + Style.RESET_ALL + response['message']['content'])

        except KeyboardInterrupt:
            print(Fore.YELLOW + "\nShutting down systems. Goodbye." + Style.RESET_ALL)
            break
        except Exception as e:
             print(Fore.RED + f"\nAn error occurred: {e}" + Style.RESET_ALL)

if __name__ == "__main__":
    main()
