import sys
import os
from google import generativeai
from google.generativeai import types
from dotenv import load_dotenv

from prompts import system_prompt
from functions.call_function import call_function, available_functions

def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)

    my_api_key = os.environ.get("GEMINI_API_KEY")
    
    generativeai.configure(api_key=my_api_key)
    
    model= generativeai.GenerativeModel(
        model_name="gemini-2.0-flash-001",
        system_instruction=system_prompt
    )
    
    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
    {
        "role": "user",
        "parts": [
            {"text": user_prompt}
        ]
    }
    ]

    generate_content_loop(model, messages, verbose)


def generate_content_loop(model, messages, verbose, max_iterations=20):
    for iteration in range(max_iterations):
        try:
            response = model.generate_content(
                contents=messages,
                tools=[available_functions]
            )
            if verbose:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)

            # Add model response to conversation
            for candidate in response.candidates:
                # Convert the Content object to dictionary format
                message_dict = {
                    "role": candidate.content.role,
                    "parts": []
                }
                
                for part in candidate.content.parts:
                    part_dict = {}
                    if hasattr(part, "text") and part.text:
                        part_dict["text"] = part.text
                    elif hasattr(part, "function_call") and part.function_call:
                        part_dict["function_call"] = part.function_call
                        
                    if part_dict:
                        message_dict["parts"].append(part_dict)
                messages.append(candidate.content)

            # Check if we have a final text response
            # if response.text:
            #     print("Final response:")
            #     print(response.text)
            #     break

            # Handle function calls
            has_function_call = False
            for part in response.candidates[0].content.parts:
                if getattr(part, "function_call", None):
                    has_function_call = True
                    function_call_result = call_function(part.function_call, verbose)
                    resp_val = function_call_result.get("result") if isinstance(function_call_result, dict) else function_call_result
                    if not resp_val:
                        raise Exception("empty function call result")
                    if verbose:
                        print(f"-> {resp_val}")
                    # function_responses.append(function_call_result.parts[0])
                    messages.append({
                        "parts": [{
                            "function_response":resp_val
                        }]
                    })
                elif hasattr(part, "text") and part.text:
                    print(part.text)
            if not has_function_call:
                break
        except Exception as e:
            print(f"Error: {e}")
            break
    else:
        print(f"Reached maximum iterations ({max_iterations}). Agent may not have completed the task.")

if __name__ == "__main__":

    main()