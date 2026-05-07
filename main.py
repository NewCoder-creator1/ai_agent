import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions
from functions.call_function import call_function
import sys

def main(user_prompt, verbose):
    # print("Hello from ai-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("Unable to get api key. Exiting.")
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    for i in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                tools=[available_functions]
            ),
        )

        for candidate in response.candidates:
            messages.append(candidate.content)
        if response.usage_metadata is None:
            raise RuntimeError("Response failed. Exiting!")
        
        if verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        # print("Response:")
        function_results = []
        if response.function_calls:
            for function_call in response.function_calls:
                # print(f"Calling function: {function_call.name}({function_call.args})")
                function_call_result = call_function(function_call, verbose=verbose)
                if not function_call_result.parts:
                    raise Exception("Function call result has no parts")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("Function call result part has no function response or response content")
                function_results.append(function_call_result.parts[0])
                messages.append(types.Content(role="user", parts=function_results))
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        else:
            print(response.text)
            sys.exit(0)

    print("Reached end of loops with no conclusion. Exiting!!!")
    sys.exit(1)
        


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    main(args.user_prompt, args.verbose)
