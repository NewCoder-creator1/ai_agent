import subprocess
import os
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file to execute relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of string arguments to pass to the Python file when executing",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    curr_dir = os.getcwd()
    try:

        msg_list = []
        # msg_list.append(f'Result for "{file_path}" file:')
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        if not os.path.isfile(target_file):
            msg_list.append(f'Error: "{file_path}" does not exist or is not a regular file')
            return "\n".join(msg_list)
        
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file:
            msg_list.append(f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory')
            return "\n".join(msg_list)
        
        if not file_path.endswith(".py"):
            msg_list.append(f'Error: "{file_path}" is not a Python file')
            return "\n".join(msg_list) 
        
   
        command = ["python", target_file]
        if args:
            command.extend(args)

        os.chdir(working_dir_abs)
        completed_process_obj = subprocess.run(command, capture_output=True, timeout=30, text=True)
        if completed_process_obj.returncode != 0:
            msg_list.append("Process exited with code X")
        if not completed_process_obj.stdout and not completed_process_obj.stderr:
            msg_list.append("No output produced")
            return "\n".join(msg_list)
        

        msg_list.append("STDOUT:" + completed_process_obj.stdout)
        msg_list.append("STDERR:" + completed_process_obj.stderr)


    except Exception as e:
        os.chdir(curr_dir)
        msg_list.append(f"Error: {e}")
        return "\n".join(msg_list)
    
    os.chdir(curr_dir)
    return "\n".join(msg_list)